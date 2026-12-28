# Broad Full-Text Numerical Audit Review (Rows `30001..35000`: `54` Articles, `131` Items)

Check date: `2026-12-28`
Input: 1-based data rows `30001..35000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **54** unique flagged documents and **131** exact candidates (**114** `flags` + **17** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**131** rows, `BREV30000-001`..`BREV30000-131`, exact **25** columns matching `review-2500`–`broad-review-25000`; `54/54` S3 OA `.1` XMLs `sha256_verified = true`; exact `131/131` closure; zero patient-identifying data).

## 1. Verdict Summary (`131` Items across `54` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **80** | `41` `adjacent_respiratory_or_allergy`, `32` `non_asthma_broad`, `7` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **26** | `20` `adjacent_respiratory_or_allergy`, `6` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **25** | `21` `adjacent_respiratory_or_allergy`, `2` `incidental_mention`, `2` `non_asthma_broad` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **131** | Exact `131 / 131` closure (`114` `flags` + `17` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `131 / 131` exact closure):**
- `tier1_title_abstract_keyword_table`: **`46`** (`35.1%`)
- `tier2_body_high_signal`: **`43`** (`32.8%`)
- `tier3_incidental_or_reference_only`: **`42`** (`32.1%`)

**Cumulative `broad` context (`1..35,000`):** Across `35,000` screened broad records (`348` flagged articles, `1,324` items; `T1 = 641`, `T2 = 479`, `T3 = 204`), **`3 / 348` (`0.86%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`54 / 54` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`PMC8391353.1` covers preschool wheezing with `0` abstract asthma mentions and remains `adjacent_respiratory_or_allergy`), `33` `adjacent_respiratory_or_allergy`, `14` `non_asthma_broad`, `7` `incidental_mention`. **40 / 54** documents carry at least one `confirmed_numerical_or_table_error` (`21` `adjacent_respiratory_or_allergy`, `13` `non_asthma_broad`, `6` `incidental_mention`). `affects_conclusion` is `yes` (`12`, all in `PMC12558242.1`) and `no` or qualified `no_*` (`119`).
- **PMC version inventory & notices (`54 / 54`):** All **54 / 54** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **0 / 54** carry an erratum, expression of concern, or retraction in PubMed/Crossref records (`PMC12024842.1` has only `UpdateOf` bioRxiv preprint `PMID:38654821`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC12558242.1`** (`12 / 12` confirmed, **`affects_conclusion = yes`**, `adjacent_respiratory_or_allergy`, *Medicine* 2025, pediatric *Mycoplasma pneumoniae*): **Table 3** (`URTI`, `Collective life`, `Malnutrition`, `IL-6`, `STAT3`) and **Table 5** (`WBC`, `CRP`, `PCT`, `IL-6`, `STAT3`) print **character-for-character identical** `B`, `SE`, `Wald`, `P`, `OR`, and `95% CI` values across distinct predictors. In addition, rows 1–3 in both tables fail `OR = exp(B)` (`exp(0.749) = 2.115` vs `1.137`; `exp(0.701) = 2.016` vs `1.213`; `exp(0.758) = 2.134` vs `1.009`), CI containment (`1.137` below `1.286–1.773`; `1.213` below `1.679–1.681`; `1.009` below `1.692–1.825`), and `Wald = (B/SE)²`.
- **`PMC12355125.1`** (`6` confirmed, `adjacent_respiratory_or_allergy`): All 6 ORs (`0.914`–`1.174`) exceed their upper 95% CI bounds (`0.648`–`0.782`).
- **`PMC11470050.1`** (`8` confirmed, `non_asthma_broad`, *Sci Rep* 2024): Tables 8–9 print 95% CIs strictly below `1.0` (e.g., `0.32 [0.13–0.54]`) alongside non-significant `P = 0.14`–`0.61`.
- **`PMC12477660.1`** (`3` confirmed, `5` benign, `non_asthma_broad`, *J Infect* 2025): Rural Obese `11/812 (14.5%)` (residual `118/812 = 14.53%`), `4/812 (8.7%)` vs `0.5%`, and `61/1072 (6.7%)` vs `5.7%`.
- **`PMC12785386.1`** (`3` confirmed, `non_asthma_broad`, *Diagnostics* 2026): Table 1 `ACEi/ARBs` prints `5/6 (22%)`, `3/6 (31%)`, `7/11 (37%)`, and an impossible cell `2/0 (7%)`.
- **Additional standout confirmed findings:** `PMC11916372.1` (`Lymphocytes Wald = 17.862`, `p = 2.4e-5`, printed `P = 0.082`), `PMC12303450.1` (`4` `t_pairs`), `PMC10981237.1` (`2` dropped minus signs: `0.3 [5.3–6.0]`, `12 [34–59]`), `PMC13084922.1` (`8.92 [6.14 to 2.96]`, symmetric upper `12.96`), `PMC12312473.1` (`2` dropped decimals: `3.92 [14–142]`, `2.8 [13–5.07]`), `PMC11621974.1` (`2`: `PLT 5.0263 [0.5013, 1.2688]`, `CRP 2.581 [9.361, 110.9]`), `PMC12024842.1` (`1/7 [85.7%]` vs `87.5%`; `2` F/M parser FPs), `PMC11914909.1` (`2`: `15.33 [24.28–6.39]`, `4.24 [11.89–36.60]`), `PMC13663921.1` (`2`: `28/718 [3.5%]`, `346/718 [48.6%]`), `PMC12594799.1` (`Sex 1.68 [0.68, 0.89]`), `PMC11493553.1` (`4/19 [73.7%]` for `14/19`), and `PMC12462262.1` (`Constant B = 16.510, OR = 12.243`).
- **Parser false positives (`25`):** `PMC11492410.1` (`6` `t_pairs`, shared `chi2`/Fisher/`F` column), `PMC12112884.1` (`3` stacked `AIC` under `p-Value`), `PMC12306039.1` (`3` SEM label `'P'` misread as `p`-value), `PMC11345184.1` (`2` pressure `'P'` in hPa), `PMC12024842.1` (`2` `F/M` splits), `PMC12547794.1` (`2`), `PMC12802557.1` (`2`), `PMC13332759.1` (`2`), `PMC13512700.1` (`2`), and `PMC11773693.1` (`1`).
- **Benign (`26`):** `PMC11968377.1` (`13` `.x0%` zero-padded 1-dp percentages), `PMC12477660.1` (`5`), `PMC11098271.1` (`2`), `PMC12756501.1` (`2` one-sided `t`), `PMC10981892.1` (`1`), `PMC12632084.1` (`1`), `PMC13006694.1` (`1`), and `PMC13023088.1` (`1`).
