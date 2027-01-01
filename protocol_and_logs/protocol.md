# Protocol for the rebuilt evidence base (frozen 2026-10-29, before any record was retrieved)

Question. How accurate are machine-learning (ML) and deep-learning (DL) land use / land cover (LULC) classification and prediction studies, how does reported overall accuracy (OA) differ by model family and methodological factors, and how is the evidence distributed geographically?

Why a new protocol. The earlier draft's list of included studies could not be verified (95 of 124 entries matched no published record) and its counts could not be reproduced from the list. Nothing from the earlier draft's numbers is reused.

## 1. Eligibility
Include a record if ALL hold:
1. Peer-reviewed journal article, English, published 2000-2025, with open full text.
2. An ML or DL model is central to producing LULC maps (classification, mapping, change detection) or forecasts (prediction, simulation) for a named real-world study area.
3. It reports overall accuracy (OA, %) for at least one model on held-out or validation samples AND the validation sample size (n_val), or counts from which both follow (confusion matrix, correct/total).
Exclude (coded reason): review or meta-analysis; benchmark scene datasets only (e.g. UC Merced, EuroSAT) with no study area; ML used only for pre-processing; no accuracy metric; accuracy reported but not OA (stream B/C: FoM, R2, RMSE; counted and described, not pooled); OA reported without validation sample size (cannot be pooled; counted); conference paper; non-English; duplicate or update of an included study; full text not obtainable.

## 2. Sources and search (run 2026-10-29)
Directory of Open Access Journals (DOAJ) article API and Europe PMC (open access). Web of Science, Scopus and IEEE Xplore are NOT searched (no access from this workspace); the evidence base is therefore open-access literature only, stated as a limitation. Records exported from those databases by the authors can be merged later.
String, identical to the earlier draft, applied to title, abstract and keywords, 2000-2025:
("machine learning" OR "deep learning" OR "random forest" OR "support vector machine" OR "convolutional neural network" OR "CNN" OR "LSTM" OR "ensemble" OR "transfer learning") AND ("land use" OR "land cover" OR "LULC" OR "urban growth" OR "land use change" OR "LUCC") AND ("prediction" OR "forecasting" OR "classification" OR "mapping" OR "simulation").
De-duplicate by DOI, then by normalised title + year.

## 3. Screening
One screener (an AI assistant, Claude), logged decision and coded reason per record (screening_log.csv). Stage 1 title/abstract; stage 2 full text. A random 10% of stage-1 decisions is re-screened blind in a later pass and the agreement reported as intra-rater agreement (not inter-rater).

## 4. Sampling and stopping rule
If more eligible records exist than can be extracted, full texts are processed in a seeded random order (seed 20261029), stratified proportionally by period (2000-2009, 2010-2015, 2016-2019, 2020-2025), and processing stops when 120 studies with poolable data are reached (target fixed now, before extraction). Records are never skipped because of their result.

## 5. Extraction
Fields as in data_dictionary.csv. Every OA and n_val value is stored with a verbatim source quote and URL. One estimate per article enters the primary analysis: the model the authors present as their main or proposed model; if none is designated, a seeded random draw among the reported models. Alternative rules (highest, median, lowest OA) are sensitivity analyses. All other reported models and within-study family comparisons are also recorded.

## 6. Analysis (pre-specified)
Primary: random-effects meta-analysis of OA on the logit scale (REML, Knapp-Hartung intervals), back-transformed; prediction interval. Sensitivity: Freeman-Tukey double-arcsine, binomial-normal GLMM, raw proportion; leave-one-out; three-level model (estimates nested in article and dataset) with cluster-robust errors; alternative model-selection rules.
Subgroups: model family. Paired within-study differences (percentage points) pooled by random effects; Hedges g secondary.
Meta-regression (exploratory, k-limited): family, data fusion, spatial resolution class, validation design, publication year; other moderators one at a time.
Publication bias: funnel plot, Egger and Peters tests, trim-and-fill (sensitivity only).
Quality: ten-item score as in the earlier draft; used only as a stratification variable.

## Amendment A1 (2026-10-29, written after identification and before any record was screened)
Reason: the open-access search returns several thousand records; reading every abstract is not needed to reach the fixed target of 120 poolable studies, and the stopping rule in section 4 already allows partial processing in a seeded random order.
1. Stage 1a (all records, automatic, rule-based, logged with a coded reason): exclude (a) reviews/meta-analyses/bibliometric studies (title or abstract pattern), (b) records whose abstract does not describe LULC mapping/classification/change/prediction as the modelling target (scope rule), (c) records with no abstract. Rules are fixed in screen_rules.py before it is run, and their precision is checked on a random sample of 100 excluded records read by hand (reported).
2. Stage 1b (records passing 1a): abstracts are read in seeded random order (seed 20261029), stratified by period as in section 4, and each record is coded include-for-full-text or excluded with a reason. Reading stops when 120 poolable studies have been extracted; records not reached are logged as "not reached (stopping rule)". Abstracts that do not mention any accuracy metric are NOT excluded at this stage (full text may report OA).
3. Stage 2 (full text): as in section 3; full texts from Europe PMC (PMC XML) are read by script; other open full texts are read with the web-fetch tool. A paper whose full text cannot be obtained is logged "full text not obtainable" and is not replaced selectively.
4. The reporting-based exclusions (no OA, no n_val) are decided only at full text.

## Amendment A2 (2026-10-29, after the precision check of rule set S1a-v1; no study-level data had been seen)
The hand check of 100 randomly drawn records excluded by S1a-v1 (seed 20261029; ids in precision_sample_ids_v1.json) showed two rule defects and one scope ambiguity: (i) "PRISMA" (the satellite) triggered the review rule; (ii) the scope rule ignored keywords although the search also matched keywords; (iii) crop-type, vegetation, plantation and urban-function maps whose abstract did not use the words land use/cover were excluded. About 10 of the 100 were judged possibly eligible. Rule set S1a-v2 therefore: removes bare "prisma"; scores title + abstract + keywords; widens the surface-class vocabulary (crop, vegetation, forest, wetland, impervious, built-up, plantation, irrigated, paddy, settlement, thematic) while a negative title filter removes obvious non-LULC targets (landslide, flood, groundwater, soil property, biomass, yield, evapotranspiration, wildfire, etc.) unless the title itself names land use/cover. Scope definition used at stage 1b: the model's output is a map or forecast of land-cover or land-use classes (including crop-type, vegetation-type and urban/built-up class maps with two or more classes); single-property estimation (biomass, soil pH, yield) and hazard susceptibility are out. A fresh sample of 100 records excluded by v2 (seed 20261030) is read by hand and reported. The conference-paper rule keeps "Proceedings on Engineering Sciences" (a journal).

## Amendment A3 (2026-10-29, before any extraction)
1. Full-text routes: Europe PMC XML (script); publisher HTML via DOI for publishers reachable from the workspace (script); all other publishers (MDPI, Elsevier, IEEE, Taylor & Francis, others) through the web-fetch tool, whose converter drops image-rendered tables and limits quotes to about 125 characters. Consequence: for those papers a value that appears only inside a table is "not obtainable" and the paper is logged as "OA/n_val not obtainable in text"; this is a limitation (it favours papers that state sample sizes in the text) and is reported. Quotes obtained through the web-fetch tool are recorded as excerpts.
2. Several maps by the same model in one article (several dates or sites): counts are pooled (n_val = sum, n_correct = sum of OA x n per map); the primary-model rule of section 5 still applies across models. If only an average OA is reported, it is used with the total n_val.
3. If OA is given as a fraction (0.87) it is converted to %. Where n_val is stated as a split of a total (for example 70/30 of 1,242 points), n_val = round(share x total), documented in source_note. Out-of-bag or training accuracy is never used as OA; only held-out or independent validation.
4. Resource cap: at most 400 full-text attempts. If 120 poolable studies are not reached by then, analysis proceeds with the studies obtained and the shortfall is reported.
5. Quality items (ten, as in the data dictionary) are scored from what the full text states; items that cannot be verified from the retrieved text score 0 (conservative), and this is reported.

## Amendment A3b (2026-10-29, during extraction; applies to all studies, set before the analysis)
6. Several thematic levels in one study: the finest level (most classes) with its own validation count is used. 7. Model families: Traditional ML = RF, SVM, DT/CART, kNN, boosting, shallow (<3 hidden layers) MLP/ANN, maximum-likelihood-type ML; Deep learning = CNN, RNN/LSTM, Transformer, U-Net-type segmentation nets, deep (>=3 hidden layers) networks; Hybrid/ensemble = stacking/voting/bagging of different learners, DL feature extractor + classical classifier, DL+CA coupling. 8. When a paper reports conflicting values for the same quantity (text vs table), the table value is used and the row is flagged data_conflict for sensitivity analysis. 9. Rows whose n_val is approximate or derived from a split of an approximate total are flagged n_val_basis = approx/derived and are dropped in a sensitivity analysis. 10. If the unit of n_val is unclear (patches vs pixels) the study is excluded as ambiguous. 11. Publisher hosts that failed in test fetches (ScienceDirect, Taylor & Francis, IEEE Xplore, Hindawi) are logged "full text not obtainable" without further attempts (after 11 failed attempts on 4 hosts), which makes the sampling frame "open-access articles whose full text this workspace could read".
11b. (log) Wiley Online Library (agupubs, zslpublications) also failed on test fetch (client_error); logged FT_NA_HOST.

## Amendment A3c (2026-10-29, during extraction; applies to the whole sample, set before the analysis)
12. The 400 cap in A3 item 4 counts full-text retrievals that were actually attempted. Records logged EX_FT_NA by the host rule of A3b item 11 (ScienceDirect, Taylor & Francis, IEEE Xplore, Hindawi, Wiley), for which no retrieval is possible and no effort is spent, are logged at stage 2 but are not counted against the cap. They remain in the PRISMA flow as "full text not obtainable". At the time of writing: 317 records had reached stage 2, of which 102 were FT_NA (99 by host rule or failed fetch).

## Amendment A4 (2026-10-29, at the end of extraction; before any analysis was run)
13. Stage 1b and stage 2 were run in batches of 25 ranks. The count of poolable studies crossed the target of 120 inside the batch of ranks 651-675 (the 120th poolable study, R02445, is at rank 668). The batch was completed rather than abandoned half-read, so the primary analysis set contains every poolable study from ranks 1-675 (k = 122). The strict stopping-rule set (ranks 1-668, k = 120) is analysed as a sensitivity analysis. The two studies beyond rank 668 are R00776 and R03402.
14. Convention for duplicated models: where a study reports the same model on a single site and pooled over several sites, the pooled row carries is_primary and the single-site row carries paired_only = true; paired_only rows serve only the within-study family contrast and are excluded from the alternative model-selection rules.
15. Rows with n_val_basis beginning "approx" or "derived", or flagged data_conflict, are dropped in a pre-specified sensitivity analysis (A3b item 9).

## Amendment A5 (2026-10-29, before the analysis; analysis rules only)
16. Paired within-study contrasts: within one study, models are paired when they share the same n_val (same test data) and belong to different families. When a family has several such models in the study, its representative value is the mean OA of its models (one pair per study and contrast: DL_vs_ML, Hyb_vs_ML, Hyb_vs_DL). The contrast is oa1 - oa2 in percentage points on the raw scale, pooled by random effects (REML, Knapp-Hartung) with the sampling variance of a difference between two proportions measured on the same n (conservative: p1(1-p1)/n + p2(1-p2)/n, i.e. a correlation of zero between the two accuracies; sensitivity analysis with correlation 0.5).
17. When no model is designated primary, one model is drawn at random (seed 20261029, numpy default_rng, records in rank order) from the study's non-paired_only models.
18. Item-level quality scores were not retained during extraction; only the 0-10 total was recorded. Quality is therefore reported as a total and used only as a stratification variable, as in section 6.
19. Fields not extracted (area_km2, horizon_years, transfer_learning, domain_adaptation, ml_ca_coupling) are left empty and are not analysed.
