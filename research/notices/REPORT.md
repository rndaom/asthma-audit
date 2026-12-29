# Asthma Literature Notices, Retractions, Expressions of Concern, and Errata Audit

**Update, 29 December 2026.** For what changed in the 440 baseline errata, use the [notice-by-notice recheck](errata-recheck/README.md). It identifies 41 changes to reported results or counts, including 18 outside the original data and statistics tier. The available evidence leaves 204 notices unresolved. The original matching and classification counts below are preserved.

Check date: `2026-12-28`<br>
Baseline source: `data/asthma-index.csv` (645 rows; 632 unique normalized DOIs; 644 `MED:` records and 1 `PMC:` record; 0 duplicate DOIs or Record IDs)<br>
Master merged table: [`master_notices_audit.csv`](master_notices_audit.csv) (747 rows = 645 baseline index rows + 102 deduplicated external candidate rows; 28 columns = 26 standard columns + `record_origin`, `index_pair_flag`)<br>
Validation & merge script: [`scripts/merge_and_verify.py`](scripts/merge_and_verify.py)<br>

---

## 1. Executive Summary & Exact Audit Counts

Every row in `data/asthma-index.csv` (`IDX-001` through `IDX-645`) was independently inspected, linked to its retraction notice, expression of concern (EoC), target publication, or Federal Register regulatory record where publicly available, and validated for schema completeness, identifiers, URLs, and cross-table consistency (`0` skipped rows, `0` schema errors). External searches across PubMed E-utilities, OpenAlex, Crossref, and U.S. Federal Register / HHS ORI added **102 deduplicated non-index candidate rows** (**70 genuine external additions/notices**, **1 routine cross-journal republication**, and **31 documented false positives**).

| Cohort | Origin | Screened | Checked | Full-Text Verified | Metadata Verified | Paywalled / Stub Only | Unlinked / Other |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Retracted publications (`IDX-001`–`IDX-154`) | Index | 154 | 154 | 86 (55.8%) | 51 (33.1%) | 17 (11.0%) | 0 |
| Expressions of concern (`IDX-155`–`IDX-160`) | Index | 6 | 6 | 4 (66.7%) | 0 (0.0%) | 2 (33.3%) | 0 |
| Retraction notices (`IDX-161`–`IDX-205`) | Index | 45 | 45 | 43 (95.6%) | 2 (4.4%) | 0 (0.0%) | 0 |
| Published errata (`IDX-206`–`IDX-645`) | Index | 440 | 440 | 284 (64.5%) | 23 (5.2%) | 131 (29.8%) | 2 unlinked (0.5%) |
| **Baseline Index Subtotal** | **Index** | **645** | **645** | **417 (64.7%)** | **76 (11.8%)** | **150 (23.3%)** | **2 (0.3%)** |
| External non-index candidates (`EXT-001`–`EXT-102`) | External | 499+ raw hits* | 102 unique | — | 70 genuine + 1 routine | — | 31 false positives |
| **Master Total** | **All** | — | **747** | — | — | — | — |

\*Raw external hits before deduplication against `data/asthma-index.csv`: PubMed 4-query union (218; 202 in-index, 16 non-index), OpenAlex (200; 144 in-index, 56 non-index), Crossref `update-type:retraction` (81; 55 in-index, 26 non-index), Crossref `update-type:expression_of_concern` (4; 4 in-index, 0 non-index), U.S. ORI Federal Register notices (2), plus PubMed author-linked queries for Erin N. Potts Kant (52 total hits) and Sherman Smith (16 total hits).

### Independent Verification Findings Caught & Corrected Before Merge
1. **Wrong Federal Register document ID corrected (`EXT-013` / `66 FR 54999`, Sherman Smith):** Initial draft cited `01-27359.htm`, which is a Department of Labor ERISA Advisory Council meeting notice (`66 FR 55006-55007`). Corrected to FR Doc **`01-27365`** (`https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm`).
2. **Missed U.S. ORI links recovered across baseline index rows:**
   - `IDX-146` (`PMID:9655725`, *AJRCCM* 1998;158(1):170-5) and `IDX-147` (`PMID:9032197`, *AJRCCM* 1997;155(2):577-82) carry PHS grants `KO4 HL03225`, `R01 HL56438`, and `R29 HL48959` matching Sherman Smith / UCSF Asthma Disability Study (`66 FR 54999`); upgraded from `unspecified_or_paywalled` to `proven_misconduct_or_fraud`.
   - `IDX-643` (`PMID:11246517`, *J Clin Epidemiol* 2001;54(1):106-107, target `PMID:10391660`, grants `K04 HL03225`, `R01 HL56438`, `R01 OH03480`) is likewise a `66 FR 54999` Sherman Smith correction — NOT an honest error; upgraded to `proven_misconduct_or_fraud`.
   - `IDX-605` (`PMID:26174861`, *NMR Biomed* 2015;28(9):1185, target `PMID:19204996`) is explicitly enumerated in `84 FR 60097` (Erin N. Potts Kant, Figures 3B and 3C); upgraded from `text_unavailable_unresolved` to `substantive_figure_or_image` / `proven_misconduct_or_fraud`.
3. **Orphan-to-external cross-link discovered:** External addition `EXT-032` (`10.1155/2022/5800155`, *Comput Math Methods Med* 2022) is the exact retracted target paper missing from the 154 baseline rows for orphan notice `IDX-172` (`PMID:37946964`, `PMC10631906`, `10.1155/2023/9806582`).
4. **Six notice-to-target classification mismatches reconciled:** Notices `IDX-173`, `IDX-179`, `IDX-180`, `IDX-181`, and `IDX-185` (Hindawi systematic-manipulation notices) and `IDX-171` (*Bioengineered* data-integrity retraction) were reclassified to match primary PMC XML body text and their paired targets (`IDX-037`, `021`, `034`, `057`, `019`, `053`). After reconciliation, **42 of 43** bidirectional notice–target pairs agree identically across `reason_category`, `severity_tier`, and `anomaly_vs_misconduct` (the sole difference is `IDX-193` vs `IDX-023`, `PMC9704403`, whose PMC XML is publisher-restricted).
5. **External false-positive & provenance cleanup:** `EXT-049`/`EXT-053` (`PLoS One 2012;7(7):e40789`, pulmonary fibrosis) were separated from the `84 FR 60097` list (which cites `e27137` and `e45667`, not `e40789`); `EXT-073` (`10.1007/978-3-031-28780-0_28`, 0 abstract) was reclassified to `false_positive_non_asthma_or_incidental`; `EXT-039` (`10.1111/ijcp.14077`, `PMID:33550651`) was confirmed retracted via Crossref publisher `updated-by` (`10.1155/ijcp/9893825`, updated `2026-12-15`) despite PubMed indexing lag; and `EXT-009` (`PMID:20543006`) was confirmed to have a formal `Retraction Notice` (`PMID:26429905`, `10.1152/ajplung.zh5-6863-retr.2015`) despite `84 FR 60097` calling it a "Correction".
6. **Historical errata misclassifications fixed:** `IDX-644` (1935, `PMC5169755`, `'status lymphaticus'` → `'status asthmaticus'`) moved from `minor_authorship_or_affiliation` to `minor_typo_or_formatting`; `IDX-645` (1926, `PMC5232010`, `"sympathetico-tonic"` → `"not sympathetico-tonic, but was vago-tonic"`) moved from `substantive_figure_or_image` to `substantive_methods_or_drug_or_coi`; `IDX-642` summary typo `12204885` → `12204882` fixed.

---

## 2. Internal Link Graph & Orphan Notices (`data/asthma-index.csv`)

- **Contiguous index blocks:** Retracted publication (`IDX-001`–`154`, 154), Expression of concern (`IDX-155`–`160`, 6), Retraction notice (`IDX-161`–`205`, 45), Published erratum (`IDX-206`–`645`, 440).
- **Retraction notice pairing (45 notices):** **43 / 45** pair 1:1 and bidirectionally with 43 of the 154 retracted publications (31 paired with `IDX-001`–`077`, 12 with `IDX-078`–`154`). **2 / 45** have no indexed relation (`target_not_in_154` orphans):
  - `IDX-172` (`PMID:37946964`, `PMC10631906`, `10.1155/2023/9806582`): Hindawi systematic-manipulation retraction of `10.1155/2022/5800155` (published `2022-02-17`, not indexed in PubMed; recovered externally as `EXT-032`).
  - `IDX-196` (`PMC8129627`, no DOI/PMID in baseline index — the only `PMC:` record; resolved DOI `10.1002/14651858.CD009479.pub2`): routine Cochrane protocol withdrawal of `PMC8080956` (`10.1002/14651858.CD009479`, 2011). Verbatim reason: *"The protocol was withdrawn because the review was not completed and the methods are now out of date."* Not misconduct.
- **Unpaired retracted rows (111 of 154):** 105 link to retraction notices outside the 45 index notices (typically indexed without matching title/abstract `asthma` terms or outside Europe PMC's notice filter); 6 Elsevier `WITHDRAWN:` articles-in-press (`IDX-010`, `017`, `043`, `069`, `070`, `077`) have no `Related records as indexed` entry.
- **Expressions of concern (6):** 2 pair with retracted rows in the baseline index (`IDX-158` → `IDX-092`, `IDX-160` → `IDX-118`, both resolved to retraction); 4 target papers outside the 154 (`IDX-155` → `MED:23251336`, `IDX-156` → `MED:32065213`, `IDX-157` → `MED:24988374`, `IDX-159` → `MED:21285515`, all active EoCs).
- **Published errata (440):** 438 link to target papers (431 unique target PMIDs; 7 targets have 2 errata each; 0 link to any retracted/EoC/notice row in the baseline index). 2 errata have no indexed relation (`IDX-258` `MED:40602992`, `IDX-535` `MED:28756032`).
- **Supplement-level indexing caveat (`IDX-134`, `PMID:24674104`):** The entire 2014 AAAAI Annual Meeting abstracts supplement is flagged `Retracted publication` in PubMed/Europe PMC, but `CommentsCorrectionsList` specifies *"Abstract no. AB67 only"* (`PMID:24892183`, PPARGC1B SNP).

---

## 3. Retraction & Expression of Concern Analysis (154 Retracted, 6 EoC, 45 Notices)

### 3.1 Breakdown by Reason Category, Severity, Asthma Relevance, and Misconduct Classification

| Reason Category | Retracted (`n=154`) | EoC (`n=6`) | Notices (`n=45`) |
| --- | ---: | ---: | ---: |
| `compromised_peer_review_or_papermill` | 44 (28.6%) | 0 | 23 (51.1%) |
| `image_or_figure_manipulation` | 22 (14.3%) | 3 | 7 (15.6%) |
| `data_fabrication_or_falsification` | 20 (13.0%) | 2 | 4 (8.9%) |
| `unspecified_or_paywalled` | 19 (12.3%) | 0 | 1 (2.2%) |
| `data_or_statistical_error` | 16 (10.4%) | 1 | 3 (6.7%) |
| `duplicate_or_plagiarism` | 16 (10.4%) | 0 | 4 (8.9%) |
| `ethics_irb_or_authorship` | 9 (5.8%) | 0 | 2 (4.4%) |
| `publisher_or_admin_withdrawal` | 8 (5.2%) | 0 | 1 (2.2%) |

| Dimension | Retracted (`n=154`) | EoC (`n=6`) | Notices (`n=45`) |
| --- | --- | --- | --- |
| **Severity tier** | `retraction_misconduct_or_papermill`: 110; `retraction_unspecified`: 27; `retraction_honest_or_method_error`: 17 | `eoc_active`: 4; `eoc_resolved_to_retraction`: 2 | `retraction_misconduct_or_papermill`: 40; `retraction_unspecified`: 3; `retraction_honest_or_method_error`: 2 |
| **Asthma relevance** | `primary_asthma_preclinical`: 50; `primary_asthma_clinical`: 40; `incidental_mention`: 23; `primary_asthma_epi_or_review`: 21; `non_asthma_false_positive`: 20 | `primary_asthma_preclinical`: 3; `primary_asthma_clinical`: 2; `primary_asthma_epi_or_review`: 1 | `primary_asthma_preclinical`: 18; `primary_asthma_clinical`: 14; `primary_asthma_epi_or_review`: 13 |
| **Anomaly vs misconduct** | `editorial_integrity_retraction`: 95; `administrative_or_unclear`: 29; `proven_misconduct_or_fraud`: 17; `honest_error_or_reanalysis`: 13 | `unverified_concern`: 3; `proven_misconduct_or_fraud`: 2; `editorial_integrity_retraction`: 1 | `editorial_integrity_retraction`: 37; `proven_misconduct_or_fraud`: 3; `administrative_or_unclear`: 3; `honest_error_or_reanalysis`: 2 |

### 3.2 Paper-Mill & Publisher Bulk Clusters vs. High-Impact Clinical/Institutional Cases

- **Hindawi / Wiley mass-retraction cluster (40 / 154 = 26.0% of baseline retracted rows):** Journals bearing `10.1155/*` DOIs dominate the post-2020 spike (2022 peak = 37 retractions): *Computational and Mathematical Methods in Medicine* (9), *BioMed Research International* (7), *Journal of Healthcare Engineering* (7), *eCAM* (5), *Disease Markers* (3), *Computational Intelligence and Neuroscience* (3), *Contrast Media & Molecular Imaging* (2), *Journal of Tropical Medicine* (1), *Emergency Medicine International* (1), *Journal of Allergy* (1), *Journal of Pregnancy* (1). Notices cite Hindawi's standard systematic-manipulation indicators (scope/description/data discrepancies, inappropriate citations, compromised peer review).
- **Duke University / Erin N. Potts Kant ORI series (`84 FR 60097`, Nov 7, 2019, FR Doc `2019-24291`):** Formal federal finding of intentional fabrication/falsification of mouse *flexiVent* lung-function and BAL multiplex cytokine data across 39 published papers (117 figures, 2 tables). Baseline index coverage includes retracted rows `IDX-111` (`AJP-Lung` 2011), `IDX-118` (`AJRCCM` 2012, preceded by EoC `IDX-160`), `IDX-130` (`PNAS` 2011), `IDX-132` (`PLOS ONE` 2012), `IDX-142` (`AJRCMB` 2012), `IDX-143` (`J Appl Physiol` 2012), `IDX-145` (`JCI` 2008), active EoC `IDX-159` (`JCI` 2011, paired with erratum `IDX-524`), and erratum `IDX-605` (*NMR Biomed* 2015). Eleven additional airway/pulmonary ORI-linked records are captured externally (`EXT-001`–`EXT-011`).
- **UCSF Asthma Disability Study / Sherman Smith ORI series (`66 FR 54999`, Oct 31, 2001, FR Doc `01-27365`):** Formal federal finding of 107 fabricated/falsified patient interviews affecting 10 publications. Baseline index captures retracted targets `IDX-146` (`PMID:9655725`, `RetractionIn PMID:10988082`) and `IDX-147` (`PMID:9032197`, `RetractionIn PMID:10988083`) plus erratum `IDX-643` (`PMID:11246517`, target `PMID:10391660`); primary Federal Register notice added as `EXT-013`.
- **Other institutional & multi-paper clusters:** Imperial College / Edward M. Erin collective *AJRCCM* retraction (`PMID:21288870`, `IDX-128` sputum dialysis & `IDX-140` anti-TNF-α asthma trial); Mayo Clinic / Radhakrishnan B7-DC cluster (`IDX-144` *FASEB J* 2006, `IDX-151` *JACI* 2005); Kagoshima Univ / Matsuyama–Mitsuyama 2008 cluster (`IDX-127` *Chest*, `IDX-138` *Clin Exp Immunol*, `IDX-141` *Arthritis Rheum*, paywalled notices); Song/Otterbein/Choi airway smooth muscle cluster (`IDX-149` *AJRCMB* 2002, `IDX-153` *AJP-Lung* 2003); linked *Oncotarget* image-duplication pair (`IDX-086`, `IDX-090`).
- **Notable single high-impact / clinical / honest-error cases:**
  - `IDX-154` (*Br J Pharmacol* 1999, Adcock/Barnes glucocorticoid receptor NF-κB paper): retracted `2025-12-08` (`10.1111/bph.70309`, `PMID:41360625`) for image/figure duplication.
  - `IDX-065` (*JACI* 2021, Central Texas asthma ED visits): honest administrative dataset error; re-analyzed and republished (not misconduct).
  - `IDX-001` (*Cureus* 2025, pregnancy asthma/pulmonary oedema): author-requested retraction for missing patient consent and institutional approval.
  - `IDX-002` (*Heliyon* 2024, inflammatory cells/lung function): substantial unexplained authorship changes across submission/revision/post-acceptance.
  - `IDX-017` (*Ann Allergy Asthma Immunol* 2023, severe eosinophilic asthma biologics) & `IDX-043` (*Injury* 2021, HFNC severe asthma): Elsevier articles-in-press withdrawn with boilerplate text only (no reason disclosed).
  - `IDX-096` (*Sci Rep*, expired anti-tryptase antibody), `IDX-098` (*JAMA Netw Open* retract-and-replace, incidental asthma), `IDX-115` (*Thorax* Morales vendor prescription data incompleteness), `IDX-126` (*PLOS ONE* variable coding error), `IDX-102` (*APJAI* single unconsented patient, validity unaffected): ordinary honest-error / self-correction benchmarks.
  - `IDX-031` (*BMC Pulm Med* 2023): publisher administrative error publishing before peer review (incidental asthma mention).

---

## 4. Published Errata Analysis (`IDX-206`–`IDX-645`, `n=440`)

### 4.1 Severity & Disposition Distribution (Substantive vs. Ordinary Benchmark)

| Severity Tier | Count | Share of 440 | Share of 301 Text/Metadata Resolved | Role |
| --- | ---: | ---: | ---: | --- |
| `substantive_data_or_stats` | 47 | 10.7% | 15.6% | Altered numbers, sample sizes, p-values, tables, or statistical results |
| `substantive_figure_or_image` | 49 | 11.1% | 16.3% | Replaced/corrected figures, duplicated microscopy/FACS panels, tables |
| `substantive_methods_or_drug_or_coi` | 47 | 10.7% | 15.6% | Dosing, instruments, IRB/ethics, funding, COI, clinical characterization |
| **Subtotal: Substantive** | **143** | **32.5%** | **47.5%** | — |
| `minor_authorship_or_affiliation` | 66 | 15.0% | 21.9% | Ordinary name-spelling, author-order, affiliation corrections |
| `minor_typo_or_formatting` | 92 | 20.9% | 30.6% | Ordinary copyediting, typographical, punctuation, formatting fixes |
| **Subtotal: Minor / Ordinary** | **158** | **35.9%** | **52.5%** | Benchmark for routine production noise |
| `text_unavailable_unresolved` | 139 | 31.6% | — | Paywalled / stub-only / unlinked; cannot classify without full text |

Dispositions: `verified_erratum_fulltext` = **284** (64.5%), `paywalled_erratum_text_unavailable` = **131** (29.8%), `verified_erratum_metadata_only` = **23** (5.2%), `unlinked_erratum` = **2** (0.5%).<br>
Asthma relevance: `primary_asthma_epi_or_review` = **233**, `primary_asthma_clinical` = **134**, `primary_asthma_preclinical` = **68**, `incidental_mention` = **3**, `non_asthma_false_positive` = **2**.<br>
Top journals across 440 errata: *PLoS One* (21), *AJRCCM* (16), *ERJ* (14), *Ann Allergy Asthma Immunol* (13), *J Asthma Allergy* (13), *Scientific Reports* (12), *Advances in Therapy* (9), *Frontiers in Immunology* (8), *npj Prim Care Respir Med* (8), *BMC Pulm Med* (8).

### 4.2 High-Impact Substantive & Integrity-Linked Errata

| Row | Year | Journal | DOI / ID | Severity / Misconduct Class | Summary of What Changed & Clinical/Statistical Impact |
| --- | --- | --- | --- | --- | --- |
| `IDX-524` | 2018 | *J Clin Invest* | `10.1172/jci123039` / `PMC6159977` | `substantive_data_or_stats` / `proven_misconduct_or_fraud` | Duke Univ investigation / `84 FR 60097` (Potts-Kant): fabricated/falsified *flexiVent* data (Figs 1A, 2A, 7D) in `PMID:21285515` (paired with active EoC `IDX-159`). |
| `IDX-605` | 2015 | *NMR Biomed* | `10.1002/nbm.3365` / `PMID:26174861` | `substantive_figure_or_image` / `proven_misconduct_or_fraud` | Explicitly named in `84 FR 60097` (Potts-Kant): falsified *flexiVent* data in Figs 3B and 3C of `PMID:19204996` (full Wiley erratum text paywalled). |
| `IDX-643` | 2001 | *J Clin Epidemiol* | `10.1016/s0895-4356(00)00298-5` / `PMID:11246517` | `substantive_data_or_stats` / `proven_misconduct_or_fraud` | Title *"Acknowledgement and corrections for flawed data"* on `PMID:10391660` (grants `K04 HL03225`, `R01 HL56438`, `R01 OH03480`); part of `66 FR 54999` Sherman Smith UCSF Asthma Disability Study. |
| `IDX-460` | 2016 | *Diving Hyperb Med* | `PMID:27966207` | `substantive_data_or_stats` / `honest_error_or_reanalysis` | Indexed as erratum but is a COPE-aligned partial retraction withdrawing subgroup statistical analysis, Table 1, and risk-stratification advice. |
| `IDX-409` | 2022 | *AJRCCM* | `10.1164/rccm.v205erratum1` / `PMC8886989` | `substantive_data_or_stats` / `substantive_honest_correction` | Mismatched census-year linkage dropped 475 participants; cohort corrected `n=6,488 → 6,963`, updating Tables 1–3, Figs 1–2, and supplements (core conclusions reported unchanged). |
| `IDX-340` | 2023 | *Thorax* | `10.1136/thoraxjnl-2020-215218corr1` / `PMC11148724` | `substantive_data_or_stats` / `substantive_honest_correction` | Night shift work/asthma re-analysis; extreme chronotype associations remained significant in Models 2–3, modifying original text. |
| `IDX-398` | 2022 | *Clin Infect Dis* | `10.1093/cid/ciac148` / `PMC8994580` | `substantive_data_or_stats` / `substantive_honest_correction` | `"yes"` and `"no"` rows for maternal smoking status during pregnancy were accidentally reversed in Table 1. |
| `IDX-546` | 2018 | *JCI Insight* | `10.1172/jci.insight.120932` | `substantive_data_or_stats` / `honest_error_or_reanalysis` | SARP cohort spirometry reference-equation error (FEV1/FVC% predicted for mixed European descent; Table 1, Fig 2, Fig 5F, Supp Fig 2); conclusions unaffected. |
| `IDX-504` | 2019 | *BMJ Open* | `10.1136/bmjopen-2018-022051corr2` / `PMC6588961` | `substantive_data_or_stats` / `honest_error_or_reanalysis` | Fig 1 matched cohort counts corrected (budesonide/formoterol Turbuhaler asthma `253 → 743`, COPD `132 → 348`). |
| `IDX-542` | 2018 | *PLoS One* | `10.1371/journal.pone.0197795` | `substantive_data_or_stats` / `honest_error_or_reanalysis` | All correlation signs involving sickness reversed in Tables 4 and 5 (conclusions unaffected). |
| `IDX-569` | 2018 | *Eur Respir J* | `10.1183/13993003.52020-2013` | `substantive_methods_or_drug_or_coi` / `honest_error_or_reanalysis` | ERS/ATS severe asthma guideline criteria (ACQ/ACT and OCS burst thresholds) corrected. |
| `IDX-295` | 2025 | *Eur Respir J* | `10.1183/13993003.52113-2024` | `substantive_methods_or_drug_or_coi` / `substantive_honest_correction` | Misreferenced AQLQ corrected to SAQ (adults) and PAQLQ (pediatric). |
| `IDX-548` | 2017 | *Multidiscip Respir Med* | `10.1186/s40248-017-0099-y` / `PMC5461730` | `substantive_methods_or_drug_or_coi` / `honest_error_or_reanalysis` | Tiotropium Respimat FDA/EMA dosage wording corrected. |
| `IDX-633`, `634`, `635`, `637` | 2002 | *AJRCCM* | `10.1164/ajrccm.166.5.err{3,5,6,8}` | `substantive_methods_or_drug_or_coi` / `editorial_integrity_disclosure` | Anqing, China asthma cohort block clarifying human-subjects IRB approval and enrollment timelines. |
| `IDX-313` | 2024 | *Br J Pharmacol* | `10.1111/bph.16430` / `PMC11318944` | `substantive_figure_or_image` / `image_or_data_anomaly_flag` | Wrong micrograph (Fig 1G, A549 cells + S1P) uploaded from another article during preparation. |
| `IDX-289` | 2025 | *Eur Respir J* | `10.1183/13993003.52059-2023` / `PMC12018759` | `substantive_figure_or_image` / `image_or_data_anomaly_flag` | Two errors discovered during further analysis of data (main conclusions reported unchanged). |
| `IDX-440` | 2021 | *Respir Res* | `10.1186/s12931-021-01642-x` / `PMC7869240` | `substantive_data_or_stats` / `honest_error_or_reanalysis` | Duplicated Fig 2b/2c panels and swapped Table S1 values. |
| `IDX-514` | 2019 | *ERJ Open Res* | `10.1183/23120541.50076-2018` / `PMC6360997` | `substantive_figure_or_image` / `honest_error_or_reanalysis` | Duplicated Fig 2a/2b panels replaced. |
| `IDX-354` | 2023 | *Cell Mol Immunol* | `10.1038/s41423-023-01038-5` / `PMC10310697` | `substantive_methods_or_drug_or_coi` / `substantive_honest_correction` | Two incorrectly attributed NIH grants (`P50 CA196530`, `P30 CA016359`) removed. |
| `IDX-645` | 1926 | *Indian Med Gaz* | `PMC5232010` / `PMID:29011140` | `substantive_methods_or_drug_or_coi` / `honest_error_or_reanalysis` | Historical clinical reversal: `"sympathetico-tonic"` → `"not sympathetico-tonic, but was vago-tonic"`. |

Image/table duplication anomalies flagged (treated strictly as anomalies, not proven misconduct): `IDX-213`, `231`, `285`, `289`, `310`, `313`, `325`, `366`, `372`, `399` (`errata_part1.csv`), plus `IDX-440` and `IDX-514` (`errata_part2.csv`).

---

## 5. External Additions & False-Positive Audit (`EXT-001`–`EXT-102`)

Full details and exact query strings live in [`external_sources.md`](external_sources.md) and [`external_additions.csv`](external_additions.csv).

- **70 genuine external additions / regulatory notices** missed by `data/asthma-index.csv`:
  - `external_verified_retraction` (**39**): includes `EXT-032` (`10.1155/2022/5800155`, target of orphan `IDX-172`), `EXT-039` (`10.1111/ijcp.14077`, `PMID:33550651`, Crossref retraction `10.1155/ijcp/9893825` updated `2026-12-15` despite PubMed lag), *ERJ* Firoozi (`PMID:20562121`), *JACI* (`10.1016/j.jaci.2008.12.643` / `2010.12.1089`), *Biomed Pharmacother* (`PMID:30212709`), *Tohoku J Exp Med* (`PMID:42844169`, 2026), *Rev Mal Respir* (`PMID:31010753`, French), 2 Potts-Kant pulmonary fibrosis records outside `84 FR 60097` (`EXT-049`/`053`), plus non-PubMed Hindawi/Springer/Taylor & Francis/IEEE records.
  - `external_regulatory_ori_linked_retraction` (**11**): Potts-Kant airway/pulmonary retractions named in `84 FR 60097` missed by `asthma` title/abstract search (uses *airway hyperreactivity*, *Muc5ac*, *ozone*).
  - `external_verified_withdrawal` (**13**): withdrawn articles-in-press and *Thorax* BTS withdrawn conference abstracts.
  - `external_verified_corrected_republished` (**3**): historical PubMed `Corrected and Republished Article` records (`PMID:10464829`, `2131236`, `7629007`).
  - `external_regulatory_ori_notice` (**2**): `84 FR 60097` (`2019-24291`, Potts-Kant) and `66 FR 54999` (`01-27365`, Sherman Smith).
  - `external_verified_retraction_and_replacement` (**2**): *JAMA Internal Medicine* Stefan et al. antibiotic/asthma hospitalization paper (`10.1001/jamainternmed.2018.5394`, `PMID:30688986`) and replacement notice (`10.1001/jamainternmed.2020.7599`, `PMID:33464281`) — ordinary analytic error, not misconduct.
- **1 routine non-error republication:** `PMID:29634828` (*JAMA* / *Medical Letter* benralizumab synopsis).
- **31 documented false positives (explicitly separated, never counted as retractions):**
  - `false_positive_non_asthma_or_incidental` (**13**): unrelated retractions mentioning asthma incidentally (plus Springer chapter `10.1007/978-3-031-28780-0_28`, 0 abstract).
  - `false_positive_openalex_cochrane_superseded` (**11**): superseded/withdrawn Cochrane reviews flagged `is_retracted:true` by OpenAlex or `update-type:retraction` by Crossref — routine editorial versioning, **not** misconduct.
  - `false_positive_pubmed_clot_or_lung_retraction` (**6**): physiological homonyms (*clot retraction*, *retraction of bronchi*, *coefficient of retraction*).
  - `false_positive_erratum_not_retraction` (**1**): Crossref `10.1016/j.yrmex.2019.100012` titled `Erratum to` a withdrawn article.

---

## 6. Separation of Anomalies vs. Proven Misconduct

- **Proven misconduct (`proven_misconduct_or_fraud` / `proven_misconduct_ori`):** Restricted strictly to records backed by formal institutional/federal findings (U.S. ORI `84 FR 60097` and `66 FR 54999`, Duke University inquiry, Imperial College/Erin collective admission). In baseline index: **17** retracted publications, **2** EoCs (`IDX-159`, `IDX-160`), **3** paired retraction notices, and **3** errata (`IDX-524`, `IDX-605`, `IDX-643`); externally: **2** Federal Register ORI notices + **11** `84 FR 60097`-linked airway/pulmonary retractions.
- **Editorial integrity retractions (`editorial_integrity_retraction`):** **95** retracted publications, **1** resolved EoC (`IDX-158`), **37** notices. Largely publisher-level systematic-manipulation, image-duplication, authorship, or duplicate-publication retractions — distinguished from adjudications of personal fraud.
- **Honest errors / self-corrections / reanalyses:** **13** retracted publications (e.g., `IDX-065`, `096`, `098`, `102`, `115`, `126`), **114** errata (`66` substantive honest corrections + `48` honest error/reanalysis), and Stefan et al. *JAMA Intern Med* retraction-and-replacement (`EXT-057`/`058`).
- **Unverified concerns & anomalies:** **3** active non-ORI EoCs (`IDX-155`, `156`, `157`) and **12** image/table duplication errata anomalies are kept strictly separated from misconduct findings.
- **Administrative / ordinary noise:** **158** minor errata (92 typos/formatting, 66 authorship/affiliation), **2** routine protocol/versioning items (`IDX-196` Cochrane withdrawal + 11 OpenAlex Cochrane false positives), **6** homonyms, and **1** cross-journal synopsis republication.

---

## 7. Caveats, Access Limits, and Unresolved Records

- **Paywalled / publisher-restricted baseline records (150 of 645 = 23.3%):**
  - Retracted publications (`paywalled_notice_only`, **17**): `IDX-023`, `064`, `101`, `103`, `105`, `106`, `113`, `116`, `119`, `127`, `131`, `136`, `137`, `138`, `141`, `148`, `152` (notably Kagoshima/Matsuyama 2008 cluster `IDX-127`, `138`, `141` and *Cell Cycle* `IDX-023` / `PMC9704403`).
  - Expressions of concern (`paywalled_notice_only`, **2**): `IDX-159` (`PMC5617660` restricted XML stub; underlying cause verified via `84 FR 60097` & `IDX-524`), `IDX-160` (`PMC6850743` restricted XML stub; resolved via `PMID:26177181` & `84 FR 60097`).
  - Published errata (**131** `paywalled_erratum_text_unavailable` + **2** `unlinked_erratum` [`IDX-258`, `IDX-535`]): full list queryable in `master_notices_audit.csv` where `index_status == 'Published erratum'` and `disposition` is `paywalled_erratum_text_unavailable` or `unlinked_erratum`. Note `IDX-642` (`PMID:12204882`): PubMed XML carries the original article abstract rather than erratum text, so it is held unresolved.
- **External caveats:** Full publisher HTML/PDF notice texts were not scraped for the 39 non-ORI `external_verified_retraction` records, so they are held as unresolved anomalies rather than misconduct. Retraction Watch public GitLab CSV (`69,224,835` bytes, `HTTP 200`) was skipped to keep the run lightweight. Crossref `query.title=asthma` misses airway-terminology papers lacking the word `asthma`. Crossref `update-type:expression-of-concern` (hyphen) returns 0; underscore `expression_of_concern` is required.
- **Indexing lag & date quirks:** PubMed lags Crossref/publisher retractions (e.g., `10.1111/ijcp.14077` updated `2026-12-15` in Crossref but still `Meta-Analysis` in PubMed). `IDX-224` carries a 2027 print-issue date on a 2026 Elsevier corrigendum. Eighty-six `errata_part2.csv` rows retain PubMed's `YYYY Mon` / `YYYY Mon DD` `notice_date` strings rather than normalized `YYYY-MM-DD`.
- **Taxonomy note:** `external_additions.csv` uses external-specific disposition/severity/relevance labels (`external_verified_retraction`, `direct_asthma`, etc.) and `errata_part1.csv` / `errata_part2.csv` use errata-appropriate `anomaly_vs_misconduct` labels (`substantive_honest_correction`, `ordinary_editorial_or_author_correction`, `image_or_data_anomaly_flag`, `unresolved_no_fulltext`) alongside the shared enum. All 26 standard columns are populated cleanly across all 747 master rows.

---

## 8. Reproducible Scripts, Endpoints, and Deliverables

| Path | Role | Rows / Output |
| --- | --- | --- |
| [`scripts/merge_and_verify.py`](scripts/merge_and_verify.py) | Schema, coverage, ID/URL, and merge validator | `master_notices_audit.csv` (747 rows) |
| [`scripts/audit_retracted_part1.py`](scripts/audit_retracted_part1.py) | Retracted `1`–`77` + EoC `155`–`160` | `retracted_part1.csv` (77), `eoc_audit.csv` (6) |
| [`scripts/audit_retracted_part2.py`](scripts/audit_retracted_part2.py) | Retracted `78`–`154` + Notices `161`–`205` | `retracted_part2.csv` (77), `retraction_notices_reconciliation.csv` (45) |
| [`scripts/audit_errata_part1.py`](scripts/audit_errata_part1.py) | Errata `206`–`425` | `errata_part1.csv` (220) |
| [`scripts/audit_errata_part2.py`](scripts/audit_errata_part2.py) | Errata `426`–`645` | `errata_part2.csv` (220) |
| [`scripts/audit_external_sources.py`](scripts/audit_external_sources.py) | PubMed, OpenAlex, Crossref, Federal Register/ORI | `external_additions.csv` (102), `external_sources.md` |

Primary API endpoints queried on `2026-12-28`: NCBI E-utilities (`https://eutils.ncbi.nlm.nih.gov/entrez/eutils/` — `esearch`, `esummary`, `elink`, `efetch` on `db=pubmed` and `db=pmc`), Crossref REST API (`https://api.crossref.org/works/`), OpenAlex API (`https://api.openalex.org/works`), U.S. Federal Register API (`https://www.federalregister.gov/api/v1/documents/2019-24291.json`), and GovInfo (`https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm`).
