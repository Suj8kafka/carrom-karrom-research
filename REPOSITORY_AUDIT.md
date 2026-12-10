# Repository audit

The baseline at `8756cf5` had six research CSVs, source notes, and a partial analysis with two PNGs. Launch and memory summaries lacked key descriptive statistics, paired analysis, and automated checks. The split-APK inventory and installed-storage values were present in the supplement but absent from the repository. The full analysis now runs from the checked-in data, with schema validation, claim checks, tests, and a GitHub Actions workflow.

## Verified results

- The primary series contains 20 successful cold launches and 20 memory observations in 10 menu/gameplay pairs. The launch analysis keeps the 293 ms Samsung observation. All six original CSVs are byte-for-byte unchanged.
- All 89 registered comparisons agree within the documented tolerances. These include launch, memory, split-APK, storefront, and audience values. The [generated claim checks](results/charts/claim-checks.csv) show the reported value, reproduced value, difference, and tolerance.
- The hosted reproducibility workflow passed at commit `95b04af` on Ubuntu 24.04 with Python 3.13.5. It validated the datasets, ran the test suite, regenerated the figures and summaries, and uploaded the results. [GitHub Actions run and artifact](https://github.com/Suj8kafka/carrom-karrom-research/actions/runs/48520323503)
- The tested devices ran Android 13 and Android 16. `minSdkVersion` 19 declares Android 4.4 as the minimum. The benchmark and historical dashboard establish no performance measurements on Android 4.4 or 5.x.
- The tracked research materials use study IDs and aggregate audience rows. A review of tracked files and available Git history found no credential indicators, raw device serials, private analytics screenshots, APKs, proprietary source code, or confidential design files. The original [licensing terms](LICENSE) still apply.

## Source differences and scope

| Item | Verified interpretation |
| --- | --- |
| Manuscript version | The audit brief references v2.0. Zenodo metadata and the deposited manuscript identify the accessible version as v2.2. [Zenodo record](https://doi.org/10.5281/zenodo.24742185) |
| Companion CSVs | The manuscript refers to companion CSVs. The record deposits three PDFs. The repository CSVs transcribe the published evidence. |
| Launch times | Every successful `TotalTime` is below one second. One Vivo `WaitTime` is 1,022 ms. These fields describe different ADB timings. |
| Installed storage | The 43.53 MB and 48.70 MB values come from Settings screenshots with inferred device attribution. Split-APK bytes and storefront download sizes come from separate measurements. |
| Audience denominators | The country table totals 89 and the device table totals 33 for their respective seven displayed rows. Full dashboard denominators and exact date ranges are unavailable. |

## Evidence requiring author input

- Original ADB logs, build identifiers or shareable APK fingerprints, and confirmation of which device appears in each installed-storage screenshot.
- Exact dashboard collection periods, metric definitions, and full denominators if disclosable. Keep analytics exports aggregate and respect suppression.
- Dated design iterations, permitted screenshots, and confirmation of implementation decisions or division of work where the public sources give limited detail.

See the [claim-to-evidence map](documentation/evidence-provenance.md), [limitations](documentation/limitations.md), and [release notes](documentation/release-notes.md) for provenance and reproducibility steps.
