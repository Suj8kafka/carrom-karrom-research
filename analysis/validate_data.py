# SPDX-License-Identifier: MIT
"""Validate the published tables and their cross-references."""

import argparse
import csv
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {"ZEN-00", "ZEN-01", "ZEN-02"}
STATUSES = {"ok", "excluded", "error"}
PHASES = {"menu", "ai_gameplay"}

# Header order forms part of the archived table schema.
SCHEMAS = {
    "cold-start-trials.csv": "trial_id session_id artifact_id device_id recorded_at_utc startup_ms wait_time_ms status source_id notes",
    "memory-usage-trials.csv": "trial_id pair_id session_id artifact_id device_id phase recorded_at_utc total_pss_kib total_rss_kib status source_id notes",
    "apk-analysis.csv": "artifact_id package_name version_name version_code build_variant apk_kind apk_bytes estimated_download_bytes min_sdk target_sdk abis sha256 source_id notes",
    "device-specifications.csv": "device_id manufacturer model android_version api_level os_build ram_mib memtotal_kib soc resolution refresh_rate_hz abis source_id notes",
    "competitor-analysis.csv": "observation_id app_name platform store_url app_version observed_date observed_at_utc locale metric value unit source_id notes",
    "audience-demographics.csv": "cohort_id source_type period_start period_end period_note dimension category count denominator status source_id notes",
    "apk-splits.csv": "artifact_id device_id archive_role apk_bytes sha256 source_id",
    "installed-storage.csv": "device_id total_mb_reported label_basis source_id notes",
}


def read_rows(folder, filename, required=()):
    with (folder / filename).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        expected = SCHEMAS[filename].split() if filename in SCHEMAS else None
        if expected is not None and reader.fieldnames != expected:
            raise ValueError(f"{filename} has an unexpected header; expected {','.join(expected)}")
        if set(required) - set(reader.fieldnames or []):
            raise ValueError(f"{filename} is missing required columns.")
        for row in reader:
            reference = f"{filename}:{reader.line_num}"
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{reference} has the wrong number of cells.")
            yield reference, {key: value.strip() for key, value in row.items()}


def required_value(row, field, reference):
    if not row[field]:
        raise ValueError(f"{reference} is missing {field}.")
    return row[field]


def integer(value, field, reference):
    if not re.fullmatch(r"[0-9]+", value):
        raise ValueError(f"{reference} requires a nonnegative integer in {field}.")
    return int(value)


def number(value, field, reference):
    try:
        parsed = float(value)
    except ValueError:
        parsed = math.nan
    if not math.isfinite(parsed) or parsed < 0:
        raise ValueError(f"{reference} requires a finite nonnegative number in {field}.")
    return parsed


def check_dates(row, reference):
    for field in ("observed_date", "period_start", "period_end"):
        if row.get(field):
            try:
                date.fromisoformat(row[field])
            except ValueError as error:
                raise ValueError(f"{reference} has an invalid ISO date in {field}.") from error
    for field in ("recorded_at_utc", "observed_at_utc"):
        if row.get(field):
            try:
                parsed = datetime.fromisoformat(row[field])
                if "T" not in row[field] or parsed.utcoffset() is None or parsed.utcoffset().total_seconds():
                    raise ValueError
            except ValueError as error:
                raise ValueError(f"{reference} requires a UTC timestamp in {field}.") from error
    if row.get("period_start") and row.get("period_end") and date.fromisoformat(row["period_start"]) > date.fromisoformat(row["period_end"]):
        raise ValueError(f"{reference} has reversed reporting dates.")


def unique(rows, *fields):
    seen = set()
    for reference, row in rows:
        key = tuple(required_value(row, field, reference) for field in fields)
        if key in seen:
            raise ValueError(f"{reference} duplicates {', '.join(fields)}: {key}.")
        seen.add(key)
    return seen


def pair_memory(rows):
    pairs = defaultdict(dict)
    for reference, row in rows:
        key = (row["artifact_id"], row["device_id"], row["session_id"], row["pair_id"])
        if row["phase"] in pairs[key]:
            raise ValueError(f"{reference} repeats a phase for memory pair {row['pair_id']}.")
        pairs[key][row["phase"]] = row
    for key, phases in pairs.items():
        if set(phases) != PHASES:
            raise ValueError(f"Memory pair {key} needs one menu and one AI-gameplay observation.")
    return pairs


def validate(folder, published=True):
    tables = {name: list(read_rows(folder, name)) for name in SCHEMAS}
    for rows in tables.values():
        for reference, row in rows:
            if row["source_id"] not in SOURCES:
                raise ValueError(f"{reference} has unknown evidence ID {row['source_id']!r}.")
            check_dates(row, reference)

    device_ids = {key[0] for key in unique(tables["device-specifications.csv"], "device_id")}
    artifacts = {key[0] for key in unique(tables["apk-analysis.csv"], "artifact_id")}
    for filename, rows in tables.items():
        for reference, row in rows:
            if "device_id" in row and row["device_id"] not in device_ids:
                raise ValueError(f"{reference} has unknown device_id {row['device_id']!r}.")
            if "artifact_id" in row and row["artifact_id"] not in artifacts:
                raise ValueError(f"{reference} has unknown artifact_id {row['artifact_id']!r}.")

    for reference, row in tables["device-specifications.csv"]:
        for field in ("manufacturer", "model", "android_version", "abis"):
            required_value(row, field, reference)
        for field in ("api_level", "memtotal_kib"):
            if not integer(row[field], field, reference):
                raise ValueError(f"{reference} requires a positive {field}.")
        for field in ("ram_mib", "refresh_rate_hz"):
            if row[field] and number(row[field], field, reference) <= 0:
                raise ValueError(f"{reference} requires a positive {field}.")
        if row["resolution"] and not re.fullmatch(r"[1-9][0-9]*x[1-9][0-9]*", row["resolution"]):
            raise ValueError(f"{reference} requires a widthxheight resolution.")

    keys = {}
    for reference, row in tables["apk-analysis.csv"]:
        for field in ("package_name", "version_name", "apk_kind", "abis"):
            required_value(row, field, reference)
        for field in ("version_code", "apk_bytes", "min_sdk", "target_sdk", "estimated_download_bytes"):
            if row[field] or field != "estimated_download_bytes":
                integer(row[field], field, reference)
        if not int(row["apk_bytes"]) or not 0 < int(row["min_sdk"]) <= int(row["target_sdk"]):
            raise ValueError(f"{reference} has an invalid APK size or SDK range.")
        keys[row["artifact_id"]] = int(row["apk_bytes"])

    unique(tables["apk-splits.csv"], "artifact_id", "archive_role")
    split_totals = Counter()
    split_devices = defaultdict(set)
    for reference, row in tables["apk-splits.csv"]:
        size = integer(row["apk_bytes"], "apk_bytes", reference)
        if not size or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
            raise ValueError(f"{reference} requires a positive size and a SHA-256 checksum.")
        split_totals[row["artifact_id"]] += size
        split_devices[row["artifact_id"]].add(row["device_id"])
    for artifact, total in split_totals.items():
        if total != keys[artifact] or len(split_devices[artifact]) != 1:
            raise ValueError(f"APK {artifact} has inconsistent split sizes or device assignments.")

    unique(tables["installed-storage.csv"], "device_id")
    for reference, row in tables["installed-storage.csv"]:
        if number(row["total_mb_reported"], "total_mb_reported", reference) <= 0 or row["label_basis"] not in {"inferred", "confirmed"}:
            raise ValueError(f"{reference} has invalid storage units or label basis.")
        required_value(row, "notes", reference)

    for filename, primary, secondary in (("cold-start-trials.csv", "startup_ms", "wait_time_ms"),
                                         ("memory-usage-trials.csv", "total_pss_kib", "total_rss_kib")):
        unique(tables[filename], "trial_id")
        for reference, row in tables[filename]:
            required_value(row, "session_id", reference)
            if row["status"] not in STATUSES:
                raise ValueError(f"{reference} has an invalid status.")
            if row["status"] != "ok":
                required_value(row, "notes", reference)
            elif not integer(row[primary], primary, reference):
                raise ValueError(f"{reference} requires a positive {primary}.")
            if row[secondary]:
                value = integer(row[secondary], secondary, reference)
                if row["status"] == "ok" and value < int(row[primary]):
                    raise ValueError(f"{reference} has {secondary} below {primary}.")
            if split_devices[row["artifact_id"]] and row["device_id"] not in split_devices[row["artifact_id"]]:
                raise ValueError(f"{reference} links an APK configuration to a different device.")
            if filename.startswith("memory"):
                required_value(row, "pair_id", reference)
                if row["phase"] not in PHASES:
                    raise ValueError(f"{reference} has an invalid memory phase.")
    pairs = pair_memory(tables["memory-usage-trials.csv"])

    unique(tables["competitor-analysis.csv"], "observation_id")
    unique(tables["competitor-analysis.csv"], "app_name", "platform", "observed_date", "metric")
    units = {"listed_download_size": "MB", "minimum_android_version": "Android release", "download_band": "store band",
             "rating": "stars out of five", "review_count_display": "displayed count"}
    for reference, row in tables["competitor-analysis.csv"]:
        value = required_value(row, "value", reference)
        if units.get(row["metric"]) != row["unit"]:
            raise ValueError(f"{reference} has an unexpected storefront metric or unit.")
        if row["metric"] == "listed_download_size" and number(value, "value", reference) <= 0:
            raise ValueError(f"{reference} requires a positive download size.")
        if row["metric"] == "rating" and number(value, "value", reference) > 5:
            raise ValueError(f"{reference} has a rating above five.")

    unique(tables["audience-demographics.csv"], "cohort_id", "dimension", "category")
    cohorts = defaultdict(list)
    for reference, row in tables["audience-demographics.csv"]:
        required_value(row, "source_type", reference)
        if row["status"] == "reported":
            count = integer(row["count"], "count", reference)
            denominator = integer(row["denominator"], "denominator", reference)
            if not denominator or count > denominator:
                raise ValueError(f"{reference} has an invalid audience denominator.")
            cohorts[row["cohort_id"], row["dimension"]].append((count, denominator))
        elif row["status"] not in {"suppressed", "unknown"} or row["count"]:
            raise ValueError(f"{reference} must leave the count blank for nonreported data.")
    for key, counts in cohorts.items():
        denominator = counts[0][1]
        if any(size != denominator for _, size in counts) or sum(count for count, _ in counts) > denominator:
            raise ValueError(f"Audience cohort {key} has inconsistent denominators or counts.")

    if published:
        validate_inventory(tables, pairs, cohorts)
    return tables


def validate_inventory(tables, pairs, cohorts):
    expected = dict(zip(SCHEMAS, (20, 20, 2, 2, 35, 14, 10, 2), strict=True))
    for filename, count in expected.items():
        if len(tables[filename]) != count:
            raise ValueError(f"{filename} requires {count} rows for the published snapshot.")
    for filename in ("cold-start-trials.csv", "memory-usage-trials.csv"):
        for reference, row in tables[filename]:
            secondary = "wait_time_ms" if filename.startswith("cold") else "total_rss_kib"
            if row["status"] != "ok" or not row[secondary]:
                raise ValueError(f"{reference} requires a complete successful observation in the published series.")
    cold_ids = {row["trial_id"] for _, row in tables["cold-start-trials.csv"]}
    expected_cold = {f"{device}-cold-{trial:02}" for device in ("s20fe", "y03") for trial in range(1, 11)}
    if cold_ids != expected_cold or any(row["trial_id"].rsplit("-", 1)[0] != f"{row['device_id']}-cold" for _, row in tables["cold-start-trials.csv"]):
        raise ValueError("Expected cold-start trials 01 through 10 for each published device.")
    expected_pairs = {(device, f"{device}-pair-{trial:02}") for device in ("s20fe", "y03") for trial in range(1, 6)}
    if len(pairs) != 10 or {key[1::2] for key in pairs} != expected_pairs:
        raise ValueError("Expected memory pairs 01 through 05 for each published device.")
    if any(row["trial_id"] != f"{row['device_id']}-memory-{row['pair_id'][-2:]}-{row['phase']}" for _, row in tables["memory-usage-trials.csv"]):
        raise ValueError("Memory trial IDs must agree with their device, pair number, and phase.")
    split_roles = defaultdict(set)
    for _, row in tables["apk-splits.csv"]:
        split_roles[row["artifact_id"]].add(row["archive_role"])
    expected_roles = {"base", "arm64-v8a", "english", "density", "install-time"}
    if len(split_roles) != 2 or any(roles != expected_roles for roles in split_roles.values()):
        raise ValueError("Expected base, ABI, language, density, and install-time archives for each published APK set.")
    for key, denominator in ((('ga-top-countries', 'country'), 89), (('ga-top-models', 'device_model'), 33)):
        counts = cohorts[key]
        if len(counts) != 7 or sum(count for count, _ in counts) != denominator or counts[0][1] != denominator:
            raise ValueError(f"Published audience cohort {key} must contain seven displayed rows summing to {denominator}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    try:
        tables = validate(args.data_dir)
    except (ValueError, OSError, csv.Error) as error:
        print(f"Validation error: {error}", file=sys.stderr)
        return 1
    for name, rows in tables.items():
        print(f"{name}: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
