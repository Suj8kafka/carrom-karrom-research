import csv
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "analysis"))

from analysis import build_summary, compare_claims, describe, paired_changes  # noqa: E402
from figures import FIGURES  # noqa: E402
from validate_data import pair_memory, validate  # noqa: E402


class DatasetTests(unittest.TestCase):
    def modify_table(self, filename, edit):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        data = Path(temp.name) / "data"
        shutil.copytree(DATA, data)
        path = data / filename
        with path.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            header = reader.fieldnames
            rows = list(reader)
        edit(rows, header)
        with path.open("w", encoding="utf-8", newline="") as destination:
            writer = csv.DictWriter(destination, header, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        return data

    def test_published_inventory(self):
        tables = validate(DATA)
        self.assertEqual(len(tables["cold-start-trials.csv"]), 20)
        self.assertEqual(len(tables["memory-usage-trials.csv"]), 20)
        self.assertEqual(len(pair_memory(tables["memory-usage-trials.csv"])), 10)
        self.assertEqual(len(tables["apk-splits.csv"]), 10)

    def test_missing_column(self):
        data = self.modify_table("cold-start-trials.csv", lambda rows, header: header.remove("startup_ms"))
        with self.assertRaisesRegex(ValueError, "unexpected header"):
            validate(data)

    def test_missing_observation(self):
        data = self.modify_table("cold-start-trials.csv", lambda rows, _: rows.pop())
        with self.assertRaisesRegex(ValueError, "requires 20 rows"):
            validate(data)

    def test_duplicate_trial(self):
        data = self.modify_table("cold-start-trials.csv", lambda rows, _: rows.append(rows[0].copy()))
        with self.assertRaisesRegex(ValueError, "duplicates trial_id"):
            validate(data)

    def test_missing_or_invalid_measurement(self):
        for value in ("", "-1", "nan", "1.5"):
            with self.subTest(value=value):
                data = self.modify_table("cold-start-trials.csv", lambda rows, _: rows[0].update(startup_ms=value))
                with self.assertRaisesRegex(ValueError, "nonnegative integer in startup_ms"):
                    validate(data)

    def test_inconsistent_device_configuration(self):
        data = self.modify_table("cold-start-trials.csv", lambda rows, _: rows[0].update(device_id="y03"))
        with self.assertRaisesRegex(ValueError, "different device"):
            validate(data)

    def test_incomplete_memory_pair(self):
        data = self.modify_table("memory-usage-trials.csv", lambda rows, _: rows.pop())
        with self.assertRaisesRegex(ValueError, "needs one menu and one AI-gameplay"):
            validate(data)

    def test_split_sizes_must_reconcile(self):
        data = self.modify_table("apk-splits.csv", lambda rows, _: rows[0].update(apk_bytes="1"))
        with self.assertRaisesRegex(ValueError, "inconsistent split sizes"):
            validate(data)

    def test_inconsistent_audience_denominator(self):
        data = self.modify_table("audience-demographics.csv", lambda rows, _: rows[0].update(denominator="99"))
        with self.assertRaisesRegex(ValueError, "inconsistent denominators"):
            validate(data)

    def test_wrong_storefront_unit(self):
        data = self.modify_table("competitor-analysis.csv", lambda rows, _: rows[0].update(unit="MiB"))
        with self.assertRaisesRegex(ValueError, "unexpected storefront metric or unit"):
            validate(data)


class AnalysisTests(unittest.TestCase):
    def test_inclusive_quartiles_and_sample_standard_deviation(self):
        result = describe([4, 1, 2, 3])
        self.assertEqual((result["n"], result["mean"], result["median"]), (4, 2.5, 2.5))
        self.assertEqual((result["q1"], result["q3"], result["iqr"]), (1.75, 3.25, 1.5))
        self.assertAlmostEqual(result["sample_sd"], (5 / 3) ** .5)
        self.assertIsNone(describe([8])["sample_sd"])

    def test_paired_change_uses_menu_baseline(self):
        # Synthetic values to exercise formulas without modifying research rows.
        fixture = []
        for pair, menu, gameplay in (("a", 1024, 2048), ("b", 3072, 2048)):
            for phase, value in (("menu", menu), ("ai_gameplay", gameplay)):
                fixture.append(("fixture", {"artifact_id": "a", "device_id": "d", "session_id": "s", "pair_id": pair,
                                            "phase": phase, "status": "ok", "total_pss_kib": str(value)}))
        result = paired_changes(fixture)
        group = result["groups"][0]
        self.assertEqual([row["difference_kib"] / 1024 for row in result["pairs"]], [1, -1])
        self.assertEqual(group["percent_change_relative_to_menu_mean"], 0)
        self.assertAlmostEqual(group["within_pair_percent_change"]["mean"], (100 - 100 / 3) / 2)

    def test_manuscript_comparison_and_unusual_trial(self):
        summary = build_summary(DATA, validate(DATA))
        report = compare_claims(DATA, summary)
        self.assertEqual(len(report), 89)
        self.assertEqual([row for row in report if not row["passed"]], [])
        launch = next(row for row in summary["cold_start"]["groups"] if row["device_id"] == "s20fe")
        self.assertEqual((launch["n"], launch["minimum"], launch["median"]), (10, 293, 694))
        self.assertEqual({item["split_total_bytes"] for item in summary["apk_sizes"]}, {37_427_868, 37_419_636})
        summary["cold_start"]["groups"][0]["median"] += 1
        self.assertTrue(any(not row["passed"] for row in compare_claims(DATA, summary)))

    def test_pipeline_writes_complete_results_and_300_dpi_figures(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            process = subprocess.run([sys.executable, str(ROOT / "analysis" / "analysis.py"),
                                      "--output-dir", str(output)], capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
            self.assertTrue((output / "summary.md").stat().st_size)
            with (output / "summary.json").open() as source:
                self.assertEqual(json.load(source)["device_rows"], 2)
            with (output / "claim-checks.csv").open(newline="") as source:
                self.assertEqual(len(list(csv.DictReader(source))), 89)
            for name in FIGURES:
                png = (output / f"{name}.png").read_bytes()
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(struct.unpack(">II", png[16:24]), (2160, 1320))
                index = png.index(b"pHYs") + 4
                self.assertEqual(struct.unpack(">IIB", png[index:index + 9]), (11811, 11811, 1))
                self.assertEqual(ET.parse(output / f"{name}.svg").getroot().tag, "{http://www.w3.org/2000/svg}svg")


if __name__ == "__main__":
    unittest.main()
