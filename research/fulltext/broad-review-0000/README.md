# Broad Full-Text Numerical Audit Review (Rows `1..5000`: `39` Articles, `251` Items)

Check date: `2026-12-28`
Input: 1-based data rows `1..5000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **39** unique flagged documents and **251** exact candidates (**244** `flags` + **7** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**251** rows, `BREV0000-001`..`BREV0000-251`, exact **25** columns matching `review-2500`–`review-40000`; `39/39` S3 OA `.1` XMLs `sha256_verified = true`; exact `251/251` closure; zero patient-identifying data).

## 1. Verdict Summary (`251` Items across `39` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `parser_false_positive_column_or_unit_mismatch` | **148** | `147` `adjacent_respiratory_or_allergy`, `1` `non_asthma_broad` |
| `confirmed_numerical_or_table_error` | **60** | `38` `adjacent_respiratory_or_allergy`, `19` `non_asthma_broad`, `2` `incidental_mention`, `1` `direct_asthma` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **36** | `29` `non_asthma_broad`, `6` `adjacent_respiratory_or_allergy`, `1` `incidental_mention` |
| `indeterminate_requires_raw_data_or_source` | **7** | `7` `adjacent_respiratory_or_allergy` |
| **Total** | **251** | Exact `251 / 251` closure (`244` `flags` + `7` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `251 / 251` exact closure):**
- `tier1_title_abstract_keyword_table`: **`205`** (`81.7%`)
- `tier2_body_high_signal`: **`37`** (`14.7%`)
- `tier3_incidental_or_reference_only`: **`9`** (`3.6%`)

**Document relevance, version, and notice status (`39 / 39` articles):**
- Unique documents by relevance: **`1`** `direct_asthma` (**`1 / 39 = 2.6%`**), `22` `adjacent_respiratory_or_allergy`, `13` `non_asthma_broad`, `3` `incidental_mention`. **29 / 39** documents carry at least one `confirmed_numerical_or_table_error` (`1` `direct_asthma`, `16` `adjacent_respiratory_or_allergy`, `10` `non_asthma_broad`, `2` `incidental_mention`). All **251 / 251** rows are rated `affects_conclusion = no` (including qualified `no_*` labels).
- **PMC version inventory (`39 / 39`):** **`PMC12835095`** (`1|2`, listed in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv)) was diffed directly against `PMC12835095.2.xml` (`97,853` B vs `98,048` B in v1); all **5 / 5** tables are identical. All other **38 / 39** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from `current.csv`. *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **0 / 39** carry an erratum, expression of concern, or retraction in PubMed/Crossref records for the target article itself.

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations distinguish reporting discrepancies from study conclusions and remain conditional where raw data or software output are absent:

- **`PMC13297123.1`** (`BREV0000-236`, **lone `direct_asthma` hit**, *Children* 2026): Table 2 `Rhinitis` prints `4 (2.1) | 2 (1.0) | OR = 1.5 (0.4–1.3) | p = 0.41` (`1.5` lies above the printed interval; the `Wheezing` row above prints `1.5 [1.1–2.5], p = 0.02`).
- **`PMC13021931.1`** (`BREV0000-001..149`, *Scientific Reports* 2026, EGPA `N = 87`, `adjacent_respiratory_or_allergy`): Inside `141` binary `a/(a+b)` parser FPs, **`8` confirmed mismatches** occur in Tables 4 and 6:
  - Table 4 (`n = 39` / `n = 48`): `38/1 (97.3%)` vs `97.44%`, `45/3 (94.0%)` vs `93.75%`, `9/28 (22.9%)` vs `24.32%`, and `8/40 (18.0%)` vs `16.67%`.
  - Table 6 (`n = 60` / `n = 27`): `mPSL pulse` `44/16 (69.2%) | 21/6 (79.2%)` (actual `73.33% | 77.78%`) and `Immunosuppressant` `53/7 (92.3%) | 18/9 (72.9%)` (actual `88.33% | 66.67%`). All four Table 6 percentages match Table 4's printed percentages verbatim (`27/39 = 69.2%`, `38/48 = 79.2%`, `36/39 = 92.3%`, `35/48 = 72.9%`).
- **`PMC13746501.1`** (`27` flags, `non_asthma_broad`, COPD DES): **`26 / 26`** regression flags are **benign** — Table 2 prints **Stata Weibull HR** (`Coefficient = HR`, `SE = SE(HR)`), and the delta-method `ln(HR) × HR / SE` matches printed `Z` on all `13/13` testable rows within 3-decimal `HR`/`SE` rounding bounds (e.g., `Occupation` `SE = 0.006`, `FEV1` `SE = 0.001`, `COPD-PRO` `SE = 0.003`). Row `T2 R21 C2` (`p = 4.572`) is the Weibull shape parameter (parser FP).
- **[PMC12680772.1, treatment comparisons in chronic rhinosinusitis](rhinosinusitis.md)** (7 flags, adjacent respiratory or allergy). The seven checks of t against estimate divided by SE remain indeterminate. The 29 December follow-up corrects the earlier statement about P values. Two treatment rows give P = 0.003263 and 0.028313 from the printed t and df, both above the reported threshold of 0.001.
- **`PMC13187379.1`** (`BREV0000-230..234`, `adjacent_respiratory_or_allergy`, `5` confirmed): On all 5 Table 3 rows, printed `P` (`0.002`–`0.009`) is `5×`–`7×` larger than chi-square Wald `P` computed from printed `W` (`10.11`–`13.16` → `0.00029`–`0.00147`). Alternative test specifications, unrounded intermediate values, or distinct model output cannot be excluded without raw software output.
- **`PMC13351687.1`** (`6` parser FPs, `adjacent_respiratory_or_allergy`): `5/6` are exact `chi2(1)` statistics (`p = 0.68`–`0.85`, `0.33`) and `1/6` is a non-parametric test statistic (`0.17, P = 0.09`) misread by the parser as `t`.
- **Multi-flag confirmed percentage/denominator mismatches:** `PMC13287769.1` (`6` off-by-1 counts across `72`/`55`/`69`), `PMC11765637.1` (`5`: `27/217 [15%]`, `14/140 [8%]`, `99/217 [54%]`, `60/140 [33%]`, `29/35 [81%]`), `PMC11946846.1` (`3`: `27/42 [63%]`, `52/258 [66%]`, `12/55 [55%]`), `PMC13735035.1` (`3`: `5/20 [26.2%]` and `1/20 [5.3%]` ×2 matching `N = 19`), and `PMC13000522.1` (`3`: `251/508 [59.4%]`, `248/508 [47.6%]`, `469/939 [50.2%]`).
- **Remaining benign (`10`):** `PMC12835095.1` (`127/152 = 83.55% -> 83.56%`, sum-to-100.00%, v2 identical), `PMC12924497.1` (`OR = 0.680` vs `exp(-0.387) = 0.6791`), `PMC13059143.1` (`P = 0.001` omitting `<`), `PMC13554123.1` (`40.75%` sum-to-100%), `PMC13559391.1` (`3` × `+0.05 pp` 2-step round-up), `PMC13656184.1` (`40.449% -> 40.5%`), `PMC13781147.1` (`P = 0.23` vs `0.236`), and `PMC13796250.1` (`7.5%` sum-to-100%).
