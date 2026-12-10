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
