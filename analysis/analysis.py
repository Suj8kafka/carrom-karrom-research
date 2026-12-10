# SPDX-License-Identifier: MIT
"""Summarize the case study's recorded measurements and approved aggregates."""

import argparse
import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from figures import generate_figures
from validate_data import integer, number, pair_memory, read_rows, required_value, validate


ROOT = Path(__file__).resolve().parents[1]


def describe(values):
    """Inclusive, linearly interpolated quartiles and sample standard deviation."""
    q1, median, q3 = statistics.quantiles(values, n=4, method="inclusive") if len(values) > 1 else (values[0],) * 3
    return {"n": len(values), "mean": statistics.mean(values), "median": median,
            "sample_sd": statistics.stdev(values) if len(values) > 1 else None,
            "minimum": min(values), "maximum": max(values), "q1": q1, "q3": q3, "iqr": q3 - q1}


def summarize_trials(folder, filename, metric, group_fields):
    statuses = Counter({"ok": 0, "excluded": 0, "error": 0})
    groups = defaultdict(list)
    seen_trials = set()
    required = ("trial_id", "status", "notes", metric, *group_fields)
    for reference, row in read_rows(folder, filename, required):
        trial_id = required_value(row, "trial_id", reference)
        if trial_id in seen_trials:
            raise ValueError(f"{reference} repeats trial ID {trial_id}.")
        seen_trials.add(trial_id)
        status = row["status"]
        if status not in statuses:
            raise ValueError(f"{reference} needs a status of ok, excluded, or error.")
        statuses[status] += 1
        if status == "ok":
            group = tuple(required_value(row, field, reference) for field in group_fields)
            groups[group].append(integer(row[metric], metric, reference))
        else:
            required_value(row, "notes", reference)

    measurements = []
    for group, values in sorted(groups.items()):
        measurements.append({**dict(zip(group_fields, group, strict=True)), **describe(values)})
    return {"metric": metric, "trial_statuses": dict(statuses), "groups": measurements}


def summarize_apks(folder):
    fields = ("artifact_id", "apk_kind", "apk_bytes", "estimated_download_bytes", "source_id")
    measurements = []
    for reference, row in read_rows(folder, "apk-analysis.csv", fields):
        apk = {field: required_value(row, field, reference) for field in ("artifact_id", "apk_kind", "source_id")}
        apk["apk_bytes"] = integer(row["apk_bytes"], "apk_bytes", reference)
        estimate = row["estimated_download_bytes"]
        apk["estimated_download_bytes"] = integer(estimate, "estimated_download_bytes", reference) if estimate else None
        measurements.append(apk)
    return measurements


def summarize_audience(folder):
    categories = ("cohort_id", "source_type", "dimension", "category", "source_id")
    period_fields = ("period_start", "period_end", "period_note")
    fields = (*categories, *period_fields, "count", "denominator", "status")
    statuses = Counter({"reported": 0, "suppressed": 0, "unknown": 0})
    percentages = []
    for reference, row in read_rows(folder, "audience-demographics.csv", fields):
        status = row["status"]
        if status not in statuses:
            raise ValueError(f"{reference} needs a status of reported, suppressed, or unknown.")
        statuses[status] += 1
        if status != "reported":
            if row["count"]:
                raise ValueError(f"{reference} must leave the count blank for {status} data.")
            continue

        count = integer(row["count"], "count", reference)
        denominator = integer(row["denominator"], "denominator", reference)
        if not 0 <= count <= denominator or denominator == 0:
            raise ValueError(f"{reference} requires a positive denominator at least as large as the count.")
        percentages.append({
            **{field: required_value(row, field, reference) for field in categories},
            **{field: row[field] or None for field in period_fields},
            "count": count,
            "denominator": denominator,
            "percent": round(100 * count / denominator, 2),
        })
    return {"category_statuses": dict(statuses), "reported_categories": percentages}


def paired_changes(rows):
    records = []
    for (artifact, device, session, pair), phases in sorted(pair_memory(rows).items()):
        menu, gameplay = phases["menu"], phases["ai_gameplay"]
        if menu["status"] != "ok" or gameplay["status"] != "ok":
            continue
        baseline = int(menu["total_pss_kib"])
        value = int(gameplay["total_pss_kib"])
        records.append({"artifact_id": artifact, "device_id": device, "session_id": session, "pair_id": pair,
                        "menu_pss_kib": baseline, "gameplay_pss_kib": value, "difference_kib": value - baseline,
                        "percent_change": 100 * (value - baseline) / baseline})
    groups = defaultdict(list)
    for record in records:
        groups[record["artifact_id"], record["device_id"]].append(record)
    results = []
    for (artifact, device), group in sorted(groups.items()):
        differences = [row["difference_kib"] for row in group]
        baseline = statistics.mean(row["menu_pss_kib"] for row in group)
        results.append({"artifact_id": artifact, "device_id": device, "difference_kib": describe(differences),
                        "percent_change_relative_to_menu_mean": 100 * statistics.mean(differences) / baseline,
                        "within_pair_percent_change": describe([row["percent_change"] for row in group])})
    return {"pairs": records, "groups": results}


def build_summary(folder, tables):
    cold = summarize_trials(folder, "cold-start-trials.csv", "startup_ms", ("artifact_id", "device_id"))
    wait = summarize_trials(folder, "cold-start-trials.csv", "wait_time_ms", ("artifact_id", "device_id"))
    phases = ("artifact_id", "device_id", "phase")
    memory = summarize_trials(folder, "memory-usage-trials.csv", "total_pss_kib", phases)
    rss = summarize_trials(folder, "memory-usage-trials.csv", "total_rss_kib", phases)
    apks = summarize_apks(folder)
    for apk in apks:
        splits = [row for _, row in tables["apk-splits.csv"] if row["artifact_id"] == apk["artifact_id"]]
        apk["split_count"] = len(splits)
        apk["split_total_bytes"] = sum(int(row["apk_bytes"]) for row in splits)
        apk["device_id"] = splits[0]["device_id"]
    audience = summarize_audience(folder)
    sizes = [{"app": row["app_name"], "listed_mb": float(row["value"]), "date": row["observed_date"],
              "study_app": row["app_name"] == "Carrom Karrom (Blogger Nepal)"}
             for _, row in tables["competitor-analysis.csv"] if row["metric"] == "listed_download_size"]
    return {"cold_start": cold, "cold_wait": wait, "runtime_memory": memory, "runtime_rss": rss,
            "paired_memory": paired_changes(tables["memory-usage-trials.csv"]), "apk_sizes": apks,
            "installed_storage": [{**row, "total_mb_reported": float(row["total_mb_reported"])}
                                  for _, row in tables["installed-storage.csv"]],
            "audience": audience, "storefront": sizes,
            "competitor_download_mb": describe([row["listed_mb"] for row in sizes if not row["study_app"]]),
            "device_rows": len(tables["device-specifications.csv"]),
            "competitor_observations": len(tables["competitor-analysis.csv"])}


def compare_claims(folder, summary):
    lookup = {}
    for section, divisor in (("cold_start", 1), ("cold_wait", 1), ("runtime_memory", 1024)):
        for group in summary[section]["groups"]:
            key = group["device_id"] + (f"/{group['phase']}" if "phase" in group else "")
            lookup[section, key] = {field: group[field] / divisor for field in ("mean", "median", "sample_sd", "minimum", "maximum")}
            lookup[section, key]["n"] = group["n"]
    for group in summary["paired_memory"]["groups"]:
        stats = group["difference_kib"]
        lookup["paired_memory", group["device_id"]] = {
            "mean": stats["mean"] / 1024, "sample_sd": stats["sample_sd"] / 1024, "n": stats["n"],
            "percent": group["percent_change_relative_to_menu_mean"]}
    for apk in summary["apk_sizes"]:
        lookup["apk", apk["device_id"]] = {"combined_bytes": apk["split_total_bytes"]}
    lookup["competitors", "listed_size"] = summary["competitor_download_mb"]
    for row in summary["audience"]["reported_categories"]:
        lookup["audience", f"{row['cohort_id']}/{row['category']}"] = {"count": row["count"], "percent": 100 * row["count"] / row["denominator"]}

    report = []
    seen = set()
    fields = ("section", "group", "statistic", "reported", "tolerance", "unit", "source", "locator")
    for reference, row in read_rows(folder, "published-claims.csv", fields):
        key = row["section"], row["group"], row["statistic"]
        observed = lookup.get(key[:2], {}).get(key[2])
        if key in seen or observed is None or row["source"] not in {"ZEN-00", "ZEN-02"} or not row["locator"]:
            raise ValueError(f"{reference} duplicates or references an unsupported claim: {key}.")
        seen.add(key)
        expected = number(row["reported"], "reported", reference)
        tolerance = number(row["tolerance"], "tolerance", reference)
        report.append({**row, "reproduced": observed, "difference": observed - expected,
                       "passed": math.isclose(observed, expected, rel_tol=0, abs_tol=tolerance + 1e-9)})
    if not report:
        raise ValueError("The published claim register is empty.")
    return report


def write_summary(path, summary, report):
    lines = ["# Reproduction summary", "", "Launch values use Android activity TotalTime. Memory uses Total PSS in MiB.",
             "", "| Device | Launch n | Median (ms) | Mean menu PSS | Mean AI PSS | Paired n | Mean increase (MiB) |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    memory = {(row["device_id"], row["phase"]): row for row in summary["runtime_memory"]["groups"]}
    paired = {row["device_id"]: row["difference_kib"] for row in summary["paired_memory"]["groups"]}
    for group in summary["cold_start"]["groups"]:
        device = group["device_id"]
        lines.append(f"| {device} | {group['n']} | {group['median']:.0f} | {memory[device, 'menu']['mean']/1024:.2f} | "
                     f"{memory[device, 'ai_gameplay']['mean']/1024:.2f} | {paired[device]['n']} | {paired[device]['mean']/1024:.2f} |")
    failures = [check for check in report if not check["passed"]]
    lines.extend(["", f"Matched {len(report)-len(failures)} of {len(report)} numerical checks within documented rounding tolerances.",
                  "", "See [claim checks](claim-checks.csv) for observed and reported values and [findings](../findings.md) for evidence limitations."])
    if failures:
        lines.extend(["", "## Numerical discrepancies", ""])
        for check in failures:
            lines.append(f"- {check['section']} / {check['group']} / {check['statistic']} reported {check['reported']}, reproduced {check['reproduced']:.6g} ({check['unit']}).")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "charts")
    parser.add_argument("--no-charts", action="store_true", help="Write the summaries without drawing charts.")
    args = parser.parse_args()

    try:
        tables = validate(args.data_dir)
        summary = build_summary(args.data_dir, tables)
        report = compare_claims(args.data_dir, summary)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        summary_path = args.output_dir / "summary.json"
        summary_path.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
        with (args.output_dir / "claim-checks.csv").open("w", encoding="utf-8", newline="") as destination:
            writer = csv.DictWriter(destination, fieldnames=list(report[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(report)
        write_summary(args.output_dir / "summary.md", summary, report)
        print(f"Summary written to {summary_path}")
        if not args.no_charts:
            generate_figures(tables, summary, args.output_dir)
        print(f"Published claims matched: {sum(check['passed'] for check in report)}/{len(report)}")
        return int(any(not check["passed"] for check in report))
    except (OSError, ValueError, csv.Error, ImportError) as error:
        print(f"Analysis error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
