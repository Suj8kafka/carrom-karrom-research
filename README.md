# Carrom Karrom Research

A designer-led HCI case study investigating lightweight mobile game design, Android compatibility, runtime resource consumption and audience demographics.

The study examines how design decisions influence the experience of a mobile carrom game on Android and what device measurements and audience aggregates can tell us about its reach. The CSVs reproduce public tables from the preprint and its supplements. Start with the [findings](results/findings.md) for the measured launch, memory, and package results. [Preprint and supplements](https://doi.org/10.5281/zenodo.24742185)

## Repository guide

| Location | Contents |
| --- | --- |
| [`paper/`](paper/) | Manuscript plan and evidence needed for each section |
| [`methodology/`](methodology/) | Research questions, benchmark protocol, and Android measurement commands |
| [`data/`](data/) | Transcribed public observations and a data dictionary |
| [`design/`](design/) | Design rationale, iteration log, and figures |
| [`analysis/`](analysis/) | Script for checking inputs and summarizing measurements |
| [`results/`](results/) | Findings and generated charts |
| [`documentation/`](documentation/) | Timeline, limitations, contributions, evidence provenance, and future work |

## Run the analysis

From the repository root, use Python 3.11 or later.

```sh
python -m pip install -r analysis/requirements.txt
python analysis/analysis.py
```

The script writes a summary to `results/charts/summary.json` and generates charts when successful benchmark trials are available. Use `--no-charts` to write the summary without Matplotlib. See the [data dictionary](data/README.md) for units and status values.

## Cite this repository

Cite the [Zenodo preprint](https://doi.org/10.5281/zenodo.24742185) for the study. Use [`CITATION.cff`](CITATION.cff) and record the commit for any repository procedures or code you used.

## License

The Python analysis code is available under the [MIT License](analysis/LICENSE). The Zenodo preprint, supplements, and transcribed CSV data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [repository license notice](LICENSE) for the terms that apply to other materials.
