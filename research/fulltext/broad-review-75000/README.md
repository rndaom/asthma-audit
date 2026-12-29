# Broad Full-Text Numerical Audit Review (Rows `75001..80000`: `72` Articles, `224` Items)

Check date: `2026-12-28`
Input: 1-based data rows `75001..80000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **72** unique flagged documents and **224** exact candidates (**220** `flags` + **4** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**224** rows, `BREV75000-001`..`BREV75000-224`, exact **25** columns matching `review-2500`–`broad-review-70000`; `72/72` S3 OA `.1` XMLs `sha256_verified = true`; exact `224/224` closure; zero patient-identifying data).

## 1. Verdict Summary (`224` Items across `72` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **149** | `80` `non_asthma_broad`, `46` `adjacent_respiratory_or_allergy`, `23` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **40** | `24` `non_asthma_broad`, `16` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **35** | `24` `adjacent_respiratory_or_allergy`, `9` `non_asthma_broad`, `2` `incidental_mention` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **224** | Exact `224 / 224` closure (`220` `flags` + `4` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `224 / 224` exact closure):**
- `tier1_title_abstract_keyword_table`: **`72`** (`32.1%`)
- `tier2_body_high_signal`: **`37`** (`16.5%`)
- `tier3_incidental_or_reference_only`: **`115`** (`51.3%`)

**Cumulative `broad` context (`1..80,000`):** Across all `80,000` screened broad records (`883` flagged articles, `3,182` items; `T1 = 1,301`, `T2 = 887`, `T3 = 994`; `discrepancy = 1,793`, `explanation = 466`, `parser = 916`, `unresolved = 7`; `695` articles with confirmed discrepancies), **`3 / 883` (`0.34%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`72 / 72` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`0/72` mention asthma in title or abstract), `34` `adjacent_respiratory_or_allergy`, `25` `non_asthma_broad`, `13` `incidental_mention`. **59 / 72** documents carry at least one `confirmed_numerical_or_table_error` (`28` `adjacent_respiratory_or_allergy`, `19` `non_asthma_broad`, `12` `incidental_mention`). All **224 / 224** rows are rated `affects_conclusion = no` (`201` exact `no` plus `23` qualified `no_*` labels).
- **PMC version inventory & notices (`72 / 72`):** All **72 / 72** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **2 / 72** are **RETRACTED** in PubMed/Crossref: **`PMC9481346.1`** (`RetractionIn PMID:37476464`, `doi:10.1155/2023/9831439`, Crossref RW `49565`, `2023-07-12`) and **`PMC11187847.1`** (`RetractionIn PMID:40542528`, `doi:10.1111/srt.70198`, Crossref RW `70047`, `2025-06-20`). **3 / 72** carry published errata that address other content rather than the flagged cells: **`PMC12542831.1`** (`ErratumIn PMID:41480541` / `PMC12754798`), **`PMC10668422.1`** (`ErratumIn PMID:38082392` / `PMC10712078`), and **`PMC11889032.1`** (`ErratumIn PMID:43084142` / `PMC13809278`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC12995653.1`** (`22` confirmed + `1` benign, `non_asthma_broad`): Table 6 prints denominators `/223`, `/86`, and `/137` per header, while `22` percentages match unstated smaller denominators (`219..222`, `85`, `133..136`, up to `+1.69 pp`). Table 2 row 12 (`154/229 = 67.249%` → `67.3%`) is benign 2-step double rounding.
- **`PMC12931109.1`** (`17 / 17` confirmed, `non_asthma_broad`): Table III 1-year mortality (`69/689`, `19/181`, `17/186`, `33/322`) reports ~10% ratios as `14%`, `14%`, `12%`, `14%` (implied ~28% undisclosed follow-up loss), alongside `13` other Table I–III `n/N` vs `%` mismatches.
- **`PMC11187847.1`** (`8 / 8` confirmed, **RETRACTED `PMID:40542528`**, `non_asthma_broad`): All `8` flagged rows show `OR` lying `0.0010..0.0018` below `exp(Beta)` (exceeding 3-dp rounding tolerance for `Beta`, e.g., `exp(-0.040) = 0.9608` vs `0.959`, `exp(-0.034) = 0.9666` vs `0.965`).
- **`PMC9481346.1`** (`2 / 2` confirmed, **RETRACTED `PMID:37476464`**, `adjacent_respiratory_or_allergy`): Table 2 prints impossible `P = 3.34` in both merged columns.
- **`PMC11059942.1`** (`6 / 6` confirmed, `adjacent_respiratory_or_allergy`): Table 3 includes `2` dropped minus signs on `Beta`, a transposition in `Chronic illness*` (`Beta = 1.171` vs `ln(5.57) = 1.717`, yielding `Wald p = 0.094` vs printed `.01`), and `2` minor `exp(Beta)` mismatches.
- **`PMC12662323.1`** (`5 / 5` confirmed, `non_asthma_broad`): Five Table 8 rows drop decimal points in HRs/lower CIs (`2614`, `6742`, `1284`, `7594`, `1357`, `1126`, `1801`); restoring decimals aligns every geometric mean with the HR within `0.002`.
- **`PMC12208131.1`** (`5 / 5` confirmed, `adjacent_respiratory_or_allergy`) and **`PMC13002352.1`** (`5 / 5` confirmed, `incidental_mention`): In `PMC12208131.1`, `exp(β)` disagrees with `OR` on all `5` rows (`Brainstem Injury exp(1.145) = 3.142` vs `1.745`; `SA exp(1.569) = 4.802` vs `4.369`). In `PMC13002352.1`, Table 3 `Grade 2` (`28/84`) duplicates `Grade 3`'s `28.6%` (`33.3%`).
- **`PMC12542831.1`** (`4 / 4` confirmed, `ErratumIn PMID:41480541` on other text, `adjacent_respiratory_or_allergy`): `OR` matches CI geometric mean rather than `exp(β)` on all `4` Table 5 rows.
- **`PMC12256096.1`** (`4 / 4` confirmed, `non_asthma_broad`): Table 3 ultrasound sub-rows sum to `42` (not `43`) and X-ray sub-rows sum to `22` (not `21`; `6/21` prints `22.73%` matching `5/22`).
- **`PMC10215319.1`** (`4` confirmed + `6` benign, `adjacent_respiratory_or_allergy`): Four `z` vs `b/SE` mismatches (`z = 10.664` vs `11.833`) alongside `6` omitted `<` signs on `0.001`.
- **`PMC12290435.1`** (`4 / 4` confirmed, `non_asthma_broad`): Income rows show `B/SE != t` and CI midpoint `!= B` (`0.052/0.029 = 1.79` vs `t = 1.16`).
- **Additional standout confirmed findings:** `PMC11937062.1` (`3` + `1` benign: `18/1740 [10.3%]` vs `1.03%`, `9/248 [0.40%]` vs `3.63%`), `PMC11725470.1` (`26/300 [86.7%]` vs `8.67%`), `PMC11312696.1` (`2/83 [24%]` vs `2.4%`), `PMC12923900.1` (`2`: 10× shifts `74.07%` and `37.04%`), `PMC12400440.1` (right-shifted columns `P = 1, OR = 0.066, LCL = 1.014, UCL = 0.999`), `PMC11059402.1` (`P = 7.019`), `PMC12631180.1` (`2`: `p = 1.002, 1.333`), `PMC10485696.1` (`2`: `0.6600 [0.6600–0.4772]`, `0.7054 [0.7084–0.5408]`), `PMC12537262.1` (`OR = 1.0164` vs `1.1642`), `PMC11205505.1` (`024–2.99`), `PMC10913796.1` (`150/1 [14.9%]`), `PMC12560254.1` (`2` confirmed + `6` parser FPs), `PMC10668422.1` (`ErratumIn` on author order; `OR = 2.466` vs `exp(0.4514) = 1.571`), `PMC12894270.1` (`PaO2 t = 1.049, p = 0.148` unstated 1-sided tail beside garbled `PaCO2 t = 2.151, p = 0.89`), `PMC11274230.1` (`SE = -0.967`), and `PMC13157738.1` (`4` confirmed + `6` benign).
- **Parser false positives (`40`):** `PMC9612535.1` (`15`: row `"P"` denotes pneumonia class), `PMC11365440.1` (`9`: OPLS-DA/PCA loadings in `"p"` column), `PMC12380989.1` (`6`: remission/baseline `%`), `PMC12560254.1` (`6`: standardized `β` vs unstandardized `B` CI), `PMC12778124.1` (`2`: phosphorus `"P"` Boruta Z-scores), `PMC12557646.1` (`1`: cutoff `1.75` in `"P"` column), and `PMC11402670.1` (`1`: ratio printed as `%`).
- **Benign (`35`):** `PMC13157738.1` (`6`), `PMC10215319.1` (`6`), `PMC13159948.1` (`5`: 2-dp floor truncation of `exp(beta)`), `PMC11581261.1` (`3`), `PMC12167633.1` (`3`: delta-method `SE_OR`), `PMC13024646.1` (`2`), `PMC11229573.1` (`2`), and `8` single-item cases (including `PMC11889032.1` `ErratumIn PMID:43084142` on other rows).
