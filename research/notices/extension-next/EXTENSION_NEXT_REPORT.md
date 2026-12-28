# Journal notices in the last two direct batches and broad batches 0200 and 0225

Check date: `2026-12-28`

> **Coverage on the review date**
> - **`data/direct`:** **`cursor_exhausted = true`** (`223,698 / 223,698` records indexed through `index-0200.csv`; no further `direct` shards remain).
> - **`data/broad`:** **`next_broad_from = 0250`** (complete through `index-0225.csv` at `249,989 / 733,096` records; incomplete `index-0250+` shards deferred via `--broad-complete-only`).

Repeatable screening command (run from repository root):
```bash
python3 research/notices/extension-next/scripts/incremental_next_screen.py \
  --direct-from 0175 --direct-to 0200 \
  --broad-from 0200 --broad-to 0225
```
Manifest: [`extension_next_manifest.json`](extension_next_manifest.json)
Already-covered table: [`extension_next_already_covered.csv`](extension_next_already_covered.csv) (`113` rows)
Merged truly new dispositions: [`extension_next_dispositions.csv`](extension_next_dispositions.csv) (`280` rows, 29 columns)
Previously unlisted actions: [`extension_next_genuine_missed.csv`](extension_next_genuine_missed.csv) (`197` rows, 29 columns)
Validation & merge script: [`scripts/merge_and_verify_extension_next.py`](scripts/merge_and_verify_extension_next.py)

---

## 1. Exact 4-Shard Cutoff, SHA-256 Manifest, & Set Closure

| Shard Path | Data Rows | `notice==1` Rows | SHA-256 (first 12 hex) | Status |
| --- | ---: | ---: | --- | --- |
| `data/direct/index-0175.csv` | 25,000 | 46 | `259bee1c8af2` | Complete |
| `data/direct/index-0200.csv` | 23,698 | 35 | `097d34533387` | Final shard (`cursor_exhausted=true`) |
| `data/broad/index-0200.csv` | 25,000 | 152 | `e2a5f4f21b71` | Complete |
| `data/broad/index-0225.csv` | 25,000 | 160 | `faae0b7cac03` | Complete (next: `0250`) |

- **Exact set closure:** On-disk 4-shard unique `notice==1` keys = **`393`** (`81` direct + `312` broad) = **`113` already covered** (`master_direct`=93, `phase3_frozen`=13, `phase4_extension`=4, `master_linked`=3) + **`280` truly new** (`direct_0175`=38, `direct_0200`=30, `broad_0200_p1`=50, `broad_0200_p2`=49, `broad_0225_p1`=57, `broad_0225_p2`=56). **`MISSING = 0`**, **`EXTRA = 0`**, **`0` duplicates**, **`0` overlap** between covered and truly new.

---

## 2. Disposition & Consequential Error Summary (`n = 280` Truly New)

| Disposition Group | `direct_0175` (`38`) | `direct_0200` (`30`) | `broad_0200_p1` (`50`) | `broad_0200_p2` (`49`) | `broad_0225_p1` (`57`) | `broad_0225_p2` (`56`) | Total (`280`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `genuine_previously_missed_action` | 2 | 21 | 43 | 40 | 48 | 43 | **197** |
| `false_positive_notice_flag` | 16 | 9 | 0 | 8 | 3 | 13 | **49** |
| `unknown_or_access_limited` | 20 | 0 | 6 | 0 | 6 | 0 | **32** |
| `linked_or_duplicate_of_covered` | 0 | 0 | 1 | 1 | 0 | 0 | **2** |

**`data/direct` findings (`index-0175` + `index-0200`, 1929–1997):** No additional retractions, expressions of concern or modern substantive corrections were confirmed in the final two `direct` shards. All `21` genuine `direct_0200` rows are pre-digital/scanned-PDF historical corrections (`1929–1985`: `3` `MED` correction letters in *NEJM* 1984 `MED:6482928`, *CMAJ* 1984 `MED:6704858`, *Pediatrics* 1982 `MED:7079028`, plus `18` front-only PMC scans in *BMJ*, *Thorax*, and *Br J Ind Med*).

### Previously unlisted actions (`n = 197`) by Subtype & Relevance
- **Subtype:** `retraction` = **109**, `substantive_erratum` = **32**, `minor_erratum` = **29**, `unknown_erratum_or_notice` = **21**, `retraction_notice` = **3**, `preprint_withdrawal_or_notice` = **3**.
- **Asthma relevance:** `adjacent_respiratory_or_allergy` = **72**, `incidental_mention` = **64**, `non_asthma_broad_hit` = **38**, `direct_asthma` = **23** (`21` pre-digital `direct_0200` corrections and two abstract corrections discussed below).
- **Dose or outcome screening flags (`n = 197`):** `both_dose_and_outcome_error` = **1**, `primary_outcome_error` = **5**, `other_substantive_data_or_figure` = **26**, `none_or_minor` = **29**, `not_applicable_or_unknown` = **136** (`dose_reporting_error` alone = **0**).

---

## 3. Corrections involving a dose, plot or outcome (`n = 6`)

| ID | Record / PMC | Journal (Year) | Relevance | Flag | Verified Change |
| --- | --- | --- | --- | --- | --- |
| `EXTNB225P1-012` | `MED:31179515` / `PMC6824391` | *Adv Ther* (2019) | `direct_asthma` | `primary_outcome_error` | [ACT means](https://pmc.ncbi.nlm.nih.gov/articles/PMC6824391/) changed from 19.0 and 20.8 to 18.9 and 20.7. The difference remains 1.8 points. |
| `EXTNB225P1-014` | `MED:31447552` / `PMC6684550` | *Int J Chron Obstruct Pulmon Dis* (2019) | `adjacent_respiratory_or_allergy` | `both_dose_and_outcome_error` | Figure 2 markers misplaced for **moderate/severe exacerbation IRR** and **average daily SABA dose OR**. |
| `EXTNB225P1-034` | `MED:34017171` / `PMC8131003` | *Int J Chron Obstruct Pulmon Dis* (2021) | `adjacent_respiratory_or_allergy` | `primary_outcome_error` | Glycopyrrolate COPD trial: Figure 4B wrongly showed `EXACT-RS` responder ORs as `p<0.05` in both sexes (significant only in males). |
| `EXTN-B2-031` | `MED:38392037` / `PMC10870836` | *Adv Respir Med* (2024) | `adjacent_respiratory_or_allergy` | `primary_outcome_error` | Control and experimental group data swapped for Suntanto et al. 2019 in Figure 3 (6MWT meta-analysis forest plot). |
| `EXTN-B200P1-004` | `MED:31382935` / `PMC6683520` | *BMC Public Health* (2019) | `direct_asthma` | `primary_outcome_error` | [Coal stove correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC6683520/). The summer interval now excludes 1. |
| `EXTN-B2-009` | `MED:35855285` / `PMC9284413` | *J Bone Joint Infect* (2022) | `incidental_mention` | `primary_outcome_error` | Replaces Tables 2–4 with corrected incidence, annual trends, perioperative outcomes, and risk factors. |

These flags describe the field corrected. They do not establish that the endpoint was prespecified as primary, the conclusions changed, or the investigators acted deliberately. Most flagged records in this broad search are outside asthma. A historical correction can be identifiable even when its content is unavailable. Access labels reflect the routes attempted, and a failed request alone cannot establish a paywall.

### Coal stove exposure and the wrong row

In [the archived article](https://pmc-oa-opendata.s3.amazonaws.com/PMC6558730.1/PMC6558730.1.xml), both original abstract estimates for coal stoves match the body mass index row of Table 3, including all four interval limits rounded to two decimals. The [journal correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC6683520/) agrees with the stove row. The outcome combines asthma-like symptoms and asthma in adults.

| Season | Original abstract and BMI row | Corrected abstract and stove row |
|---|---|---|
| Winter | 1.73 (1.11–2.69) | 1.84 (1.20–2.81) |
| Summer | 1.30 (0.79–2.14) | 2.32 (1.35–3.98) |

These are adjusted odds ratios with 95% confidence intervals. The original summer interval includes 1 and the corrected interval excludes it. The table already contained the corrected association. This observational study does not establish causation or a difference between seasons.

A separate issue remains in the archived table. Summer smoking status has a star beside p = 0.065 despite the legend defining a star as p < 0.05. The interval 0.973–2.457 includes 1. This is consistent with a misplaced symbol.

### Other records
- **`EXTNB225P1-026` (`MED:33568528` / `PMC9489201`, *Eur Respir Rev* 2021):** Erratum explicitly alerting readers that included ref `#58` (*Aboumatar et al.*) in a COPD pulmonary rehab network meta-analysis was **retracted**.
- **`EXTN-B200P1-020` (`PMC7882784`, *ERJ Open Res* 2021):** Benralizumab EGPA/mOCS-sparing study Figure 1c vertical-axis label corrected (ACQ score; classified `other_substantive_data_or_figure`).
- **`EXTN-B225P2-056` (`PPR387041`) & `EXTN-B2-048` (`PPR255571`, targeted lung denervation safety):** Withdrawn preprints confirmed via Crossref/Research Square.
- **Mislinked historical *BMJ* PMC stubs:** `PMC1505204`→`PMC1503842`, `PMC1507390`→`PMC1507543`, and `PMC1507680`→`PMC1507372` carry unrelated adjacent `related-article` tags.

---

## 4. Reproducible Scripts

- [`scripts/incremental_next_screen.py`](scripts/incremental_next_screen.py) — repeatable checkpoint screener (`--broad-complete-only` default enabled)
- [`scripts/merge_and_verify_extension_next.py`](scripts/merge_and_verify_extension_next.py) — schema, length, taxonomy, closure validator & merger

The six `ext_next_*.csv` files preserve the record-level assessments and source locators. Run `python3 research/notices/extension-next/scripts/merge_and_verify_extension_next.py --merge` from the repository root to verify them and rebuild the merged tables. This checks the inventory and classifications, without fetching source documents. For a new screening run, add `--out-dir scratch/comparison` to the first command to keep the frozen manifest intact. The latest feed totals may have changed.
