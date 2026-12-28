# Broad Corpus Extension Audit (`index-0500`–`index-0575`)

Check date: `2026-12-28`
Query: `(asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma*) AND FIRST_IDATE:[1000-01-01 TO 2026-12-28]`
Source shards: `data/broad/index-{0500,0525,0550,0575}.csv` plus `repeats-05*.csv` (`100,000` combined records; `599,943 / 733,096` cumulative unique `data/broad` records; `cursor_exhausted = false`; **`next_broad_from = "0600"`**).

---

## 1. Exact Closure & Screening Summary

| Shard | Index Rows | Repeat Rows | Combined | `notice == 1` | SHA-256 (first 12) |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/broad/index-0500.csv` | `24,994` | `6` | `25,000` | `59` | `dc7cc765d1c3` |
| `data/broad/index-0525.csv` | `24,999` | `1` | `25,000` | `52` | `97c7040cb052` |
| `data/broad/index-0550.csv` | `24,998` | `2` | `25,000` | `58` | `01860ee16fec` |
| `data/broad/index-0575.csv` | `24,987` | `13` | `25,000` | `47` | `77d16ec3c671` |
| **Total** | **`99,978`** | **`22`** | **`100,000`** | **`216`** | Exact closure (`overlap=0`, `missing=0`, `extra=0`) |

- **Already covered (`53`):** `prior_direct_0000_0200 = 34`, `master_direct = 16`, `clinical_correction_trials = 3` (`PMC2080723`, `PMC2111191` → `CT-059`; `PMC56373` → `CT-037`). Recorded in [`broad_0500_already_covered.csv`](broad_0500_already_covered.csv).
- **Truly new audited (`163`):** `MED = 123`, `PMC = 39`, `PAT = 1` (`1995–2021`). Recorded in [`broad_0500_dispositions.csv`](broad_0500_dispositions.csv) (`31` schema columns + `audit_part`), [`broad_0500_genuine_missed.csv`](broad_0500_genuine_missed.csv) (`83` rows), and [`broad_0500_substantive_errata_and_asthma.csv`](broad_0500_substantive_errata_and_asthma.csv) (`8` rows).
- **Clinical trial correction cross-check:** `0` additional `CT-###` duplicates found among the `163` new records.

---

## 2. Classification Breakdown (`163` Truly New Records)

| Dimension | Category | Count |
| --- | --- | ---: |
| `disposition_group` | `genuine_previously_missed_action` | **83** |
| | `false_positive_notice_flag` | **45** |
| | `unknown_or_access_limited` | **35** |
| `notice_subtype` | `retraction` | **71** |
| | `not_a_notice` | **45** |
| | `unknown_erratum_or_notice` | **35** |
| | `minor_erratum` | **7** |
| | `substantive_erratum` | **5** |
| `asthma_relevance` | `non_asthma_broad_hit` | **65** |
| | `adjacent_respiratory_or_allergy` | **53** |
| | `incidental_mention` | **38** |
| | `direct_asthma` | **7** |
| `asthma_in_outcome_definition` | `no_non_asthma_outcome` | **150** |
| | `unknown_fulltext_unavailable` | **9** |
| | `yes_subgroup_or_covariate` | **3** |
| | `yes_secondary_or_other_outcome` | **1** |
| `erratum_error_category` | `not_applicable_retraction_eoc_or_non_notice` | **151** |
| | `minor_typo_or_author_metadata` | **6** |
| | `narrative_or_methods_or_discussion_error` | **4** |
| | `figure_or_display_error` | **1** |
| | `secondary_or_other_result_error` | **1** |
| `error_pertains_to_asthma` | `not_applicable_non_notice` | **72** |
| | `no_non_asthma_error` | **53** |
| | `unknown_unrecovered` | **35** |
| | `yes_asthma_secondary_or_covariate_or_text` | **3** |
| `access_status_detail` | `recovered_pmc_xml` | **97** |
| | `xml_body_absent_pdf_unchecked_or_unavailable` | **36** |
| | `recovered_pubmed_abstract_or_open_html` | **27** |
| | `not_applicable_metadata_sufficient` | **3** |

- **`explicit_primary_endpoint_error = 0`**, **`dose_reporting_error = 0`**, **`yes_asthma_primary_or_dose = 0`**, **`verified_paywall_subscription_required = 0`**.
- **Consistent access taxonomy:** All `35 / 35` `unknown_erratum_or_notice` records sit in `disposition_group = unknown_or_access_limited` (`30` front-only PMC records in Part 4, `4` PubMed `[corrected]` entries in Part 1, and `1` empty-body PMC XML `PMC6192802` in Part 3). Absence of XML body text is not treated as proof of paywall.
- **Labeling note on retractions:** `retraction` rows (`71` total) carry `not_applicable_retraction_eoc_or_non_notice` in `erratum_error_category`; `error_pertains_to_asthma` records `no_non_asthma_error` in Parts 1 and 3 (`44` rows) and `not_applicable_non_notice` in Part 2 (`27` rows).

---

## 3. Substantive Errata & Direct Asthma Findings (`8` Rows)

| ID | Record / PMCID | Subtype | Relevance | Error Category | Pertains to Asthma | Summary |
| --- | --- | --- | --- | --- | --- | --- |
| `B500-P1-003` | `MED:16026619` / `PMC1180823` | `substantive_erratum` | `direct_asthma` | `narrative_or_methods_or_discussion_error` | `yes_asthma_secondary_or_covariate_or_text` | *BMC Emerg Med* 2005: corrects printed ICD-10 range for the `"chronic obstructive pulmonary disease / asthma"` index-admission group (`J44.0–45.9` → `J40.0–J46`, plus `J12`) and acute coronary syndrome in UK readmission study (`PMID:15663793`). |
| `B500-P4-021` | `PMC1867972` | `substantive_erratum` | `direct_asthma` | `figure_or_display_error` | `yes_asthma_secondary_or_covariate_or_text` | *EHP* 2007: changes Fig 1 legend and p. 232 Results from `16` → `12` gene variants (`65,536` → `4,096` polygenotypes) for the asthma susceptibility model, and updates Fig 2 weighting from case to control SNP frequencies (`PMC1817705`). |
| `B500-P4-003` | `PMC1257675` | `minor_erratum` | `direct_asthma` | `minor_typo_or_author_metadata` | `yes_asthma_secondary_or_covariate_or_text` | *EHP* 2005: corrects *Karenia brevis* photo credit on algal-toxin asthma news item (`PMC1257583`). |
| `B500-P1-037` | `MED:23306666` / `PMC3978034` | `substantive_erratum` | `non_asthma_broad_hit` | `narrative_or_methods_or_discussion_error` | `no_non_asthma_error` | *Qual Life Res* 2013: corrected and republished paper on interpersonal discrimination and HRQoL. |
| `B500-P4-033` | `PMC4464111` | `substantive_erratum` | `adjacent_respiratory_or_allergy` | `secondary_or_other_result_error` | `no_non_asthma_error` | *BMC Infect Dis* 2014: Table 1 recruit coding error corrected (asthma appears in reproduced Table 1, but error involves recruits). |
| `B500-P4-037` | `PMC4832399` | `substantive_erratum` | `adjacent_respiratory_or_allergy` | `narrative_or_methods_or_discussion_error` | `no_non_asthma_error` | *ERJ* 2012: adds missing Bayer HealthCare editorial-support and sponsor-analysis disclosure (`PMC3393767`). |
| `B500-P4-031` | `PMC3462961` | `minor_erratum` | `adjacent_respiratory_or_allergy` | `narrative_or_methods_or_discussion_error` | `no_non_asthma_error` | *Qual Life Res* 2012: supplies missing electronic supplementary material for COPD care study (`PMC3220822`). |
| `B500-P4-035` | `PMC4643545` | `minor_erratum` | `non_asthma_broad_hit` | `minor_typo_or_author_metadata` | `no_non_asthma_error` | *J Neurol* 2014: footnote fixes in Tables 1–3 of MS mortality cohort (`COPD and asthma` comorbidity row). |

- **Additional unrecovered `direct_asthma` notices (`4` front-only PMC XMLs, `unknown_or_access_limited`):** `PMC152678` (*CMAJ* 2003, `PMC151995`), `PMC2080746` (*Thorax* 2006, `PMC1747445`), `PMC2791656` (*Paediatr Child Health* 2003, `PMC2791655`), and `PMC479331` (*Am J Hum Genet* 2002, `PMC1235539`).
- **Retractions (`71` total, `0` `direct_asthma`):** `21` in Part 1 (including respiratory/immunology studies in *J Immunol*, *PNAS*, *J Virol*, *AJRCCM*, and *AJRCMB*), `27` in Part 2 (including `PMID:25257390` sepsis/ALI and `PMID:28004389` withdrawn oral-health Cochrane review), and `23` in Part 3 (all linked to PubMed retraction notice PMIDs; no asthma title/abstract hits).
- **False-positive `notice == 1` flags (`45`):** clinical/statistical `"correction"` phrasing, botanical *Boswellia serrata* `"errata"` substrings, `"Synframe retractor"`, `"Retractile testes"`, and patent `PAT:RU2347576`.

---

## 4. Reproducibility & Scripts

- Screening & manifest (`OFFLINE-REPRODUCIBLE`): [`scripts/screen_broad_0500.py`](scripts/screen_broad_0500.py) → [`broad_0500_manifest.json`](broad_0500_manifest.json), [`broad_0500_already_covered.csv`](broad_0500_already_covered.csv).
- Retrieval & audit scripts (`INITIAL-RETRIEVAL`): [`scripts/audit_broad_0500_p1.py`](scripts/audit_broad_0500_p1.py), [`scripts/audit_broad_0500_p2.py`](scripts/audit_broad_0500_p2.py), [`scripts/audit_broad_0500_p3.py`](scripts/audit_broad_0500_p3.py), [`scripts/audit_broad_0500_p4.py`](scripts/audit_broad_0500_p4.py).
- Validation & merge (`OFFLINE-REPRODUCIBLE`): [`scripts/merge_and_verify_broad_0500.py`](scripts/merge_and_verify_broad_0500.py).
