# Experimental protocol

The published benchmark used Carrom Karrom 2.8.4 (build 26) on a Samsung Galaxy S20 FE and a Vivo Y03. The steps below document the reported baseline and identify setup details to record in a replication. [Preprint and technical supplement](https://doi.org/10.5281/zenodo.24742185)

## Setup

1. Select an authorized APK or installable APK split set. Assign an `artifact_id`, record its version and build variant, and hash the artifact used in the test.
2. Assign a study `device_id`. Record the Android build, device specifications, available storage, power mode, charging state, refresh rate, and relevant network state. Use a new device entry for a materially different test configuration.
3. Keep the test environment consistent across comparable sessions. Record the run order, ambient or device thermal observations where available, and background activity that could affect measurements.
4. Record compatibility separately from performance. Attempt installation, launch to the first screen, and enter a match. Save the outcome and supporting evidence for each device and build in the evidence register.

## Cold launch

- Complete initial installation and setup before the timed series. Use the same app data state and launch activity for each comparable trial.
- The published primary series includes ten recorded trials per device. Keep pilot or diagnostic launches labeled separately from that series.
- Force-stop the app before each recorded launch. Wait three seconds, then run `am start -W` for the same activity. Record `LaunchState`, `TotalTime`, and `WaitTime`. The published series used a nominal 15-second pause after each launch and the device's usual OS caches.
- Treat launch failures, interruptions, and missing timing output as explicit statuses. Preserve the raw record and the reason for exclusion. A successful but slow launch remains a measurement.
- Compare medians, observed ranges, and counts within each build and device. Keep first-install and other definitions of launch in separate series.

## Runtime memory

- Follow the published paired sequence for five trials per device. Force-stop and launch, reach the main menu, wait approximately 30 seconds, and sample. Enter an AI match without restarting the process, wait approximately 30 seconds, and sample again. Preserve the shared `pair_id`.
- The published repeated memory series used wireless debugging and one active phone at a time. Record the elapsed time and network, battery, thermal, and background conditions when replicating the study.
- Keep the same process scope across readings. If a build uses several processes, document the selected process scope and use it consistently. Store PSS in KiB and record RSS separately when available.

## APK, competitor, and audience evidence

- Measure APK size on the exact artifact that was tested. Identify a standalone versus split delivery and keep raw APK bytes separate from an estimated download size or installed size.
- Record competitor observations using the same rubric, locale where relevant, and collection window. Keep advertised and observed attributes distinguishable in the source notes.
- Store audience data as approved aggregates by source and period. Set a small-cell suppression rule before entering demographic breakdowns. Retain missing or suppressed statuses without reconstructing hidden values.

See [ADB commands](adb-commands.md) for tool output and [evidence provenance](../documentation/evidence-provenance.md) for the record format.
