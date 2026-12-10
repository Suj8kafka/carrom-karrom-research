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

The [launch chart](charts/cold-start.png) and [memory chart](charts/memory-usage.png) show group medians with sample sizes. Recreate them by running `python analysis/analysis.py` from the repository root.
