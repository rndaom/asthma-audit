# Phase 10 Incremental Notice Checkpoint (`data/broad/index-{0400,0425,0450,0475}.csv`)

Check date: `2026-12-28`
Checkpoint scope: **4** complete `data/broad` shards (`index-0400.csv`, `index-0425.csv`, `index-0450.csv`, `index-0475.csv` plus paired `repeats-04*.csv` totaling **`100,000`** records; **`499,965 / 733,096`** unique `data/broad` records processed; `next_broad_from = "0500"`).

Deliverables:
- [`broad_0400_already_covered.csv`](broad_0400_already_covered.csv) (**56** rows)
- [`broad_0400_dispositions.csv`](broad_0400_dispositions.csv) (**215** truly new rows, 32 columns)
- [`broad_0400_genuine_missed.csv`](broad_0400_genuine_missed.csv) (**143** genuine previously missed actions)
- [`broad_0400_substantive_errata_and_asthma.csv`](broad_0400_substantive_errata_and_asthma.csv) (**26** substantive errata or asthma-linked rows)
- [`broad_0400_manifest.json`](broad_0400_manifest.json) (exact shard SHA-256 digests & `next_broad_from = "0500"`)
- Scripts: [`scripts/screen_broad_0400.py`](scripts/screen_broad_0400.py) (`OFFLINE-REPRODUCIBLE`), [`scripts/merge_and_verify_broad_0400.py`](scripts/merge_and_verify_broad_0400.py) (`OFFLINE-REPRODUCIBLE`), plus `INITIAL-RETRIEVAL` slice scripts `scripts/audit_broad_0400_p{1..4}.py`.

---

## 1. Exact 4-Shard Set Closure

| Shard | Index Rows | Repeats | Combined | `notice==1` | SHA-256 (prefix 12) |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/broad/index-0400.csv` | 24,995 | 5 | 25,000 | 81 | `5b945557118c` |
| `data/broad/index-0425.csv` | 24,999 | 1 | 25,000 | 76 | `8b79502a7333` |
| `data/broad/index-0450.csv` | 24,999 | 1 | 25,000 | 68 | `36f09c5862e0` |
| `data/broad/index-0475.csv` | 24,995 | 5 | 25,000 | 46 | `a2c3a8c8e4d5` |
| **Total (4 shards)** | **99,988** | **12** | **100,000** | **271** | Exact closure |

- **Set closure (`271 / 271`):** `56` already covered (`29` `prior_direct_0000_0200`, `24` `master_direct`, `3` `master_linked`) + `215` truly new (`176 MED`, `39 PMC`) = **`271`** (`overlap = 0`, `missing = 0`, `extra = 0`).

---

## 2. Classification Breakdown (`215` Truly New Rows)

| Dimension | Category | Count | % |
| --- | --- | ---: | ---: |
| **Disposition** | `genuine_previously_missed_action` | **143** | 66.5% |
| | `false_positive_notice_flag` | **38** | 17.7% |
| | `unknown_or_access_limited` | **34** | 15.8% |
| **Notice subtype** | `retraction` | **102** | 47.4% |
| | `not_a_notice` | **38** | 17.7% |
| | `unknown_erratum_or_notice` | **34** | 15.8% |
| | `substantive_erratum` | **20** | 9.3% |
| | `minor_erratum` | **18** | 8.4% |
| | `retraction_notice` | **2** | 0.9% |
| | `eoc` | **1** | 0.5% |
| **Asthma relevance** | `non_asthma_broad_hit` | **80** | 37.2% |
| | `adjacent_respiratory_or_allergy` | **75** | 34.9% |
| | `incidental_mention` | **47** | 21.9% |
| | `direct_asthma` | **13** | 6.0% |
| **Asthma in outcome definition** | `no_non_asthma_outcome` | **192** | 89.3% |
| | `unknown_fulltext_unavailable` | **20** | 9.3% |
| | `yes_subgroup_or_covariate` | **2** | 0.9% |
| | `yes_secondary_or_other_outcome` | **1** | 0.5% |
| | `yes_explicit_primary_endpoint` | **0** | 0.0% |
| **`error_pertains_to_asthma`** | `no_non_asthma_error` | **109** | 50.7% |
| | `not_applicable_non_notice` | **66** | 30.7% |
| | `unknown_unrecovered` | **34** | 15.8% |
| | `yes_asthma_secondary_or_covariate_or_text` | **6** | 2.8% |
| | `yes_asthma_primary_or_dose` | **0** | 0.0% |
| **`erratum_error_category`** | `not_applicable_retraction_eoc_or_non_notice` | **177** | 82.3% |
| | `minor_typo_or_author_metadata` | **14** | 6.5% |
| | `figure_or_display_error` | **11** | 5.1% |
| | `secondary_or_other_result_error` | **7** | 3.3% |
| | `narrative_or_methods_or_discussion_error` | **6** | 2.8% |
| | `dose_reporting_error` | **0** | 0.0% |
| | `explicit_primary_endpoint_error` | **0** | 0.0% |
| **Access status detail** | `recovered_pmc_xml` | **146** | 67.9% |
| | `xml_body_absent_pdf_unchecked_or_unavailable` | **36** | 16.7% |
| | `recovered_pubmed_abstract_or_open_html` | **18** | 8.4% |
| | `not_applicable_metadata_sufficient` | **15** | 7.0% |
| | `verified_paywall_subscription_required` | **0** | 0.0% |

All **34** `unknown_erratum_or_notice` rows are consistently placed in `unknown_or_access_limited` across all 4 parts.

---

## 3. Standout Verified Findings

- **`B400-P4-034` (`PMC3462503`, *J Asthma* 2011 — `direct_asthma`, `secondary_or_other_result_error`, `yes_asthma_secondary_or_covariate_or_text`):** Corrects treatment-arm attribution of the week-52 nonsignificant plasma cortisol `AUC0–24h` reduction (`p = .076`, `MF/F 200/10` vs `FP/S 250/50`) to match the figure (**not** a dosing or primary-outcome error; **duplicates `research/clinical/correction-trials/` `CT-100`**, `MED:20874458` / `PMC2993043`).
- **`PMC3898578` (*BMJ* 2013;346:f3306 — `adjacent_respiratory_or_allergy`, `secondary_or_other_result_error`):** Unswaps COPD pneumonia mortality arms: fluticasone/salmeterol **`97 (3.5%)`** vs budesonide/formoterol **`52 (1.9%)`** (`PMC3666306`).
- **`B400-P4-044` (`PMC3946762`, *PLoS One* 2014 — `yes_subgroup_or_covariate`, `yes_asthma_secondary_or_covariate_or_text`):** Error in Table 1 column 1 under the `"Asthma"` subgroup in Vitamin D & CAP study (`PMC3829945`).
- **`B400-P4-026` (`PMC2944106`, *EHP* 2010 — `direct_asthma`):** Removes two authors listed without permission on childhood asthma & traffic pollution letter (`PMC2920927`).
- **`B400-P1-009` (`MED:23776812` / `PMC3657990`, *Int J Appl Basic Med Res* 2012 — `direct_asthma`):** Abstract design phrasing changed from `"cross-sectional case-control"` to `"case-control"`.
- **`B400-P1-018` (`MED:25398118` / `PMC6850884`, `eoc`):** Expression of Concern for *AJRCCM* 2008 NRF2/ER-stress COPD lungs paper (`PMID:18556627`; front-only XML stub).
- **`B400-P1-019` (`MED:25438060` / `PMC4297205`, `retraction_notice`):** Retraction notice for *JCI* 2011 HDAC2/Nrf2 COPD macrophages paper (`PMID:22005302`; front-only XML stub).
- **`B400-P1-001` (`MED:18357658`, `retraction_notice`):** Retraction notice for atopic dermatitis breast-feeding paper (`PMID:17301435`).
- **Additional verified errata:** `PMC3563025` (Table 4B venom-IgE `67` → `37`), `PMC3398994` (publishes omitted Table 5 incl. chronic disease/asthma sensitivity analyses), `PMC3964030` (glycopyrronium SAE `11%` → `10%`), `B400-P4-029` (`PMC3110860`, PGD2 asthma review typo), `B400-P4-037` (`PMC3696043`, Mi'kmaq asthma education wording).
- **Clean-copy zero-cache parity test (`PASS`):** `screen_broad_0400.py --broad-from 0400 --broad-to 0475` → `merge_and_verify_broad_0400.py --merge` in a temp dir with no pre-existing cache passed with `0` errors and **4/4 byte-for-byte parity**.
