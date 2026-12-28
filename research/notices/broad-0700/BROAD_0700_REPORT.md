# Broad Corpus Tail Audit (`index-0700`–`index-0725`)

Check date: `2026-12-28`
Query: `(asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma*) AND FIRST_IDATE:[1000-01-01 TO 2026-12-28]`
Source tail shards: `data/broad/index-0700.csv` + `repeats-0700.csv` and `data/broad/index-0725.csv` + `repeats-0725.csv` (**`33,102`** combined tail rows).
Dynamic cumulative reconciliation across all **`30`** `data/broad/index-*.csv` and **`30`** `repeats-*.csv` files vs `data/broad/summary.json`: **`unique_records = 733,039 / 733,039`**, **`repeated_rows = 63 / 63`**, **`counts.notices = 2,768 / 2,768`**, **`last_total = 733,097`**, **`cursor_exhausted = true`**.

---

## 1. Tail Closure & Screening Summary

| Shard | Index Rows | Repeat Rows | Combined | `notice == 1` | SHA-256 (first 12) |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/broad/index-0700.csv` | `24,997` | `3` | `25,000` | `64` | `adc75f31688c` |
| `data/broad/index-0725.csv` | `8,102` | `0` | `8,102` | `0` | `77e7688e044a` |
| **Total (tail)** | **`33,099`** | **`3`** | **`33,102`** | **`64`** | Exact closure (`overlap=0`, `missing=0`, `extra=0`) |

- **Already covered (`3`):** `MED:29011140` / `PMC5232010` (`master_direct:IDX-645`), `MED:29012876` / `PMC5169755` (`master_direct:IDX-644`), and `PMC2450018` (`prior_direct_all:data/direct/index-0200.csv`). `0` `clinical_correction_trials` matches. Recorded in [`broad_0700_already_covered.csv`](broad_0700_already_covered.csv).
- **Truly new audited (`61`):** `MED = 16`, `PMC = 45` (`1871–2010`). Recorded in [`broad_0700_dispositions.csv`](broad_0700_dispositions.csv) (`31` schema columns + `audit_part`), [`broad_0700_genuine_missed.csv`](broad_0700_genuine_missed.csv) (`6` rows), and [`broad_0700_substantive_errata_and_asthma.csv`](broad_0700_substantive_errata_and_asthma.csv) (`1` row).
- **Clinical trial correction cross-check:** `0` additional `CT-###` duplicates among the `61` new records.

---

## 2. Classification Breakdown (`61` Truly New Records)

| Dimension | Category | Count |
| --- | --- | ---: |
| `disposition_group` | `unknown_or_access_limited` | **45** |
| | `false_positive_notice_flag` | **10** |
| | `genuine_previously_missed_action` | **6** |
| `notice_subtype` | `unknown_erratum_or_notice` | **45** |
| | `not_a_notice` | **10** |
| | `retraction` | **3** |
| | `minor_erratum` | **2** |
| | `substantive_erratum` | **1** |
| `asthma_relevance` | `unknown_or_unverified` | **32** |
| | `non_asthma_broad_hit` | **14** |
| | `adjacent_respiratory_or_allergy` | **7** |
| | `direct_asthma` | **6** |
| | `incidental_mention` | **2** |
| `asthma_in_outcome_definition` | `unknown_fulltext_unavailable` | **46** |
| | `no_non_asthma_outcome` | **14** |
| | `yes_secondary_or_other_outcome` | **1** |
| `error_pertains_to_asthma` | `unknown_unrecovered` | **45** |
| | `not_applicable_non_notice` | **10** |
| | `no_non_asthma_error` | **5** |
| | `yes_asthma_primary_or_dose` | **1** |
| `erratum_error_category` | `not_applicable_retraction_eoc_or_non_notice` | **58** |
| | `minor_typo_or_author_metadata` | **2** |
| | `dose_reporting_error` | **1** |
| `access_status_detail` | `xml_body_absent_pdf_unchecked_or_unavailable` | **50** |
| | `recovered_pmc_xml` | **11** |

- **`explicit_primary_endpoint_error = 0`**, **`verified_paywall_subscription_required = 0`**.
- **Harmonized withdrawn-abstract convention:** All `28` *Critical Care* `"Abstract withdrawn"` conference stubs (`10` in Part 2 + `18` in Part 3) are harmonized to the `broad-0600` convention: `unknown_or_access_limited` / `unknown_erratum_or_notice` / `published_abstract_withdrawn_stub` / `xml_body_absent_pdf_unchecked_or_unavailable`.

---

## 3. Notable Findings & Unchecked-PDF `direct_asthma` Targets

- **Historical substantive erratum (`1` row, strictly archival — no dosing guidance):**
  - **`B700-P1-008`** (`MED:36021070`, `PMC8893545`, *The Georgia Medical Companion* **1871**; `direct_asthma`, `substantive_erratum`, `dose_reporting_error`, `yes_asthma_primary_or_dose`): historical errata correcting printed p. 18 units for a 19th-century compound (`Ext. Stillingia comp`: `1 oz` vs `1 drachm`; `Pottas. iodidi`: `2.5 drachms` vs `1.5 oz`).
- **Minor historical errata (`2` rows, `incidental_mention`):** `B700-P1-006` (`MED:28999987` / `PMC5136893`, *Ind Med Gaz* 1892: `"(a) malarial"` → `"(a) malarial asthma"`) and `B700-P1-009` (`MED:37825068` / `PMC10059115`, *Indep Pract* 1881: compositor typo `"asthma"` → `"asthenia"`).
- **Retractions (`3` rows, `0` `direct_asthma`):** `B700-P1-005` (`MED:2504375`, *BMJ* 1989 → `MED:26514599`), `B700-P1-012` (`MED:7007439`, *JCI* 1981 → `MED:3914486`), and `B700-P1-013` (`MED:8207722`, *J R Soc Med* 1994 → `MED:9303950`).
- **Unchecked-PDF `direct_asthma` historical notices (`5` rows, all `BMJ` `1926–1961`, `xml_body_absent_pdf_unchecked_or_unavailable`):**
  - `B700-P2-004` (`PMC1953267`, *BMJ* 1961) → `PMC1952806` (*Treatment of Chronic Asthma with Prednisolone and the Newer Steroids*)
  - `B700-P2-005` (`PMC2027779`, *BMJ* 1958) → `PMC2027727` (*Insurance Aspects of Bronchitis and Asthma*)
  - `B700-P2-007` (`PMC2062248`, *BMJ* 1955) → `PMC2061959` (*Treatment of Severe Asthma*)
  - `B700-P2-008` (`PMC2079071`, *BMJ* 1954) → `PMC2078930` (*Asthma Induced by Antihistamines*)
  - `B700-P2-010` (`PMC2523010`, *BMJ* 1926) → `PMC2524244` (*Method of Treating Asthma by Radiation*)

---

## 4. Reproducibility & Scripts

- Tail screen & dynamic cumulative reconciliation (`OFFLINE-REPRODUCIBLE`): [`scripts/screen_broad_0700.py`](scripts/screen_broad_0700.py) → [`broad_0700_already_covered.csv`](broad_0700_already_covered.csv).
- Audit scripts (`OFFLINE-REPRODUCIBLE` from cached metadata): [`scripts/audit_broad_0700_p1.py`](scripts/audit_broad_0700_p1.py), [`scripts/audit_broad_0700_p2.py`](scripts/audit_broad_0700_p2.py), [`scripts/audit_broad_0700_p3.py`](scripts/audit_broad_0700_p3.py).
- Validation & merge (`OFFLINE-REPRODUCIBLE`): [`scripts/merge_and_verify_broad_0700.py`](scripts/merge_and_verify_broad_0700.py).
