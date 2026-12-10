# SPDX-License-Identifier: MIT
"""Summarize the case study's recorded measurements and approved aggregates."""

import argparse
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_rows(folder, filename, required):
    with (folder / filename).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        missing = set(required) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{filename} is missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            reference = f"{filename}, line {reader.line_num}"
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{reference} has the wrong number of cells.")
            yield reference, {key: value.strip() for key, value in row.items()}


def integer(value, field, reference):
    try:
        number = int(value)
    except ValueError:
        raise ValueError(f"{reference} needs a whole number in {field}.") from None
    if number < 0:
        raise ValueError(f"{reference} needs a nonnegative value in {field}.")
    return number


def required_value(row, field, reference):
    if not row[field]:
        raise ValueError(f"{reference} is missing a value in {field}.")
    return row[field]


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
        measurements.append({
            **dict(zip(group_fields, group, strict=True)),
            "n": len(values),
            "median": statistics.median(values),
            "minimum": min(values),
            "maximum": max(values),
        })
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


def save_chart(groups, path, title, unit, divisor):
    if not groups:
        path.unlink(missing_ok=True)
        return

    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    labels = []
    for group in groups:
        label = f"{group['artifact_id']} / {group['device_id']}"
        if "phase" in group:
            label += f" / {group['phase'].replace('ai_', 'AI ').replace('_', ' ')}"
        labels.append(f"{label} (n={group['n']})")

    figure = Figure(figsize=(9, max(2.8, 0.45 * len(groups) + 1.5)), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.add_subplot()
    medians = [group["median"] / divisor for group in groups]
    bars = axes.barh(labels, medians, color="#246c78")
    axes.bar_label(bars, fmt="%.2f", padding=4)
    axes.margins(x=0.16)
    axes.set_xlim(left=0)
    axes.set_title(title, loc="left")
    axes.set_xlabel(unit)
    axes.invert_yaxis()
    figure.savefig(path, dpi=160)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "charts")
    parser.add_argument("--no-charts", action="store_true", help="Write the summaries without drawing charts.")
    args = parser.parse_args()

    try:
        cold = summarize_trials(args.data_dir, "cold-start-trials.csv", "startup_ms", ("artifact_id", "device_id"))
        memory = summarize_trials(args.data_dir, "memory-usage-trials.csv", "total_pss_kib", ("artifact_id", "device_id", "phase"))
        apks = summarize_apks(args.data_dir)
        audience = summarize_audience(args.data_dir)
        devices = sum(1 for _ in read_rows(args.data_dir, "device-specifications.csv", ("device_id",)))
        competitors = sum(1 for _ in read_rows(args.data_dir, "competitor-analysis.csv", ("observation_id",)))
        summary = {
            "cold_start": cold,
            "runtime_memory": memory,
            "apk_sizes": apks,
            "audience": audience,
            "device_rows": devices,
            "competitor_observations": competitors,
        }

        args.output_dir.mkdir(parents=True, exist_ok=True)
        summary_path = args.output_dir / "summary.json"
        summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(f"Cold-start trials: {cold['trial_statuses']}")
        print(f"Memory trials: {memory['trial_statuses']}")
        print(f"APK artifacts: {len(apks)}. Audience categories: {audience['category_statuses']}")
        print(f"Summary written to {summary_path}")
        if not args.no_charts:
            save_chart(cold["groups"], args.output_dir / "cold-start.png", "Median cold launch time", "Milliseconds", 1)
            save_chart(memory["groups"], args.output_dir / "memory-usage.png", "Median runtime memory", "PSS (MiB)", 1024)
    except (OSError, ValueError, csv.Error, ImportError) as error:
        print(f"Analysis error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
