# Evidence provenance

Give each source a stable `source_id`. Use it in data rows, design decisions, and findings so readers can trace claims to the original record. Record tool versions, test conditions, and timestamps for measurements. Store raw records in an approved location and track which versions are shared.

| Source ID | Date or period | Type | Build or study device ID | Collection method and conditions | Reference or SHA-256 | Sharing status |
| --- | --- | --- | --- | --- | --- | --- |
| ZEN-00 | December 2, 2026 | Published preprint | Carrom Karrom | Metadata and original study in the Zenodo deposit | [DOI 10.5281/zenodo.24742185](https://doi.org/10.5281/zenodo.24742185) | CC BY 4.0 |
| ZEN-01 | December 2, 2026 | Experimental data supplement | Carrom Karrom | Source attachment `Carrom_Karrom_experimental_data.pdf` | [Zenodo deposit and files](https://zenodo.org/records/24742185) | CC BY 4.0 |
| ZEN-02 | December 2, 2026 | Technical supplement | Carrom Karrom | Source attachment `Carrom_Karrom_Technical_Research_Supplement.pdf` | [Zenodo deposit and files](https://zenodo.org/records/24742185) | CC BY 4.0 |

## Source types

- **Benchmark output**. Include the command, tool version, build, test session, and parser or transcription method.
- **Design artifacts**. Include the version and acquisition date. Identify retrospective notes and preserve source attribution.
- **Competitor observations**. Include the source URL or authorized observation record, locale, and access date.
- **Audience aggregates**. Record the source population, time window, extraction method, denominator, and disclosure restrictions. Keep direct identifiers and restricted logs outside tracked files.

When transforming source evidence, keep the path from source to table explicit. Record corrections as an amendment and update any findings that rely on them.

## Claim-to-evidence map

| Claim or context | Evidence classification | Where to verify |
| --- | --- | --- |
| Launch counts, medians, means and range | Transcribed observations and derived statistics | ZEN-01 pp. 1 and 3, ZEN-02 §4, [launch trials](../data/cold-start-trials.csv), [claim checks](../results/charts/claim-checks.csv) |
| Menu and AI gameplay Total PSS and paired change | Transcribed observations and derived statistics | ZEN-01 p. 1, ZEN-02 §5, [memory trials](../data/memory-usage-trials.csv), [summary](../results/charts/summary.json) |
| Extracted footprint and declared `minSdkVersion 19` | APK metadata transcribed from report | ZEN-02 §§1–2 and Appendix B, [APK configurations](../data/apk-analysis.csv), [split counts and hashes](../data/apk-splits.csv) |
| Settings-reported installed storage | Captured totals with inferred device attribution | ZEN-02 §3 and Appendix B, [storage table](../data/installed-storage.csv) |
| Physical benchmarks began from Android 13 and 16 configurations | Transcribed device metadata | ZEN-02 §1, [device table](../data/device-specifications.csv) |
| Storefront comparisons and historical device and country coverage | Reported listing values and truncated aggregate rows | ZEN-00 Tables 3, 6 and 7, [competitor](../data/competitor-analysis.csv) and [audience](../data/audience-demographics.csv) data |
| Initial design and later visual and interaction changes | Author account and published before/after figures | ZEN-00 §3 and Figures 1–2, [design history](../design/design-evolution.md) |
| Inferred adoption, usability, accessibility or legacy-device performance effects | Unverified explanations outside the measured outcomes | [Limitations](limitations.md) |

The Zenodo API listed manuscript v2.2 and the two supplements. All three downloaded PDFs matched the repository record's published MD5 checksums. The [dataset inventory](../data/README.md) notes where access was limited to PDF transcriptions. The reproducibility artifact carries dataset records and derived figures. Distributable evidence for any original Figma files, APKs or developer material requires separate confirmation. [Zenodo record](https://zenodo.org/records/24742185)

The launch and memory claims were checked against the published tables. Original ADB logs and APK binaries were unavailable for independent verification, and the installed-storage device labels are inferred. The audience claims use the displayed dashboard rows. Exact periods, full denominators, and original aggregate exports remain unavailable. The design history draws on the author's account and published figures. Dated Figma versions, original screenshots cleared for sharing, and developer confirmation still require author input.
