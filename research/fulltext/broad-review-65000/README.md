# Broad Full-Text Numerical Audit Review (Rows `65001..70000`: `66` Articles, `221` Items)

Check date: `2026-12-28`
Input: 1-based data rows `65001..70000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **66** unique flagged documents and **221** exact candidates (**208** `flags` + **13** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**221** rows, `BREV65000-001`..`BREV65000-221`, exact **25** columns matching `review-2500`–`broad-review-60000`; `66/66` S3 OA `.1` XMLs `sha256_verified = true`, plus `.2.xml` for `PMC9242042` and `PMC9568279`; exact `221/221` closure; zero patient-identifying data).

## 1. Verdict Summary (`221` Items across `66` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **131** | `78` `adjacent_respiratory_or_allergy`, `37` `non_asthma_broad`, `16` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **61** | `36` `non_asthma_broad`, `25` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **29** | `15` `adjacent_respiratory_or_allergy`, `12` `incidental_mention`, `2` `non_asthma_broad` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **221** | Exact `221 / 221` closure (`208` `flags` + `13` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `221 / 221` exact closure):**
- `tier1_title_abstract_keyword_table`: **`80`** (`36.2%`)
- `tier2_body_high_signal`: **`57`** (`25.8%`)
- `tier3_incidental_or_reference_only`: **`84`** (`38.0%`)

**Cumulative `broad` context (`1..70,000`):** Across all `70,000` screened broad records (`750` flagged articles, `2,813` items; `T1 = 1,193`, `T2 = 787`, `T3 = 833`; `discrepancy = 1,545`, `explanation = 421`, `parser = 840`, `unresolved = 7`; `585` articles with confirmed discrepancies), **`3 / 750` (`0.40%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`66 / 66` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`0/66` mention asthma in title or abstract), `35` `adjacent_respiratory_or_allergy`, `22` `non_asthma_broad`, `9` `incidental_mention`. **51 / 66** documents carry at least one `confirmed_numerical_or_table_error` (`27` `adjacent_respiratory_or_allergy`, `19` `non_asthma_broad`, `5` `incidental_mention`). All **221 / 221** rows are rated `affects_conclusion = no` (`191` exact `no` plus `30` qualified `no_*` labels).
- **PMC version inventory & notices (`66 / 66`):** **64 / 66** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **2 / 66** have `versions = 1|2` (`current = 2`), and their flagged cells persist unchanged in `.2.xml`: **`PMC9242042.1/.2`** (`2/4 [40.00%]` vs `50.00%`; `43/108 [39.82%]` 2-dp ceiling rounding) and **`PMC9568279.1/.2`** (`Age 0.068 [0.308, 0.403]`; `Gender 0.205 [0.353, 1.863]`). **2 / 66** carry PubMed/Crossref notices: **`PMC9064536.1`** is **RETRACTED** (`RetractionIn PMID:38125181`, `doi:10.1155/2023/9898404`) and **`PMC12343649.1`** has a published erratum (`ErratumIn PMID:41211389`, `doi:10.3389/fpubh.2025.1709022`, Crossref `2025-10-23`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC13488620.1`** (`13 / 13` confirmed, `adjacent_respiratory_or_allergy`, *Advances in Rheumatology* 2025): Twelve Table 4 cells compute `%` using group header `N = 43` or `34` instead of printed non-missing denominators (e.g., `10/35 [23.3%]`, `7/32 [20.6%]`, `12/34 [27.9%]`), and `BREV65000-209` prints `32/32 (37.5%)` (numerator typo for `12/32 = 37.5%`).
- **`PMC10364255.1`** (`9 / 9` confirmed, `incidental_mention`, *Pakistan Journal of Medical Sciences* 2023): Tables 3–4 row labeled `"r"` prints values `2.03..5.41` (`|r| > 1`, `p = 0.00`), consistent with mislabeled `t`/`F` statistics.
- **`PMC12482364.1`** (`8 / 8` confirmed, `adjacent_respiratory_or_allergy`, *BMC Medicine* 2025): Table 1 prints `144/144 (0.0%)` (typo for `100.0%`), and `7` Table 3 cells print denominators `/144, /980, /215, /1438` while percentages match smaller unstated denominators.
- **`PMC9566771.1`** (`7 / 7` confirmed, `adjacent_respiratory_or_allergy`): Tables 4–5 show row-shifted CIs, dropped minus sign (`1.117 [-1.729, -0.504]`), and dropped decimal (`−098 [-1.026, 0.831]`), including CIs matching adjacent rows (`Comorbid illness`, `Dyspnea`).
- **`PMC12786716.1`** (`6` confirmed, `adjacent_respiratory_or_allergy`, *Journal of Clinical Medicine* 2025): Table 1 mismatches including `Surgery 140/476 (25.8%)` (repeating `CKD 123/476 [25.8%]` below; exact `29.4%`) and `Diabetes 38/249 (35.7%)` (exact `15.3%`).
- **`PMC10275370.1`** (`6` confirmed, `adjacent_respiratory_or_allergy`): `6/13 (35.3% vs 46.2%)`, `22/196 (5.5% = 22/397)`, `Asthma/COPD 4/14 (35.7%)`, `149/226 (66.0%)`, and `Z` mismatches.
- **`PMC13229114.1`** (`6` confirmed + `3` benign, `adjacent_respiratory_or_allergy`, *OFID* 2026): Four cells use group `N` rather than cell `n`, `2/86 (23.3% vs 2.33%)`, and `36/192 (18.9% vs 18.75%)`.
- **`PMC11580276.1`** (`5` confirmed, `adjacent_respiratory_or_allergy`): `Nasal prongs<6 L/min` copies `OR = 9.08 (5.44–15.14)` verbatim from the row below (`exp(1.38) = 3.975`), and `Intubation` prints `SE = 3.95` vs CI-implied `0.282`.
- **`PMC9064536.1`** (`1` confirmed + `5` benign, **RETRACTED `PMID:38125181`**, `adjacent_respiratory_or_allergy`): Five baseline `t_pairs` match 1-sided `t` `p`-values; `BREV65000-064` (`t = 0.965, p = 0.194`) matches neither 1-sided (`0.168`) nor 2-sided (`0.336`).
- **`PMC12343649.1`** (`2` confirmed, **`ErratumIn PMID:41211389`**, `non_asthma_broad`): Table 5 `65 y or more` prints `OR = 12.68 (1.71–4.20)` and `aOR = 12.63 (1.64–4.23)`, both outside their CIs.
- **`PMC9568279.1/.2`** (`2` confirmed, `1|2`, `adjacent_respiratory_or_allergy`): Table VI `Age` (`0.068 [0.308, 0.403]`) and `Gender` (`0.205 [0.353, 1.863]`) persist unchanged in `.2.xml`.
- **`PMC9242042.1/.2`** (`1` confirmed + `1` benign, `1|2`, `non_asthma_broad`, *Eur Heart J Open* 2022): `T5` `2/4 (40.00%)` vs `50.00%` persists unchanged in `.2.xml`.
- **Additional standout confirmed findings:** `PMC11238690.1` (`4`: `IL-12 exp(1.074) = 2.927` vs `OR = 0.384 [0.156–0.836]`), `PMC11537582.1` (`4`: `P value` row prints `6.207, 3.360, 2.022, 2.139`), `PMC9988919.1` (`4`: incl. dropped decimal `0640–1.176`), `PMC11093970.1` (`2`: decimal proportions formatted with `%`: `2/59 [0.03%]`, `4/110 [0.04%]`), `PMC12297696.1` (`3`: `7/66 [0.1]`, `12/66 [0.2]`), `PMC10889244.1` (`4`), `PMC10948598.1` (`3`), `PMC9774830.1` (`3`), `PMC12217629.1` (`2`), `PMC11597694.1` (`p = 9.920`), `PMC8057879.1` (`p = 1.327`), `PMC11026678.1` (`p = 1.492`), `PMC9149922.1` (`p = 1.137`), `PMC12958016.1` (`p = 1.03`), `PMC12170201.1`, `PMC11390829.1` (`1.891–0.963`), and `PMC12256153.1` (`BREV65000-144`: reversed `112.530–19.917`; `143` and `145` harmonized to parser FPs during verification because standardized `β` is paired with unstandardized `B` CIs).
- **Parser false positives (`61`):** `PMC11410288.1` (`29`: standardized `β` paired with unstandardized `B` `SE`/`t`), `PMC9024336.1` (`12`: row `"P"` denotes phosphorus intake), `PMC9691070.1` (`9`: binary splits), `PMC13314847.1` (`4`: combined `[a+b]/N`), `PMC11392767.1` (`2`), `PMC12256153.1` (`2`: standardized `β` vs unstandardized CI, harmonized during verification), `PMC12432807.1` (`1`: `"P"` = phosphorus), `PMC11365149.1` (`1`), and `PMC12431864.1` (`1`: `chi2(1)` in `t` row).
- **Benign (`29`):** `PMC12384361.1` (`6`: 1-sided `t`), `PMC9064536.1` (`5`: 1-sided `t`), `PMC13107392.1` (`4`: 2-step integer rounding), `PMC13229114.1` (`3`), `PMC13021756.1` (`3`), and `8` single-item cases.
