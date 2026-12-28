# Independent Check: `abstracts/probabilities`

Access date for all primary-source and metadata checks: `2026-12-28`.

## Scope and Coverage

The screening output in `research/abstracts/probabilities/flags.csv` holds 220 overlapping flag rows across 152 unique records (`MED`, `PMC`, and `PPR`). Separating `empty_tail`-only records from all other flags yields:

- **98 unique non-`empty_tail` records**: 94 `MED` PMIDs, 2 `PMC` records (`PMC7169509`, `PMC7208991`), and 2 `PPR` preprints (`PPR134693`, `PPR157108`).
- **54 unique `empty_tail`-only records**: 53 report zero-bound thresholds (`< 0.000`, `< 0.00`, `< 0.0000`, `< .000`, `< .00`, `< 000`) reflecting low precision for small probabilities; 1 record (`PMID 24825935`, `Acta Inform Med 2014`, `DOI 10.5455/aim.2014.22.107-110`) reports a strict upper-bound threshold `p > 1.0` and is audited individually below.

[probabilities_check.csv](probabilities_check.csv) audits **99 records** (all 98 non-`empty_tail` records plus `PMID 24825935`), using a 16-column schema. Batch PubMed XML metadata and abstracts were retrieved for all 94 non-`empty_tail` `MED` PMIDs (plus `24825935`). Full-text or abstract-only HTML pages were fetched from `pmc.ncbi.nlm.nih.gov` for 20 PMC records (18 full-text articles, 2 abstract-only records).

## Verdict Counts (`probabilities_check.csv`, `n = 99`)

| `challenge_verdict` | Count | Notes |
|---|---:|---|
| `confirmed_material_in_primary` | 8 | All 3 priority records plus 5 additional PMC full-text verified records |
| `confirmed_abstract_typo_primary_intact` | 4 | `21589728`, `30273501`, `30501623`, `42602057` |
| `confirmed_in_abstract_full_text_unverified` | 55 | 29 dropped decimals (17 `P`, 12 `r`), 16 test/`df`/`P` mismatches, 4 negative `P` values, 1 `p > 1.0`, 5 other out-of-range digit/ratio strings |
| `refuted_alternate_method_or_convention` | 4 | Unbounded log-scale CI (`41796075`), one-sided/one-tailed `t` tests (`36857047`, `25553312`), unclipped adjusted `P = 1.3` (`16802776`) |
| `refuted_parser_or_extraction_artifact` | 25 | 17 Latin `p` for Greek `ρ`, 2 `P` = placebo, 2 `R` = risk/odds ratio, 1 `R` = regression coefficient, 1 chemical substituent `R`, 1 regression outcome `P`, 1 cross-clause interval match |
| `resolved_by_published_correction_or_disclosure` | 0 | Zero `ErratumIn`/`RetractionIn` links in PubMed XML across all 94 `MED` PMIDs; 3 `CommentIn` links only (`11527243`, `16802776`, `21749461`) |
| `unresolved_access_limited` | 3 | `PMC7208991` (PMC HTML gated), `PPR134693`, `PPR157108` |

## Priority Full-Text Checks

### 1. `PMID 40726673` (`PMC12296371`, `10.4103/jfmpc.jfmpc_3_25`, 2025)

- **Metadata and corrections:** `J Family Med Prim Care` 2025; OpenAlex 1 citation; CrossRef `HTTP 200` with no `update-to` or `updated-by` records; no linked PubMed correction.
- **Primary-text discrepancies:** The abstract prints `ΔACT scores (P = −0.001)` (Unicode minus) while Results prose prints `P = 0.001`. Five additional negative `P` values appear in the full text: Table 1 caption prints `P = −0.000` twice, and Results prose prints `P = −0.000` (FEV1), `P = −0.943` (FVC/FeNO), `P = −0.002` (family history, repeated in Discussion), and `P = −0.123` (allergic rhinitis). Results prose also differs from Table 1 on summary values: baseline ACT `18.7 ± 1.58` vs `18.77 ± 1.58`, visit-2 ACT `23.3 ± 1.318` vs `23.26 ± 1.313`, and visit-2 FEV1 `93.54 ± 11.6` vs `93.5 ± 11.67`. Both prose and Table 1 repeat `ΔACT = 4.49 ± 0.27`.
- **Independent arithmetic checks (`n = 56`, visit 2 minus visit 1, mean ± SD):**
  - **ACT integer-score bound:** Both ACT and childhood ACT sum integer item scores. For any integer change `x`, `(x − 4)(x − 5) ≥ 0`, so population variance is at least `(m − 4)(5 − m)`. Across `m ∈ [4.485, 4.495]`, the minimum population SD is `0.49977` (sample SD `0.50430` at `n = 56`), exceeding the largest rounded printed SD (`0.275`). With `n = 56`, the mean totals `56 × 23.26 ∈ [1302.28, 1302.84]` and `56 × 4.49 ∈ [251.16, 251.72]` contain no integers (baseline `56 × 18.77 ∈ [1050.84, 1051.40]` admits `1051`).
  - **FEV1 Cauchy–Schwarz bound:** Results and Discussion state 48 children had increased FEV1 at visit 2 (`FeNO decreased in 89.5%`). If the remaining 8 changes were nonpositive, Cauchy–Schwarz yields population SD `≥ m√(8/48)`. At `m = 9` this is `3.6742` (sample SD `3.7075`); even at `m = 8.5` it is `3.4701` (`3.5015`), exceeding `2.775`. At least 51 positive changes are required even under favorable rounding. This bound does not apply if `48` reflects a subset, an unstated threshold, or a different denominator.
  - **SD-subtraction pattern:** The first three Table 1 change SDs equal `|s1 − s2|` to rounding (`ACT`: `0.267` vs `0.27`; `FeNO`: `18.69` vs `18.69`; `FEV1`: `2.77` vs `2.77`), implying conservative within-measure paired correlations `r ≥ 0.99825`, `0.99942`, and `0.99975` respectively (using half-last-unit bounds maximizing `SD_Δ` and minimizing `|s1 − s2|` and `s1 × s2`). `FVC` (`13.394` vs `5.438`, `r ≈ 0.585`) and `FEF25–75` (`22.327` vs `6.977`, `r ≈ 0.178`) do not follow that pattern.
- **Alternative explanations and impact:** Subtracting SDs instead of taking the SD of paired differences reproduces the first three rows. Mislabeled standard errors alone would not resolve the `n = 56` integer-total impossibilities. Published summaries alone cannot recover per-outcome denominators, raw paired distributions, corrected `P` values, or between-measure correlations.
- **Verdict:** `confirmed_material_in_primary`.

### 2. `PMID 39606605` (`PMC11589639`, `10.5114/ada.2024.143542`, 2024)

- **Metadata and corrections:** `Postepy Dermatol Alergol` 2024; OpenAlex 4 citations; no linked PubMed correction; CrossRef returned `HTTP 429` on `2026-12-28`.
- **Primary-text discrepancies:** Material and methods specify Spearman correlation. Tables 1–3 report all six pairwise cytokine results as `r` values exceeding `1.0`: `IL-4` vs `INF-γ` (`r = 15.621, P = 0.002`), `IL-4` vs `IL-15` (`r = 9.581, P = 0.008`), `IL-4` vs `IL-33` (`r = 4.027, P = 0.074`), `INF-γ` vs `IL-15` (`r = 17.316, P = 0.000`), `INF-γ` vs `IL-33` (`r = 2.811, P = 0.083`), and `IL-15` vs `IL-33` (`r = 4.137, P = 0.067`). The abstract and Discussion repeat the first two as Spearman correlations. Additional primary-text issues include Results prose describing `"IL-33 level was not significantly correlated with the IL-33 level (r = 4.027, p = 0.074)"` (Table 1 compares `IL-4` vs `IL-33`), and healthy-control eligibility listing `"under 2 years of age"` in both inclusion and exclusion criteria despite mean age `5.95 ± 1.44` years.
- **Alternate-statistic scan:** Tested against printed `P` values `[0.002, 0.008, 0.074, 0.000, 0.083, 0.067]`, no tested distribution reproduces all six pairs:
  - `χ²(1)`: `[0.0001, 0.0020, 0.0448, 0.0000, 0.0936, 0.0420]` (`max |diff| = 0.0292`).
  - `χ²(2..4)`: `max |diff| = 0.162` to `0.507`.
  - `F(1,98)`: `max |diff| = 0.0265`.
  - Decimal scaling `r = x/100` at `n = 100`: `[0.121, 0.343, 0.691, 0.085, 0.781, 0.683]` (`max |diff| = 0.698`). At `n = 100`, the printed `P` values imply `|r| ≈ [0.305, 0.264, 0.179, >0.35, 0.174, 0.184]`.
- **Impact:** All six pairwise cytokine effect sizes reported in Tables 1–3 cannot be interpreted as Spearman correlations and cannot be recovered by shifting the decimal point.
- **Verdict:** `confirmed_material_in_primary`.

### 3. `PMID 23179603` (`PMC3675711`, `10.1007/s11524-012-9774-7`, 2012/2013)

- **Metadata and corrections:** `J Urban Health` (epub 2012, issue 2013); OpenAlex 42 citations; no linked PubMed correction; CrossRef returned `HTTP 429` on `2026-12-28`.
- **Primary-text check:** Abstract, Results, and Table 1 report head of household `χ²(3) = 7.41; p < 0.05` (`n = 835` total, `n = 79` burden, `n = 755` no burden; sum `834`, 1 missing). The usual upper tail of `χ²(3) = 7.41` is `0.05992` (`0.05978–0.06005` allowing half-last-unit rounding), exceeding `0.05`. With `df = 2`, `χ²(2) = 7.41` gives `p = 0.02460`.
- **Exhaustive rounded-table reconstruction:** Rounded percentages uniquely fix the burden column (`n = 79`: Mother `81%` → `64`, Father `6%` → `5`, Grandmother `10%` → `8`, Other `3%` → `2`). Across all `n = 755` integer vectors matching both group percentages (`75%, 16%, 5%, 4%`) and total percentages (`75%, 15%, 6%, 4%` over `834`), 64 valid 4×2 tables exist. Their Pearson `χ²` spans `7.6885` (`p = 0.05291`) to `8.8580` (`p = 0.03124`): 58 of 64 yield `p < 0.05`, and none equals `7.41`. A misprinted statistic, unstated missingness, or alternate test (e.g., Fisher's exact) remains possible.
- **Additional primary-table discrepancies observed:** Table 2 prints `"Currently prescribed asthma medication"` as total `72%`, burden `71%`, no-burden `41%` (weighted mean `43.8%` for `79` and `755`; similarly `70% / 68% / 40%` for quick-relief and `24% / 32% / 13%` for controller). Table 4 negative binomial Model 2 prints symmetric linear CIs crossing `1.0` for ED visits (`1.22 [0.71–1.73]`) and missed school days (`0.92 [0.52–1.32]`), both marked `**p < 0.001`.
- **Impact:** Reverses the bivariate head-of-household comparison at `α = 0.05` if evaluated strictly at `χ²(3) = 7.41`. The article's primary conclusions rely on Table 4 multivariable logistic ORs (`ED 1.95 [1.15–3.29]`, `hospitalization 3.99 [2.03–7.82]`, `missed school 3.26 [1.60–6.67]`).
- **Verdict:** `confirmed_material_in_primary`.

## Other Notable Primary-Verified Findings

### Confirmed material in primary (5 additional PMC full-text records)
- **`PMID 21063510` (`PMC2965904`):** Abstract states IQ scores were `"not found to be statistically different"` with `(r = 2.122872, P = 0.009)`. Body Table 4 reports multinomial logistic regression IQ Class 2 `β = −1.836`, `SE = 0.728`, `p = 0.012*` (`pseudo R² = 0.021`); neither `2.122872` nor `0.009` appears in Table 4 or Results.
- **`PMID 22786814` (`PMC6547958`):** Abstract and Results report sputum eosinophils `20% vs 48%`, `χ² = 14.8, df = 3; p < 0.001` (upper tail `0.00200`; `df = 1` gives `0.00012`).
- **`PMID 32174737` (`PMC7050458`):** Abstract reports `χ²(3) = 2.5, P = 0.1` (`calc 0.475`) and `χ²(3) = 0.3, P = 0.6` (`calc 0.960`); Table 1 also prints `χ²(2) = 9.1, P = 0.002` (`calc 0.0106`) and `χ²(2) = 0.1, P = 0.7` (`calc 0.9512`).
- **`PMID 31547356` (`PMC6780991`):** Dropped decimal persists in body text (`r = 57` abstract, `r = 570, n = 21, p < 0.01` body; `r = 0.57` gives `p = 0.0070`).
- **`PMID 39246313` (`PMC11377323`):** Dropped decimals persist in body text (`r = −027` in both abstract and Results, alongside `r = −028` and `r = 025`).

### Confirmed abstract typo, primary intact (4 PMC full-text records)
- **`PMID 21589728` (`PMC3091462`):** Abstract `F(1,58) = 3.95, p < 0.000` (`calc 0.0516`) vs Results `F(1,58) = 13.95, p < 0.000` (`calc 0.00043`); strict `< 0.000` remains poorly formatted in both. Non-asthma (cancer).
- **`PMID 30273501` (`PMC6443510`):** Abstract and Results prose print `χ²(142) = 308.319, p > 0.001` (flipped inequality; `calc 2.44e-14`), while Table 3 prints `χ² = 308.32, df = 142, p < 0.001`.
- **`PMID 30501623` (`PMC6267914`):** Abstract `p = 004` vs body/table `p = 0.004`.
- **`PMID 42602057` (`PMC13473153`):** Abstract `rs = 27` vs body tables `0.27`.

### Refuted by stated method or convention (4 records)
- **`PMID 41796075` (`PMC13327221`):** Section 2.3 explicitly specifies log-transformed pooling. Back-transformed bounds are log-symmetric around point estimates (`√(0.6 × 169.6) = 10.09` vs `9.7%`; sensitivity estimate `√(1.4 × 179.3) = 15.84` vs `15.6%`; female controls `√(18.7 × 48.5) = 30.11` vs `30.1%`). Upper bounds exceeding `100%` arise from unbounded log-scale intervals.
- **`PMID 36857047` (`PMC10363228`):** Tables explicitly label `"One-sided p-value"`, matching all four flagged `t` tests (`t(48) = 1.789` → `0.0400` one-sided, `0.0799` two-sided).
- **`PMID 25553312` (`PMC4274496`):** Explicitly states `(one-tailed)` for `t(78) = −1.80, P < 0.038` (`calc 0.03786` one-sided).
- **`PMID 16802776`:** Abstract prints `P = .07; corrected P = 1.3`, an unclipped multiple-testing adjustment conventionally capped at `1.0`.

### Selected unverified abstract-only records of note
- **`PMID 35283066` (`10.1016/j.japh.2022.02.009`, 2022):** `χ²(5) = 9.584, P = 0.048` (`calc 0.08792`; `df = 4` gives `0.04805`). Closed OA status (8 citations on OpenAlex); contingency table not accessible.
- **`PMID 2070112` (`PMC1670156`, 1991):** Abstract `χ²(1) = 7.0, p = 0.08` (`calc 0.00815`), alongside text stating `"improved significantly"`. PMC hosts only the abstract HTML (body PDF not extracted).
- **`PMID 38459891` (`10.15586/aei.v52i2.1057`, 2024):** Reports `F(15,186) = 3.66, P = 0.014` (`calc 1.33e-5`) and `F(10,191) = 4.30, P = 0.038` (`calc 2.01e-5`), possibly adjacent predictor `P` values rather than omnibus `F` tests; the abstract also pairs `"lower ACT scores"` with `"(more controlled asthma)"` and `"higher ACT scores"` with `"(more uncontrolled asthma)"`, opposite to standard ACT scoring.
- **`PMID 24825935` (`10.5455/aim.2014.22.107-110`, 2014):** Included from the `empty_tail` set as the sole strict `p > 1.0` claim; likely intended `p = 1.0`, `p > 0.10`, or `p > 0.05` in a null comparison.

## Access Limits (`2026-12-28`)

- **CrossRef API:** `HTTP 200` on `10.4103/jfmpc.jfmpc_3_25` (`40726673`); `HTTP 429` (rate limited) on `10.5114/ada.2024.143542` (`39606605`) and `10.1007/s11524-012-9774-7` (`23179603`). No retries issued after `429`.
- **PMC (`pmc.ncbi.nlm.nih.gov`):** 20 records fetched with `HTTP 200` (18 full text, 2 abstract only). Remaining 12 PMCIDs in the non-`empty_tail` index encountered short interstitial responses (`~21.4 KB`) during batch retrieval and were not bypassed or retried.
- **Europe PMC:** Not queried directly during this check due to rate limits; preprint records `PPR134693` and `PPR157108` remain `unresolved_access_limited`.
- **Paywalled journals:** `PMID 35283066` (closed OA on OpenAlex) and other non-PMC journal records were evaluated from PubMed XML abstracts only.
- **Scope caveat:** Automated checks and summary-level verification do not establish intent or recover raw participant-level observations. Ordinary explanations (dropped decimals, symbol encoding, rounding/truncation, one-sided conventions, unbounded intervals, and adjacent predictor `P` values) account for a substantial share of screened flags.
