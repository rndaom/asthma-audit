# Phase 9 Incremental Notice Checkpoint (`data/broad/index-{0300,0325,0350,0375}.csv`)

Check date: `2026-12-28`
Checkpoint scope: **4** complete `data/broad` shards (`index-0300.csv`, `index-0325.csv`, `index-0350.csv`, `index-0375.csv` plus paired `repeats-03*.csv` totaling **`100,000`** records; `next_broad_from = "0400"`).
Status & taxonomy rules: Separates **`primary_publication_status`** (what the record actually is) from **`algorithm_status`** (why `scripts/screen.py` flagged it), distinguishes whether the *specific corrected error* pertains to asthma (`error_pertains_to_asthma`), and reserves **`explicit_primary_endpoint_error`** strictly for explicitly identified primary endpoints.

Deliverables:
- [`broad_0300_already_covered.csv`](broad_0300_already_covered.csv) (**67** rows)
- [`broad_0300_dispositions.csv`](broad_0300_dispositions.csv) (**317** truly new rows, 32 columns)
- [`broad_0300_genuine_missed.csv`](broad_0300_genuine_missed.csv) (**238** genuine previously missed actions)
- [`broad_0300_substantive_errata_and_asthma.csv`](broad_0300_substantive_errata_and_asthma.csv) (**44** substantive errata or asthma-linked rows)
- [`broad_0300_manifest.json`](broad_0300_manifest.json) (exact shard SHA-256 digests & `next_broad_from = "0400"`)
- Validation & merge script: [`scripts/merge_and_verify_broad_0300.py`](scripts/merge_and_verify_broad_0300.py)

---

## 1. Exact 4-Shard Set Closure & Manifest

| Shard | Index Rows | Repeats | Combined | `notice==1` | SHA-256 (prefix 12) |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/broad/index-0300.csv` | 24,997 | 3 | 25,000 | 101 | `359ee33061cd` |
| `data/broad/index-0325.csv` | 24,997 | 3 | 25,000 | 104 | `96fc98b55e24` |
| `data/broad/index-0350.csv` | 25,000 | 0 | 25,000 | 89 | `d9beb62eba06` |
| `data/broad/index-0375.csv` | 24,997 | 3 | 25,000 | 90 | `01693bc09645` |
| **Total (4 shards)** | **99,991** | **9** | **100,000** | **384** | Exact closure |

- **Set closure (`384 / 384`):** `67` already covered (`44` `prior_direct_0000_0200`, `18` `master_direct`, `5` `master_linked`) + `317` truly new (`297 MED`, `19 PMC`, `1 PPR`) = **`384`** (`overlap = 0`, `missing = 0`, `extra = 0`).
- **Overall `data/broad` progress:** `399,977 / 733,096` unique records processed (`cursor_exhausted = false`; next checkpoint **`--broad-from 0400`**).

---

## 2. Classification Breakdown (`317` Truly New Rows)

| Dimension | Category | Count | % |
| --- | --- | ---: | ---: |
| **Disposition** | `genuine_previously_missed_action` | **238** | 75.1% |
| | `false_positive_notice_flag` | **42** | 13.2% |
| | `unknown_or_access_limited` | **37** | 11.7% |
| **Notice subtype** | `retraction` | **147** | 46.4% |
| | `minor_erratum` | **46** | 14.5% |
| | `not_a_notice` | **42** | 13.2% |
| | `substantive_erratum` | **39** | 12.3% |
| | `unknown_erratum_or_notice` | **37** | 11.7% |
| | `retraction_notice` | **5** | 1.6% |
| | `preprint_withdrawal_or_notice` | **1** | 0.3% |
| **Asthma relevance** | `adjacent_respiratory_or_allergy` | **138** | 43.5% |
| | `non_asthma_broad_hit` | **86** | 27.1% |
| | `incidental_mention` | **77** | 24.3% |
| | `direct_asthma` | **9** | 2.8% |
| | `unknown_or_unverified` | **7** | 2.2% |
| **Asthma in outcome definition** | `no_non_asthma_outcome` | **291** | 91.8% |
| | `unknown_fulltext_unavailable` | **20** | 6.3% |
| | `yes_subgroup_or_covariate` | **4** | 1.3% |
| | `yes_secondary_or_other_outcome` | **2** | 0.6% |
| | `yes_explicit_primary_endpoint` | **0** | 0.0% |
| **`error_pertains_to_asthma`** | `no_non_asthma_error` | **205** | 64.7% |
| | `not_applicable_non_notice` | **67** | 21.1% |
| | `unknown_unrecovered` | **37** | 11.7% |
| | `yes_asthma_secondary_or_covariate_or_text` | **8** | 2.5% |
| | `yes_asthma_primary_or_dose` | **0** | 0.0% |
| **`erratum_error_category`** | `not_applicable_retraction_eoc_or_non_notice` | **232** | 73.2% |
| | `minor_typo_or_author_metadata` | **42** | 13.2% |
| | `figure_or_display_error` | **19** | 6.0% |
| | `narrative_or_methods_or_discussion_error` | **12** | 3.8% |
| | `secondary_or_other_result_error` | **10** | 3.2% |
| | `dose_reporting_error` | **2** | 0.6% |
| | `explicit_primary_endpoint_error` | **0** | 0.0% |
| **Access status detail** | `recovered_pmc_xml` | **205** | 64.7% |
| | `not_applicable_metadata_sufficient` | **62** | 19.6% |
| | `xml_body_absent_pdf_unchecked_or_unavailable` | **38** | 12.0% |
| | `recovered_pubmed_abstract_or_open_html` | **12** | 3.8% |
| | `verified_paywall_subscription_required` | **0** | 0.0% |

> **Key high-level finding:** Across all **317** truly new records in `broad-0300`, there are **`0` `explicit_primary_endpoint_error`**, **`0` `yes_asthma_primary_or_dose`**, **`0` `eoc`**, and **`0` premature paywall assumptions**.

---

## 3. Two `dose_reporting_error` Errata & Notable Non-Asthma Clinical Corrections

All records below were independently verified directly against cached PMC XMLs.

| ID | Record / PMCID (Year) | Relevance / Category | Verified XML Finding |
| --- | --- | --- | --- |
| `B300-P1-038` | `MED:28138232` / `PMC5237599` (*Int J Chron Obstruct Pulmon Dis* 2017) | `adjacent_respiratory_or_allergy` / `dose_reporting_error` | SHINE COPD Fig. 5 x-axis dose labels corrected: IND **`110 µg od` → `150 µg od`**, GLY **`110 µg od` → `50 µg od`**. *(Exact label wording only; no dosing advice.)* |
| `B300-P1-049` | `MED:28640215` / `PMC5537761` (*Nutrients* 2017) | `non_asthma_broad_hit` / `dose_reporting_error` | Probiotic dose corrected in Tables 1–2 and Results text from **`2 × 10¹⁰` → `1 × 10¹⁰` CFU/day** (`20×` → `10×` product dose). |
| `B300-P1-070` | `MED:29576764` / `PMC5863213` (*Front Immunol* 2018) | `adjacent_respiratory_or_allergy` / `secondary_or_other_result_error` | Table 3 PPSV23 protective titer inequality signs (`>`/`<` → `≥`/`≤`) and **1,000× unit error (`mg/mL` → `μg/mL`)** corrected. |
| `B300-P1-072` | `MED:29690881` / `PMC5914021` (*Respir Res* 2018) | `adjacent_respiratory_or_allergy` / `narrative_or_methods_or_discussion_error` | COPD bronchodilator Abstract Conclusions direction reversed: **`"decrease of basal IC"` → `"increase of basal IC"`**. |
| `B300-P1-073` | `MED:29712563` / `PMC5928593` (*Respir Res* 2018) | `adjacent_respiratory_or_allergy` / `secondary_or_other_result_error` | Replaces Table 1 `FEV1/FVC` values in tobacco-smoke vs biomass-smoke COPD comparison. |
| `B300-P1-036` | `MED:28138230` / `PMC5237589` (*Int J Chron Obstruct Pulmon Dis* 2017) | `adjacent_respiratory_or_allergy` / `narrative_or_methods_or_discussion_error` | COPD ICS/LABA study inclusion period corrected to `Jan 1, 2010–Dec 31, 2011` (from `2009` on p. 2749 / `2011` on p. 2750). |
| `B300-P1-004` | `MED:24015800` / `PMC3846441` (*Allergy Asthma Clin Immunol* 2013) | `adjacent_respiratory_or_allergy` *(excluded from asthma)* | Egg-allergy IgE/IgG4 Results swapped PFC/NFC labels (`4.83` vs `46.71`) and significance reversed; conclusions unchanged. |
| `B300-P2-004` | `MED:30100714` / `PMC6065468` (*Int J Chron Obstruct Pulmon Dis* 2018) | `adjacent_respiratory_or_allergy` / `figure_or_display_error` | Replaces Figure 1 and corrects inhaler overdosing percentages in Price et al. 2018 (Genuair `33.2%` → corrected text, Ellipta, Respimat). |
| `B300-P3-073` | `MED:35419002` / `PMC8996774` (*Front Immunol* 2022) | `adjacent_respiratory_or_allergy` / `figure_or_display_error` | Fixes Figure 1C/1H blue-line legend typos (`CRTH2+` → `CRTH2-`, `Lin` → `Lin-`) in BQ123 *Alternaria* study. |
| `B300-P4-042` | `MED:36921274` (*MMWR* 2023) | `adjacent_respiratory_or_allergy` / `narrative_or_methods_or_discussion_error` | Corrected and republished COVID-19 bivalent mRNA VE report (`from PMID:36927730`). |

---

## 4. Eight Asthma-Pertaining Errata (`yes_asthma_secondary_or_covariate_or_text`)

| ID | Record / PMCID (Year) | Category | Verified Summary |
| --- | --- | --- | --- |
| `B300-P1-023` | `MED:27143617` / `PMC4902086` (*Rev Saude Publica* 2016) | `narrative_or_methods_or_discussion_error` | ERICA Brazilian adolescent asthma prevalence: p. 3 items a/b replaced English wheezing and doctor-diagnosed asthma questions with Portuguese. |
| `B300-P1-024` | `MED:27159012` / `PMC4861268` (*PLoS One* 2016) | `figure_or_display_error` | Table 1 footnote (c) wording corrected for linear regression P-values with natural log-transformed FeNO (asthma covariate shown). |
| `B300-P1-055` | `MED:29082925` / `PMC5611578` (2017) | `minor_typo_or_author_metadata` | Corrects author spelling (`Malayka Rahmen` → `Malayka Rahman`) in U-BIOPRED EU asthma patient-involvement commentary. |
| `B300-P2-003` | `MED:30061450` / `PMC6067335` (*BMJ Open* 2017) | `secondary_or_other_result_error` | Table 1 & Supp Table 1 decimal discrepancies corrected (`Asthma/wheezy bronchitis 4.4%`; absolute counts/main results unchanged). |
| `B300-P2-032` | `MED:31481103` / `PMC6720376` (*Genome Biol* 2019) | `figure_or_display_error` | Replaces wrong Figs 2–3 (Fig 2 covers asthma-associated SNP `rs12936231`) and removes stray `"1e7"` on Fig 4a. |
| `B300-P2-065` | `MED:32938473` / `PMC7493318` (*BMC Health Serv Res* 2019) | `secondary_or_other_result_error` | Missing **8%** of primary care contacts updated Figs 1–3 & Tables 1–4 (includes `asthma` among acute diagnoses). |
| `B300-P3-024` | `MED:34447246` / `PMC8382963` (*Int J Chron Obstruct Pulmon Dis* 2021) | `secondary_or_other_result_error` | Replaces Table 1 (`950` COPD patients, incl. concomitant asthma `176 (19%)`, `58 (15%)`, `118 (21%)`, `p=0.015`); main outcomes unchanged. |
| `B300-P4-078` | `PMC:PMC9944861` (*J Allergy Clin Immunol* 2013) | `narrative_or_methods_or_discussion_error` | Corrects TCRI prospective cohort description (`673` term infants `>=37 wk`, birth weight `>=2275 g`) in maternal asthma ARI study (`PMC3340428`). |

**Five `retraction_notice` & one preprint withdrawal:** `B300-P1-003` (`PMC3750623`, camomile contact dermatitis consent withdrawn), `B300-P1-007` (`PMC4137810`, diacetyl front-only XML), `B300-P1-008` (`MED:25780891`, *Iran J Allergy Asthma Immunol* nephrology letters), `B300-P2-012` (`PMC6322888`, PPAR retraction notice, front-only XML), `B300-P4-072` (`PMC4399747`, duplicate CSACI pollen-counting abstract), and `B300-P4-079` (`PPR:PPR638364`, medRxiv environmental tobacco smoke MR withdrawal due to paternal smoking GWAS issue).

---

## 5. Quality Notes & Verification Adjustments

- **Pre-merge adjustments applied:**
  - Part 2 (`B300-P2-002` affiliation, `B300-P2-030` `"C"`→`"c"` typo, `B300-P2-071` missing Greek `χ`) downgraded `substantive_erratum` → `minor_erratum` / `minor_typo_or_author_metadata`.
  - Part 2 `B300-P2-035` (omitted supplementary materials) → `narrative_or_methods_or_discussion_error`; `B300-P2-025` (duplicate Table 2A/2B) → `figure_or_display_error`.
  - Part 2 asthma-pertaining errata (`B300-P2-003`, `032`, `065`) upgraded from XML text verification; raw XML-header summaries replaced with concise factual summaries across 10 Part 2 rows.
  - Part 4's `14` `unknown_erratum_or_notice` rows harmonized from `genuine_previously_missed_action` → `unknown_or_access_limited` (matching Parts 1–3).
- **Clean-copy zero-cache reproduction test (`PASS`):** Ran `screen_broad_0300.py --broad-from 0300 --broad-to 0375` → `merge_and_verify_broad_0300.py --merge` in a temporary workspace with **no pre-existing cache**; confirmed `0` errors and **4/4 byte-for-byte parity** (`broad_0300_already_covered.csv`, `broad_0300_dispositions.csv`, `broad_0300_genuine_missed.csv`, `broad_0300_substantive_errata_and_asthma.csv`).

---

## 6. Reproducible Scripts

| Script | Classification | Scope |
| --- | --- | --- |
| [`scripts/screen_broad_0300.py`](scripts/screen_broad_0300.py) | **`OFFLINE-REPRODUCIBLE`** | 4-shard deterministic screen & manifest (`--broad-from 0300 --broad-to 0375`; next `--broad-from 0400`) |
| [`scripts/merge_and_verify_broad_0300.py`](scripts/merge_and_verify_broad_0300.py) | **`OFFLINE-REPRODUCIBLE`** | Validates 31-col schema, strict taxonomies, `384/384` closure, and merges deliverables |
| [`scripts/audit_broad_0300_p1.py`](scripts/audit_broad_0300_p1.py) | **`INITIAL-RETRIEVAL`** | `queue_index 0..79` (`80` rows) |
| [`scripts/audit_broad_0300_p2.py`](scripts/audit_broad_0300_p2.py) | **`INITIAL-RETRIEVAL`** | `queue_index 80..158` (`79` rows) |
| [`scripts/audit_broad_0300_p3.py`](scripts/audit_broad_0300_p3.py) | **`INITIAL-RETRIEVAL`** | `queue_index 159..237` (`79` rows) |
| [`scripts/audit_broad_0300_p4.py`](scripts/audit_broad_0300_p4.py) | **`INITIAL-RETRIEVAL`** | `queue_index 238..316` (`79` rows) |
