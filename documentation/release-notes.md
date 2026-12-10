# Carrom Karrom Research — Reproducibility Artifact

Prepared for repository version `1.0.0` and proposed tag `v1.0.0`. Cite Sujeet Khadka's preprint as manuscript v2.2, deposited on 2 December 2026. [Preprint and supplements](https://doi.org/10.5281/zenodo.24742185)

## Contents

- [Dataset inventory and schemas](../data/README.md) for 20 cold launches, 20 memory observations in 10 pairs, two build configurations and 10 component APKs, two installed-storage observations, two device configurations, 35 storefront metrics, and 14 audience categories.
- [Analysis and outputs](../results/findings.md) with descriptive and paired statistics, 89 published-claim comparisons, and eight figures in 300 DPI PNG and SVG.
- [Reproduction instructions](../README.md#run-the-analysis), local tests, and a workflow that validates the input and uploads generated results.
- [Evidence provenance](evidence-provenance.md), [limitations](limitations.md), [author contributions](author-contributions.md), [citation metadata](../CITATION.cff), and [license](../LICENSE).

## Reproduction

From the repository root with Python 3.13.5, run the following commands in an activated virtual environment.

```shell
python -m pip install -r analysis/requirements.txt
python analysis/validate_data.py
python -m unittest discover -s tests -v
python analysis/analysis.py --output-dir reproduction-output
```

The commands reproduce results from the publicly transcribed evidence. Independent replication would require original or equivalent builds, comparable device conditions, and a new measurement session. Benchmarks cover Android 13 and 16. Historical audience metrics cover only the rows displayed, and the installed-storage device labels remain inferred.
