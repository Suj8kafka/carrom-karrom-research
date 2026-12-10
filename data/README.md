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
| `apk-analysis.csv` | One inspected artifact. `apk_bytes` is the raw size. `estimated_download_bytes` is the tool's download estimate. `apk_kind` describes the delivery form. `min_sdk` and `target_sdk` are Android API levels. Separate multiple ABI values with a vertical bar. |
| `apk-splits.csv` | One archive role per extracted APK set. Sizes are exact bytes. SHA-256 digests are transcribed from the technical supplement. |
| `installed-storage.csv` | One Android Settings total per inferred device label. MB values preserve the displayed precision. |
| `device-specifications.csv` | One device and OS configuration. `memtotal_kib` comes from the OS-reported total. `ram_mib` is available for nominal RAM when published in MiB. `resolution` is `widthxheight` in pixels. |
| `competitor-analysis.csv` | One storefront attribute per app and collection date. `observed_date` uses `YYYY-MM-DD`. Unit and value preserve the table's displayed precision and bands. |
| `audience-demographics.csv` | One category in a published breakdown. The denominator covers the top seven displayed rows for that cohort. `period_note` records approximate timing where exact bounds were unavailable. |
| `published-claims.csv` | One published statistic per section, group and metric. `reported` and absolute `tolerance` are in the named unit. Source and locator identify the table or section. |

## Archived inventory and missing metadata

| Table | Rows | Source and scope |
| --- | ---: | --- |
| Cold launch | 20 | ZEN-01 pp. 1 and 3 and ZEN-02 §4. Ten successful COLD launches per device. |
| Runtime memory | 20 | ZEN-01 p. 1 and ZEN-02 §5. Five menu/gameplay pairs per device. |
| APK configurations and splits | 2 and 10 | ZEN-02 §2 and Appendix B. Five archives per configuration. |
| Devices and storage | 2 each | ZEN-02 §§1 and 3. The storage screenshot device labels are inferred. |
| Google Play observations | 35 | ZEN-00 Table 3. Seven apps and five listing fields per app. |
| Audience categories | 14 | ZEN-00 Tables 6 and 7. Seven displayed categories per breakdown. |
| Numerical claims | 89 | ZEN-00 and ZEN-02. Check targets at the published precision. |

The primary trial tables omit timestamps because exact per-trial times are unavailable in the public export. Device OS build strings, nominal RAM in MiB, refresh rates, some physical display/SoC fields, APK build variants and download estimates, listing locale and versions, and exact dashboard periods are also incomplete. Device API levels are derived from the reported Android versions. The combined APK rows carry SHA-256 provenance through their five member archives. The analyzed data derives from published transcriptions. Direct examination of original logs, APK binaries, and dashboard exports remains pending.

Run `python analysis/validate_data.py` to check exact headers, duplicate keys, numeric ranges, cross-table IDs, trial numbering, pairs, totals, and archived coverage. The script exits with a nonzero status and a source row or group on failure.

Use unique `trial_id` values within each trial table. For future trials, set `status` to `ok`, `excluded`, or `error` and document the reason for failures and exclusions. The existing CSVs reproduce the primary series. The technical supplement records the earlier diagnostic and preliminary captures separately. [Technical supplement](https://zenodo.org/records/24742185)

Use audience `status` values `reported`, `suppressed`, or `unknown`. Record counts only on reported rows. Use the source's denominator for that breakdown and record how unknown or suppressed categories were handled. Avoid entering single-person records, identifiers, or breakdowns that disclose suppressed groups.

Keep raw logs, device identifiers, binaries, and restricted data in approved storage outside the tracked tables. Record shareable source references and file hashes in the evidence register.
