# SPDX-License-Identifier: MIT
"""Draw the validated observations and derived comparisons."""

from collections import defaultdict
from statistics import median

BLUE, ORANGE, GRAY = "#0072B2", "#D55E00", "#667685"
FIGURES = ("cold-start", "memory-pairs", "memory-usage", "memory-change", "package-storage",
           "storefront-downloads", "audience-country", "audience-device")


def generate_figures(tables, summary, output):
    from matplotlib import rc_context
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator

    devices = {row["device_id"]: row["model"].split(" (")[0] for _, row in tables["device-specifications.csv"]}
    order = sorted(devices)

    def chart(title, qualification, panels=1):
        figure = Figure(figsize=(7.2, 4.4), layout="constrained")
        FigureCanvasAgg(figure)
        figure.suptitle(title + "\n" + qualification, fontsize=11, ha="center", linespacing=1.55)
        axes = figure.subplots(1, panels, sharey=panels > 1, squeeze=False)[0]
        for axis in axes:
            axis.spines[["top", "right"]].set_visible(False)
            axis.set_axisbelow(True)
            axis.grid(axis="y", color="#E1E6EB", linewidth=0.7)
        return figure, axes

    def save(figure, name):
        figure.savefig(output / f"{name}.png", dpi=300, metadata={"Software": "Matplotlib"})
        svg = output / f"{name}.svg"
        figure.savefig(svg, metadata={"Date": None})
        lines = svg.read_text(encoding="utf-8").split("\n")
        svg.write_text("\n".join(line.rstrip() for line in lines), encoding="utf-8", newline="\n")
        figure.clear()

    def points(axis, where, values, color, marker="o"):
        # Fixed offsets expose ties without random jitter or changes to the measured values.
        x = [where + (i - (len(values) - 1) / 2) * min(.052, .42 / len(values)) for i in range(len(values))]
        axis.scatter(x, values, s=32, color=color, marker=marker, edgecolor="white", linewidth=.35, zorder=3)
        axis.hlines(median(values), where - .23, where + .23, color="#152430", linewidth=1.6, zorder=2)

    def bars(axis, labels, values, colors, value_labels):
        axis.grid(False, axis="y")
        axis.grid(axis="x", color="#E1E6EB", linewidth=.7)
        objects = axis.barh(labels, values, color=colors, height=.64)
        axis.bar_label(objects, labels=value_labels, padding=4, fontsize=8)
        axis.margins(x=.21)
        axis.set_xlim(left=0)
        axis.invert_yaxis()

    with rc_context({"font.family": "DejaVu Sans", "font.size": 9, "svg.hashsalt": "carrom-karrom-v1",
                     "svg.fonttype": "none", "text.color": "#152430", "axes.labelcolor": "#152430"}):
        cold = defaultdict(list)
        for _, row in tables["cold-start-trials.csv"]:
            if row["status"] == "ok":
                cold[row["device_id"]].append(int(row["startup_ms"]))
        figure, (axis,) = chart("Cold activity launch", "Android TotalTime · dots are launches · lines are medians")
        for idx, device in enumerate(order):
            points(axis, idx, cold[device], (BLUE, ORANGE)[idx % 2])
        axis.set_xticks(range(len(order)), [f"{devices[device]}\n(n={len(cold[device])})" for device in order])
        axis.set_xlim(-.55, len(order) - .45)
        axis.set_ylim(bottom=0)
        axis.set_ylabel("TotalTime (ms)")
        save(figure, "cold-start")

        pairs = defaultdict(list)
        for row in summary["paired_memory"]["pairs"]:
            pairs[row["device_id"]].append(row)
        figure, axes = chart("Paired menu and AI gameplay memory", "Each line connects samples from the same process", len(order))
        for idx, device in enumerate(order):
            axis = axes[idx]
            for row in pairs[device]:
                axis.plot([0, 1], [row["menu_pss_kib"] / 1024, row["gameplay_pss_kib"] / 1024],
                          "o-", markersize=4, linewidth=1, alpha=.72, color=(BLUE, ORANGE)[idx % 2])
            axis.set_xticks([0, 1], ["Menu", "AI gameplay"])
            axis.set_title(f"{devices[device]} (n={len(pairs[device])} pairs)", fontsize=9)
            axis.set_xlim(-.25, 1.25)
        axes[0].set_ylabel("Total PSS (MiB)")
        save(figure, "memory-pairs")

        raw_memory = defaultdict(list)
        for _, row in tables["memory-usage-trials.csv"]:
            if row["status"] == "ok":
                raw_memory[row["device_id"], row["phase"]].append(int(row["total_pss_kib"]) / 1024)
        figure, (axis,) = chart("Runtime memory by device and state", "Dots are observations · lines are medians")
        for idx, device in enumerate(order):
            for phase, offset, color, marker in (("menu", -.24, BLUE, "o"), ("ai_gameplay", .24, ORANGE, "s")):
                points(axis, idx + offset, raw_memory[device, phase], color, marker)
        axis.scatter([], [], color=BLUE, marker="o", label="Menu")
        axis.scatter([], [], color=ORANGE, marker="s", label="AI gameplay")
        axis.legend(loc="upper left", frameon=False)
        axis.set_xticks(range(len(order)), [f"{devices[device]}\n(n={len(raw_memory[device, 'menu'])} per state)" for device in order])
        axis.set_xlim(-.57, len(order) - .43)
        axis.set_ylabel("Total PSS (MiB)")
        save(figure, "memory-usage")

        figure, (axis,) = chart("Paired gameplay memory change", "AI gameplay minus menu · lines are medians")
        for idx, device in enumerate(order):
            points(axis, idx, [row["difference_kib"] / 1024 for row in pairs[device]], (BLUE, ORANGE)[idx % 2])
        axis.axhline(0, color=GRAY, linewidth=.9)
        axis.set_xticks(range(len(order)), [f"{devices[device]}\n(n={len(pairs[device])} pairs)" for device in order])
        axis.set_xlim(-.55, len(order) - .45)
        axis.set_ylabel("Change in Total PSS (MiB)")
        save(figure, "memory-change")

        figure, axes = chart("Package footprint and Settings storage", "Two distinct measures · storage device labels are inferred", 2)
        archives = {row["device_id"]: row["split_total_bytes"] / 1_000_000 for row in summary["apk_sizes"]}
        storage = {row["device_id"]: row["total_mb_reported"] for row in summary["installed_storage"]}
        for axis, values, title, color in ((axes[0], archives, "Extracted APK sets (decimal MB)", BLUE),
                                           (axes[1], storage, "Installed storage (MB as shown)", ORANGE)):
            rects = axis.bar(range(len(order)), [values[device] for device in order], width=.63, color=color)
            axis.bar_label(rects, fmt="%.2f", padding=4, fontsize=8)
            axis.set_ylim(0, 1.2 * max(*archives.values(), *storage.values()))
            axis.set_title(f"{title}\nn={len(values)}", fontsize=9)
            axis.set_xticks(range(len(order)), [devices[device] for device in order])
        axes[0].set_ylabel("Size (MB)")
        save(figure, "package-storage")

        entries = sorted(summary["storefront"], key=lambda row: row["listed_mb"])
        figure, (axis,) = chart("Listed Google Play download sizes", f"One listing per app · n={len(entries)} · {entries[0]['date']}")
        bars(axis, [row["app"].rsplit(" (", 1)[0] for row in entries], [row["listed_mb"] for row in entries],
             [BLUE if row["study_app"] else GRAY for row in entries], [f"{row['listed_mb']:g}" for row in entries])
        axis.set_xlabel("Listed download size (MB)")
        save(figure, "storefront-downloads")

        for cohort, title, filename in (("ga-top-countries", "Historical audience by country", "audience-country"),
                                         ("ga-top-models", "Historical audience by device model", "audience-device")):
            entries = [row for row in summary["audience"]["reported_categories"] if row["cohort_id"] == cohort]
            figure, (axis,) = chart(title, f"Google Analytics snapshot, circa 2025 · top seven displayed rows · n={entries[0]['denominator']}")
            bars(axis, [row["category"] for row in entries], [row["count"] for row in entries], BLUE,
                 [f"{row['count']} ({row['percent']:.1f}%)" for row in entries])
            axis.xaxis.set_major_locator(MaxNLocator(integer=True))
            axis.set_xlabel("Users in displayed rows")
            save(figure, filename)
