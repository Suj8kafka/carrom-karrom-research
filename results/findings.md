# Findings

These findings reproduce descriptive observations from the published Carrom Karrom case study for version 2.8.4, build 26. [Preprint and technical supplement](https://doi.org/10.5281/zenodo.24742185)

| Research question | Observation | Dataset and source IDs | Count or coverage | Interpretation and limits |
| --- | --- | --- | --- | --- |
| APK footprint | Combined installed APK files totaled 37,427,868 bytes for the Galaxy S20 FE and 37,419,636 bytes for the Vivo Y03. | [APK table](../data/apk-analysis.csv), ZEN-02 | Two five-file split sets | The figures measure the extracted APK sets. The Play listing download estimate is a separate metric. |
| Cold activity launch | Median Android `TotalTime` was 694 ms on the Galaxy S20 FE and 582 ms on the Vivo Y03. | [Cold-start trials](../data/cold-start-trials.csv), ZEN-01 and ZEN-02 | Ten trials per device | The metric describes Android-reported activity launch timing. |
| Runtime memory | Mean AI gameplay PSS was 275.51 MiB on the Galaxy S20 FE and 375.05 MiB on the Vivo Y03. Mean paired increases from the menu were 13.63 and 80.89 MiB, respectively. | [Memory trials](../data/memory-usage-trials.csv), ZEN-01 and ZEN-02 | Five menu and gameplay pairs per device | The devices varied in hardware, OS, and configuration, so the study cannot isolate a cause for the difference. |
| Android coverage | Runtime measurements cover physical devices on Android 13 and 16. The examined artifact declares API level 19 as its minimum. | [Device specifications](../data/device-specifications.csv) and [APK table](../data/apk-analysis.csv), ZEN-02 | Two physical phones | The minimum SDK records declared compatibility. |
| Store comparison | The published Google Play snapshot lists Carrom Karrom at 14.20 MB and six competing titles at 84 to 253 MB. | [Competitor observations](../data/competitor-analysis.csv), ZEN-00 Table 3 | Listings observed November 28, 2026 | Storefront size and download bands can vary by context. |
| Audience | The top seven displayed country rows sum to 89 users. The top seven displayed device models sum to 33, including 31 attributed to Samsung models released in 2014 or 2015. | [Audience aggregates](../data/audience-demographics.csv), ZEN-00 Tables 6 and 7 | Two truncated dashboard breakdowns | Each share uses its own displayed-row denominator. |

## Statistical conventions and checks

The launch and memory summaries report sample count, mean, median, sample standard deviation with denominator n − 1, range, first and third quartiles, and interquartile range. Quartiles use inclusive linear interpolation at rank `(n − 1) × p` on zero-indexed ordered values. The preprint does not report quartiles, so these are additional descriptive estimates. All 20 successful cold launches are included, including the 293 ms Samsung observation. `TotalTime` and `WaitTime` each have their own summary. `TotalTime` describes Android's reported activity launch and is distinct from fully interactive startup.

Memory changes use gameplay minus menu within the same device, session, build, and trial pair. Each sample's PSS and RSS are reported in KiB in the data and the machine-readable summaries. Charts convert PSS to MiB by dividing by 1,024. The published relative change is 100 × mean paired difference ÷ mean paired menu PSS. The JSON also gives the distribution of within-pair percentage changes with each pair's own menu PSS as the denominator.

Each [registered claim](../data/published-claims.csv) declares an absolute tolerance in the stated unit. Counts and exact integer totals use zero. Rounded values use half a unit in the last reported decimal place, such as 0.005 MiB for two decimals or 0.05 percentage points for one decimal, with a numerical allowance of 10⁻⁹. All 89 checks matched. See [numerical comparisons](charts/claim-checks.csv) and the [reproduction summary](charts/summary.md). Interpretive and source discrepancies are recorded in the [audit](../REPOSITORY_AUDIT.md).

## Figures

| Figure | PNG | SVG |
| --- | --- | --- |
| Cold activity launches with individual observations | [PNG](charts/cold-start.png) | [SVG](charts/cold-start.svg) |
| Menu to AI gameplay paired PSS | [PNG](charts/memory-pairs.png) | [SVG](charts/memory-pairs.svg) |
| Runtime PSS by device and state | [PNG](charts/memory-usage.png) | [SVG](charts/memory-usage.svg) |
| Within-trial change in PSS | [PNG](charts/memory-change.png) | [SVG](charts/memory-change.svg) |
| Extracted split APK footprint and installed storage | [PNG](charts/package-storage.png) | [SVG](charts/package-storage.svg) |
| Historical Play storefront download sizes | [PNG](charts/storefront-downloads.png) | [SVG](charts/storefront-downloads.svg) |
| Historical audience countries, displayed rows | [PNG](charts/audience-country.png) | [SVG](charts/audience-country.svg) |
| Historical audience device models, displayed rows | [PNG](charts/audience-device.png) | [SVG](charts/audience-device.svg) |

Run `python analysis/analysis.py` to regenerate the figures. Installed storage values come from Settings screenshots with inferred device labels. Audience bars describe the displayed rows in historical snapshots.
