# Data dictionary

## `data/extraction_models.csv`

One row per model-level estimate (222 rows from 122 articles).

| Column | Definition |
|---|---|
| `study_id` | Sequential study number (1-122, by extraction order). |
| `article_id` | Record identifier of the article in the screening log (R#####). |
| `dataset_id` | Study area or data set. |
| `model_label` | Model name as given in the article. |
| `oa` | Overall accuracy, % (held-out or independent validation). |
| `n_val` | Number of validation samples. |
| `n_correct` | Correctly classified validation samples (reported, or round(OA x n_val)). |
| `family` | Traditional ML, Deep learning or Hybrid/ensemble. |
| `is_primary` | 1 if the authors designated the model as their main or proposed model. |
| `stream` | Evidence stream (all rows: A, overall accuracy). |
| `validation` | `random_split`, `random_kfold`, `design_based`, `independent_site` or `spatial_block`. |
| `quality` | Ten-item reporting-quality total (0-10). |
| `n_classes` | Number of classes at the level used. |
| `area_km2`, `horizon_years`, `transfer_learning`, `domain_adaptation`, `ml_ca_coupling` | Not extracted (empty; amendment A5, item 19). |
| `fusion` | 1 if two or more data-source types were combined. |
| `resolution` | `low` (> 30 m), `medium` (10-30 m) or `high` (< 10 m). |
| `architecture`, `n_sources` | `single` or `ensemble_hybrid`; number of data sources. |
| `region`, `year` | World region of the study area; publication year. |
| `source_note` | Route of the full text and notes on the source of the values. |
| `selected_primary` | 1 if the row is the primary estimate of its article. |
| `selection_rule` | `designated` (authors' main model) or `seeded_draw`. |
| `n_val_basis` | `stated`, `derived`, `approx` or `mixed`, with a short explanation. |
| `data_conflict` | 1 if text and table disagreed. |
| `paired_only` | 1 if the row serves only within-study comparisons (amendment A4, item 14). |
| `stage1b_rank` | Rank in the seeded random order at stage 1b. |

## Other files

* `data/screening_log.csv`: `record_id`, `database`, `title`, `year`, `doi`, `stage`, `reviewer1`, `reviewer2`,
  `final_decision`, `exclusion_reason`, `notes` (all 4,225 unique records).
* `data/primary_estimates.csv`: the 122 primary estimates with derived logit variables.
* `data/paired_comparisons.csv`: within-study family contrasts (`study_id`, `article_id`, `dataset_id`,
  `contrast`, `oa1`, `oa2`, `n_val`, `k1`, `k2`).
* `data/quality_scores.csv`: `study_id`, `article_id`, `total`.
* `data/precision_check_v2.csv`: hand check of 100 records excluded by the stage-1a rules (rule set v2).
* `data/papers.jsonl`: one extraction record per study, with short verbatim excerpts for OA and n_val.
* `data/results.json`, `data/extra_desc.json`, `data/prisma_counts.json`: every number used in the manuscript.

The full definitions, including coding rules, are in the manuscript's Supplementary Material (S2 and S5).
