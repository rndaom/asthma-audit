# Broad Corpus Extension Audit (`index-0600`–`index-0675`)

Check date: `2026-12-28`
Query: `(asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma*) AND FIRST_IDATE:[1000-01-01 TO 2026-12-28]`
Source shards: `data/broad/index-{0600,0625,0650,0675}.csv` plus `repeats-06*.csv` (`100,000` combined records; `699,940 / 733,097` cumulative unique `data/broad` records; `cursor_exhausted = false`; **`next_broad_from = "0700"`**).

---

## 1. Exact Closure & Screening Summary

| Shard | Index Rows | Repeat Rows | Combined | `notice == 1` | SHA-256 (first 12) |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/broad/index-0600.csv` | `25,000` | `0` | `25,000` | `61` | `d325b2191250` |
| `data/broad/index-0625.csv` | `24,998` | `2` | `25,000` | `54` | `34d5ca4c2b9a` |
| `data/broad/index-0650.csv` | `25,000` | `0` | `25,000` | `57` | `2e4eda3fc0e3` |
| `data/broad/index-0675.csv` | `24,999` | `1` | `25,000` | `34` | `f592fa40f01e` |
| **Total** | **`99,997`** | **`3`** | **`100,000`** | **`206`** | Exact closure (`overlap=0`, `missing=0`, `extra=0`) |

- **Already covered (`56`):** `prior_direct_0000_0200 = 45`, `master_direct = 9`, `clinical_correction_trials = 2` (`MED:2299101` → `CT-010`; `PMC1661868` → `CT-009`). Recorded in [`broad_0600_already_covered.csv`](broad_0600_already_covered.csv).
- **Truly new audited (`150`):** `MED = 87`, `PMC = 63` (`1966–2020`). Recorded in [`broad_0600_dispositions.csv`](broad_0600_dispositions.csv) (`31` schema columns + `audit_part`), [`broad_0600_genuine_missed.csv`](broad_0600_genuine_missed.csv) (`50` rows), and [`broad_0600_substantive_errata_and_asthma.csv`](broad_0600_substantive_errata_and_asthma.csv) (`3` rows).
- **Clinical trial correction cross-check:** `0` additional `CT-###` duplicates found among the `150` new records.

---

## 2. Classification Breakdown (`150` Truly New Records)

| Dimension | Category | Count |
| --- | --- | ---: |
| `disposition_group` | `unknown_or_access_limited` | **70** |
| | `genuine_previously_missed_action` | **50** |
| | `false_positive_notice_flag` | **30** |
| `notice_subtype` | `unknown_erratum_or_notice` | **70** |
| | `retraction` | **43** |
| | `not_a_notice` | **30** |
| | `minor_erratum` | **4** |
| | `substantive_erratum` | **3** |
| `asthma_relevance` | `non_asthma_broad_hit` | **67** |
| | `adjacent_respiratory_or_allergy` | **46** |
| | `incidental_mention` | **15** |
| | `direct_asthma` | **12** |
| | `unknown_or_unverified` | **10** |
| `asthma_in_outcome_definition` | `no_non_asthma_outcome` | **118** |
| | `unknown_fulltext_unavailable` | **31** |
| | `yes_secondary_or_other_outcome` | **1** |
| `error_pertains_to_asthma` | `unknown_unrecovered` | **70** |
| | `no_non_asthma_error` | **49** |
| | `not_applicable_non_notice` | **30** |
| | `yes_asthma_secondary_or_covariate_or_text` | **1** |
| `erratum_error_category` | `not_applicable_retraction_eoc_or_non_notice` | **143** |
| | `minor_typo_or_author_metadata` | **4** |
| | `secondary_or_other_result_error` | **2** |
| | `narrative_or_methods_or_discussion_error` | **1** |
| `access_status_detail` | `xml_body_absent_pdf_unchecked_or_unavailable` | **64** |
| | `recovered_pmc_xml` | **58** |
| | `not_applicable_metadata_sufficient` | **15** |
| | `recovered_pubmed_abstract_or_open_html` | **13** |

- **`explicit_primary_endpoint_error = 0`**, **`dose_reporting_error = 0`**, **`yes_asthma_primary_or_dose = 0`**, **`verified_paywall_subscription_required = 0`**.
- **Consistent access taxonomy:** All `70 / 70` `unknown_erratum_or_notice` records sit in `disposition_group = unknown_or_access_limited` (primarily `1966–2013` front-only PMC XMLs and historical `[corrected]` records without linked notice text). Absence of XML body text is not treated as proof of paywall.

---

## 3. Substantive Errata, Direct Asthma Targets & Access-Limited Notices

| ID | Record / PMCID | Subtype | Relevance | Error Category | Pertains to Asthma | Summary |
| --- | --- | --- | --- | --- | --- | --- |
| `B600-P2-044` | `PMC1469387` | `substantive_erratum` | `direct_asthma` | `narrative_or_methods_or_discussion_error` | `yes_asthma_secondary_or_covariate_or_text` | *Environ Health Perspect* 1996;104(6):610 (*The Attack of Asthma*): fixes *NYT* → *AJPH* 1993 attribution, ever-had-asthma `%` vs `"rates of asthma"` wording, and table date `"1976 and 1908"` → `"1980"`. |
| `B600-P2-026` | `MED:31215903` / `PMC6452835` | `substantive_erratum` | `non_asthma_broad_hit` | `secondary_or_other_result_error` | `no_non_asthma_error` | Corrected and republished hospital readmissions data-mining paper (from `MED:31214343`); non-asthma. |
| `B600-P2-045` | `PMC1469610` | `substantive_erratum` | `non_asthma_broad_hit` | `secondary_or_other_result_error` | `no_non_asthma_error` | *EHP* 1996 erratum for Parsonnet cancer review: rutin and quercetin corrected from aromatic amines to phenolic flavonoids. |

- **Front-only `direct_asthma` PMC notices (`11` rows in Part 3, all `unknown_or_access_limited` / `xml_body_absent_pdf_unchecked_or_unavailable`):** `PMC1745425` (*Thorax* 1999), `PMC1746261` → `PMC1745946` (*Thorax* 2002), `PMC1943490` → `PMC1943585` (*BMJ* 1966), `PMC1982353` → `PMC1981823` (*BMJ* 1969), `PMC1985327` → `PMC1985239` (*BMJ* 1968), `PMC1985502` → `PMC1985415` (*BMJ* 1968), `PMC2328380` → `PMC2328459` (*Can Fam Physician* 1999), `PMC2380047` → `PMC2379945` (*Can Fam Physician* 1994), `PMC2551101` → `PMC2551370` (*BMJ* 1995), `PMC296468` → `PMC329525` (*J Clin Invest* 1990), and `PMC474146` → `PMC467832` (*Thorax* 1994).
- **Withdrawn abstract stubs (`7` rows in Part 3):** `PMC3467506`, `PMC3642586`, `PMC3642608`, `PMC3642818`, `PMC3642916`, `PMC3643164`, and `PMC3643165` (`"Abstract withdrawn"`, no authors/target/reason in XML).
- **Retractions (`43` total, `0` `direct_asthma`):** `26` in Part 1 (linked directly to PubMed retraction notice PMIDs) and `17` in Part 2.
- **Minor errata (`4`) & false-positive flags (`30`):** includes `B600-P1-006` (`MED:12781059` title typo `"obstractive"` → `"obstructive"`), plus clinical/statistical/imaging/surgical non-notices (`15` Part 1, `15` Part 2).

---

## 4. Reproducibility & Scripts

- Screening & manifest (`OFFLINE-REPRODUCIBLE`): [`scripts/screen_broad_0600.py`](scripts/screen_broad_0600.py) → [`broad_0600_manifest.json`](broad_0600_manifest.json), [`broad_0600_already_covered.csv`](broad_0600_already_covered.csv).
- Retrieval & audit scripts (`INITIAL-RETRIEVAL`): [`scripts/audit_broad_0600_p1.py`](scripts/audit_broad_0600_p1.py), [`scripts/audit_broad_0600_p2.py`](scripts/audit_broad_0600_p2.py), [`scripts/audit_broad_0600_p3.py`](scripts/audit_broad_0600_p3.py).
- Validation & merge (`OFFLINE-REPRODUCIBLE`): [`scripts/merge_and_verify_broad_0600.py`](scripts/merge_and_verify_broad_0600.py).
