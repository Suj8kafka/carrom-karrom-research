# Data dictionary

These UTF-8 CSVs transcribe published measurements and aggregates from Sujeet Khadka's Zenodo preprint and supporting PDFs under CC BY 4.0. The CSV transformation adds study IDs and long-format listing metrics, and preserves the published numerical values and rounded storefront counts. Blank fields represent details the source did not supply. IDs resolve to the [evidence register](../documentation/evidence-provenance.md). [Zenodo record](https://doi.org/10.5281/zenodo.24742185) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## Common fields

| Field | Meaning |
| --- | --- |
| `artifact_id` | Study ID for an exact app build. See the APK table for its identity. |
| `device_id` | Study ID for a device and OS configuration. Keep hardware serials out of the dataset. |
| `session_id` | ID for a test session with its conditions recorded in the evidence register. |
| `source_id` | Reference to the [evidence register](../documentation/evidence-provenance.md). |
| `recorded_at_utc`, `observed_at_utc` | Timestamp in ISO 8601 UTC format. |
| `notes` | A short explanation of deviations, uncertainty, or the measurement context. |

## Measurement tables

| File | Row definition and measurement fields |
| --- | --- |
| `cold-start-trials.csv` | One successful process-cold launch from the primary series. `startup_ms` is Android's `TotalTime`. `wait_time_ms` records Android's separate `WaitTime` for the same launch. |
| `memory-usage-trials.csv` | One sampled state. Each `pair_id` links the menu and AI gameplay readings of a trial. `total_pss_kib` is the primary measure and `total_rss_kib` is reported separately. |
| `apk-analysis.csv` | One inspected artifact. `apk_bytes` is the raw size. `estimated_download_bytes` is the tool's download estimate. `apk_kind` describes the delivery form. `min_sdk` and `target_sdk` are Android API levels. Use `|` between multiple ABI values. |
| `device-specifications.csv` | One device and OS configuration. `memtotal_kib` comes from the OS-reported total. `ram_mib` is available for nominal RAM when published in MiB. `resolution` is `widthxheight` in pixels. |
| `competitor-analysis.csv` | One storefront attribute per app and collection date. `observed_date` uses `YYYY-MM-DD`. Unit and value preserve the table's displayed precision and bands. |
| `audience-demographics.csv` | One category in a published breakdown. The denominator covers the top seven displayed rows for that cohort. `period_note` records approximate timing where exact bounds were unavailable. |

Use unique `trial_id` values within each trial table. For future trials, set `status` to `ok`, `excluded`, or `error` and document the reason for failures and exclusions. The existing CSVs reproduce the primary series. The technical supplement records the earlier diagnostic and preliminary captures separately. [Technical supplement](https://zenodo.org/records/24742185)

Use audience `status` values `reported`, `suppressed`, or `unknown`. Record counts only on reported rows. Use the source's denominator for that breakdown and record how unknown or suppressed categories were handled. Avoid entering single-person records, identifiers, or breakdowns that disclose suppressed groups.

Keep raw logs, device identifiers, binaries, and restricted data in approved storage outside the tracked tables. Record shareable source references and file hashes in the evidence register.
