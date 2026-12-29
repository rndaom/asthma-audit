# Broad Full-Text Numerical Audit Review (Rows `50001..55000`: `43` Articles, `137` Items)

Check date: `2026-12-28`
Input: 1-based data rows `50001..55000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **43** unique flagged documents and **137** exact candidates (**124** `flags` + **13** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**137** rows, `BREV50000-001`..`BREV50000-137`, exact **25** columns matching `review-2500`–`broad-review-45000`; `43/43` S3 OA `.1` XMLs `sha256_verified = true`, plus `PMC9908512.2.xml`; exact `137/137` closure; zero patient-identifying data).

## 1. Verdict Summary (`137` Items across `43` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **71** | `56` `adjacent_respiratory_or_allergy`, `11` `non_asthma_broad`, `4` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **44** | `20` `incidental_mention`, `13` `non_asthma_broad`, `11` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **22** | `11` `non_asthma_broad`, `10` `adjacent_respiratory_or_allergy`, `1` `incidental_mention` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **137** | Exact `137 / 137` closure (`124` `flags` + `13` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `137 / 137` exact closure):**
- `tier1_title_abstract_keyword_table`: **`30`** (`21.9%`)
- `tier2_body_high_signal`: **`37`** (`27.0%`)
- `tier3_incidental_or_reference_only`: **`70`** (`51.1%`)

**Cumulative `broad` context (`1..55,000`):** Across all `55,000` screened broad records (`562` flagged articles, `2,207` items; `T1 = 988`, `T2 = 633`, `T3 = 586`; `discrepancy = 1,139`, `explanation = 337`, `parser = 724`, `unresolved = 7`; `433` articles with confirmed discrepancies), **`3 / 562` (`0.53%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`43 / 43` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`0/43` mention asthma in title or abstract), `25` `adjacent_respiratory_or_allergy`, `13` `non_asthma_broad`, `5` `incidental_mention`. **31 / 43** documents carry at least one `confirmed_numerical_or_table_error` (`19` `adjacent_respiratory_or_allergy`, `9` `non_asthma_broad`, `3` `incidental_mention`).
- `affects_conclusion`: **`yes_secondary_claim = 3`** (`BREV50000-049, 051, 053`, `PMC12189655.1`, upgraded during verification), `no = 130`, plus `4` qualified `no_*` labels (`no_leading_digit_typo_p`, `no_denominator_typo`, `no_descriptive_table_1_only`, `no_dropped_leading_digit_se`).
- **PMC version inventory & notices (`43 / 43`):** **42 / 43** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **1 / 43** (`PMC9908512`) has `versions = 1|2` (`current = 2`); all `6` flagged `t_pairs` persist unchanged in `PMC9908512.2.xml`. **1 / 43** is **retracted** in PubMed/Crossref (`PMC9586794.1`: `RetractionIn PMID:37387743`, Crossref `retraction:10.1155/2023/9809615`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC12189655.1`** (`13` confirmed + `3` benign, **`yes_secondary_claim = 3`**, `adjacent_respiratory_or_allergy`, *Biomedicines* 2025): Table 4 reports multiple `B`/`OR`/`CI`/`z`/`p` conflicts in an ANCA-associated vasculitis cohort. Three mortality predictors explicitly cited as significant in the Abstract and Results cross `0.05` when recomputed from printed `z` and `B/SE`: `CRP` (`z = 1.40, b/SE = 1.29` → `p = 0.162 / 0.199` vs printed `p = 0.003`, `BREV50000-049`), `Creatinine` (`z = 1.75, b/SE = 1.74` → `p = 0.080 / 0.082` vs `p = 0.028`, `BREV50000-051`), and `Albumin` (`z = -0.79` → `p = 0.430` vs `p = 0.046`, `OR = 0.237` vs `exp(-0.64) = 0.527`, `BREV50000-053`). Primary `Conclusions` emphasize pulmonary and renal involvement, which remain statistically significant (`z = 3.07, p = 0.002`; `z = 2.99, p = 0.003`), although printed pulmonary `OR = 3.82` and `3.21` underestimate `exp(1.918) = 6.807` and `exp(2.220) = 9.207` (both matching their CIs). Other errors include `ESR` copying `B = 0.010` into `OR`, `Age` `OR = 0.540 [0.60–2.42]` duplicating row 11 `B/SE/z`, and dropped minus signs on `B`.
- **`PMC9586794.1`** (`5` confirmed, **RETRACTED `PMID:37387743`**, `non_asthma_broad`, *Disease Markers* 2022): Table 3 prints `t`-statistics (`6.602`, `11.001`, `27.054`) in the `P value` row; Tables 1–2 print `t = 0.353, p = 0.721` vs `0.724` and `t = 0.21, p = 0.82` vs `0.834`.
- **`PMC12255256.1`** (`8` confirmed + `1` benign, `adjacent_respiratory_or_allergy`, *Int J COPD* 2025): All `8` flagged Table 2 percentages (`7/42 [8.2%]`, `11/43 [12.9%]`, `9/42 [10.6%]`, `8/43 [9.4%]`, `4/42 [4.7%]`, `14/43 [16.5%]`, `10/42 [11.8%]`, `28/43 [32.9%]`) divide by total cohort `N = 85` instead of subgroup `n = 42`/`43`, halving reported symptom rates.
- **`PMC9908512.1/.2`** (`6` confirmed `t_pairs`, `adjacent_respiratory_or_allergy`): All `6` Table 3 `p`-values fall `0.010..0.015` below the two-sided normal bound (e.g., `t = -0.07, p = .93` vs `0.944`; `t = 0.17, p = .85` vs `0.865`), verified unchanged in `PMC9908512.2.xml`.
- **Additional standout confirmed findings:** `PMC13546326.1` (`4`: `OR = 3.25 [3.99–4.21]`, `7.20 [7.214–7.26]`, `4.26 [4.00–3.6]`, `3.77 [11.18–21.15]`), `PMC8477516.1` (`3` + `1` benign: `118/430 [17.5%]` vs `27.4%`, `325/446 [73.0%]`, `160/446 [36.0%]`), `PMC12685985.1` (`3`: dropped zero in `B = 0.810` vs `ln(1.085) = 0.0816`; transposed `aOR = 1.104` vs `exp(0.014) = 1.014`), `PMC13166559.1` (`3` + `10` benign: `758/2948 [27.0%]`, `195/2948 [6.0%]`, `4/3504 [0.2%]`), `PMC13503084.1` (`2`: row label `n = 32` while denominators print `34` and `10`), `PMC11402483.1` (`2`: `399/450 [97.11%]`, `51/450 [2.89%]`), `PMC11368859.1` (`2` + `1` benign), `PMC12513587.1` (`P = 1.113`, leading `'1'` typo for `p = 0.1133`), `PMC10695596.1` (dropped leading `'1'` on `SE = 0.168` vs `1.168`), `PMC10946361.1` (`0.38 [1.57 to 0.92]`, 10× shift on `0.157`), `PMC10236572.1` (`B = 0.017, OR = 10.2 [0.98–1.06]`, 10× shift of `1.02`), `PMC13608610.1` (`11/18 [39.3%]` matching `11/28`), `PMC13144232.1` (`26/35 [54.3%]`), `PMC10898603.1`, `PMC13380351.1`, `PMC13074016.1`, `PMC13112145.1`, `PMC10807137.1`, `PMC13207868.1`, `PMC11742486.1`, `PMC10148224.1`, and `PMC11752424.1`.
- **Parser false positives (`44`):** `PMC11821895.1` (`20`: row label `"P"` denotes polarizability), `PMC12568423.1` (`7`: standardized `β` vs unstandardized `B`), `PMC11991831.1` (`5`) and `PMC13559294.1` (`2`) where `"Z"` mislabels Wald `χ²`, `PMC9961727.1` (`4`: AIC in `p`-value column), `PMC13360448.1` (`3`: `M/F` binary splits), and `PMC13337780.1` (`3`: `M/F` splits).
- **Benign (`22`):** `PMC13166559.1` (`10`: integer rounding formatted `.0`), `PMC12189655.1` (`3`), `PMC12709508.1` (`2`: 1-sided paired `t`), and `7` single-item cases (`PMC12255256`, `PMC8477516`, `PMC11545337`, `PMC11368859`, `PMC13480052`, `PMC7601753`, `PMC12694147`).
