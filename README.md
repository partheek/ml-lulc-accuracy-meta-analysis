# Data and code: reliability of machine-learning land use and land cover maps

Data, code and review protocol for the manuscript

> **How reliable are machine-learning land use and land cover maps? A meta-analysis of reported accuracy, model family and validation design**
> Kulasegaram Partheepan, Priyatharsan Hemija Sarawana, Beniamino Murgante

The study is a PRISMA 2020 random-effects meta-analysis of the overall accuracy (OA) reported by
122 open-access studies of machine-learning and deep-learning land use / land cover (LULC) mapping
(2010-2025; sources: DOAJ and Europe PMC, searched on 29 October 2026). It asks how accurate such maps are
as reported, and whether reported accuracy depends more on the model family or on the validation design.

## What is in this repository

| Folder | Contents |
|---|---|
| `data/` | Screening decisions for all 4,225 unique records, the 222 model-level estimates from 122 studies, the 122 primary estimates, paired within-study contrasts, quality scores, the hand check of 100 excluded records, extraction records with verbatim source quotes (`papers.jsonl`), and `results.json` / `extra_desc.json` / `prisma_counts.json` (every number used in the manuscript). Column definitions are in [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md). |
| `code/` | Python code: `metalib.py` (estimators), `analysis_main.py`, `extra_desc.py`, `make_figs.py` (analysis and figures); `build_data.py`, `screen_rules.py`, `screen_rules_v1.py`, `fetch_ft.py` (data construction and screening rules; kept for transparency, see below). |
| `protocol_and_logs/` | Time-stamped protocol with amendments A1-A5, search logs, stage-1a and stage-1b screening logs, re-screen and re-extraction files, and the random-sample identifiers of the two precision checks. |
| `figures/` | Manuscript Figures 1-6 (vector PDF and 600 dpi PNG) and supplementary Figures S1-S2. |
| `reproduce.py` | Re-runs the analysis from `data/` in a scratch folder and checks the results against `data/results.json`. |

## Reproduce the analysis

Requires Python 3.13 (3.10 or later should work) with NumPy, SciPy, pandas and Matplotlib.

```bash
pip install -r requirements.txt
python reproduce.py
```

`reproduce.py` copies the files into a scratch folder (`reproduced/`, ignored by git), runs
`analysis_main.py`, `extra_desc.py` and `make_figs.py` there, and compares the regenerated `results.json`
with `data/results.json`. Differences are at the level of optimiser tolerance (about 1e-8). Random seeds:
20261029 (screening order and model draws) and 20261030 (second precision sample).

`build_data.py` and `fetch_ft.py` document how the data files were built from the raw retrievals and
full-text routes. They need intermediate files that are not part of this repository (the merged search
records and the stage-1b order file), so they are provided for transparency and are not needed to reproduce
the results.

## Notes and limits

* Full-text copies of the included articles are **not** redistributed (publisher copyright). Each study is
  identified by its DOI in `data/screening_log.csv`; `data/papers.jsonl` holds only short verbatim excerpts
  (the OA and validation-sample-size statements) that document each extracted value.
* Screening and data extraction were done by one AI-assisted reviewer (Claude, Anthropic); the manuscript
  reports the checks (blind 10% re-screen, blind 10% re-extraction, hand check of excluded records) and the
  limitations of the evidence base.
* Only open-access articles from two databases were searched; the pooled values apply to that frame.

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). Data, protocol and figures: CC BY 4.0
(see [`LICENSE-DATA.md`](LICENSE-DATA.md)).

## How to cite

Please cite this repository (see [`CITATION.cff`](CITATION.cff)) and the associated article once it is
published.
