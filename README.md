# Carrom Karrom Research

[![Reproducibility](https://github.com/Suj8kafka/carrom-karrom-research/actions/workflows/reproducibility.yml/badge.svg)](https://github.com/Suj8kafka/carrom-karrom-research/actions/workflows/reproducibility.yml)

Reproducibility artifact for *Designing Lightweight Mobile Games for Legacy Android Devices: A First Look at Package Footprint, Runtime Overhead, Audience Demographics, and Monetisation in Carrom Karrom*. The linked manuscript is version 2.2, a preprint that has yet to undergo peer review. The repository artifact version is 1.0.0. [Zenodo DOI 10.5281/zenodo.24742185](https://doi.org/10.5281/zenodo.24742185)

The designer-led case study documents the redesign of an Android carrom game for resource-constrained devices. It examines split-APK footprint, Android activity launch time, and paired menu and gameplay memory on two devices. Historical Google Analytics aggregates and a Google Play listing snapshot give context on device reach and competing apps. [Research design](methodology/research-design.md) · [Design rationale](design/design-rationale.md)

## Selected findings

- The tested split APK sets were **37.428 MB** and **37.420 MB**. The corresponding mean AI gameplay PSS values were **275.51 MiB** and **375.05 MiB**, from five paired trials on each device.
- Median Android activity launch `TotalTime` was **694 ms** on the Galaxy S20 FE and **582 ms** on the Vivo Y03, from ten launches each. The longer mean and wider range on the Vivo complicate a general ranking of launch performance.
- The physical benchmarks used Android **13** and **16**. The Android **4.4** minimum is declared by the APK. Historical audience counts are limited to the seven rows displayed in each dashboard breakdown. [Findings and figure index](results/findings.md) · [Limitations](documentation/limitations.md)

![Distribution of the 20 Android-reported cold launch timings, grouped by device](results/charts/cold-start.png)

## Repository guide

| Location | Contents |
| --- | --- |
| [`paper/`](paper/) | Preprint citation and supplements |
| [`methodology/`](methodology/) | Study design, published device protocol, and ADB commands |
| [`data/`](data/) | Public table transcriptions, dataset inventory, and numerical claim register |
| [`design/`](design/) | Design rationale and evidence for the redesign history |
| [`analysis/`](analysis/) and [`tests/`](tests/) | Validation, statistics, figure generation, and automated checks |
| [`results/`](results/) | Findings, figures, and generated numerical reports |
| [`documentation/`](documentation/) | Provenance, contributions, limitations, timeline, and release notes |

## Run the analysis

Use **Python 3.13.5**, the version used for local verification and configured in the workflow. In a terminal at the repository root, create a virtual environment and install the pinned Matplotlib dependency.

Windows PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r analysis/requirements.txt
.\.venv\Scripts\python.exe analysis/analysis.py
```

macOS or Linux

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r analysis/requirements.txt
.venv/bin/python analysis/analysis.py
```

The analysis entry point validates the supplied CSVs, checks published statistics, and writes a [human-readable summary](results/charts/summary.md), [JSON results](results/charts/summary.json), a [claim comparison](results/charts/claim-checks.csv), and PNG and SVG figures. Run `python -m unittest discover -s tests -v` from an activated environment for the standalone checks. Use `--output-dir reproduction-output` to compare a fresh export with the repository copies. Rendering uses fixed point offsets and stable SVG IDs. Font rendering and floating-point precision can vary across platforms. [Data dictionary](data/README.md) · [Audit](REPOSITORY_AUDIT.md)

The supplied data supports statistical reproduction without the game or a physical phone. Independent replication requires access to the relevant app build and devices, following the [experimental protocol](methodology/experimental-protocol.md).

## Cite this repository

Cite the [Zenodo preprint](https://doi.org/10.5281/zenodo.24742185) for the study. Use [`CITATION.cff`](CITATION.cff) and record the commit for any repository procedures or code you used.

Sujeet Khadka reports leading the interface and visual redesign, contributing ideas for game modes, and conducting the study. The preprint credits Blogger Nepal as the game publisher and describes contributions from the collaborating developer. [Author contributions](documentation/author-contributions.md)

## License

The Python analysis code is available under the [MIT License](analysis/LICENSE). The Zenodo preprint, supplements, and transcribed CSV data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [repository license notice](LICENSE) for the terms that apply to other materials.

The public repository provides CSVs transcribed from the Zenodo PDFs. Original device logs, private dashboard screenshots, APK binaries, game source, and Figma files require separate access and publication permission. [Evidence register](documentation/evidence-provenance.md)
