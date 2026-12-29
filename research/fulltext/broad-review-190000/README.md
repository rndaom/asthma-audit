# Broad full-text review, records 190,001–195,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. In this slice the [candidate list](../broad/candidates.csv) contains 144 flags from 58 articles, including 9 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV190000-001 through BREV190000-144.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 29 | 42 | 9 | 80 |
| Column or scale mismatch in screening | 0 | 0 | 37 | 7 | 44 |
| Plausible denominator or rounding explanation | 0 | 4 | 14 | 2 | 20 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 33 | 93 | 18 | 144 |

Of the 58 articles, none is primarily a direct human asthma study, 13 concern respiratory or allergy topics, 35 mention asthma incidentally in the XML text and 10 are other broad matches with no asthma mention. Forty-six articles have at least one discrepancy among the selected entries. One flagged row concerns a standalone explicit clinical asthma variable ([PMC9181244, Table 1 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9181244/), `BREV190000-128`, `Asthma`: `3/78 [3.9%]`, plausible 2-step `ROUND_HALF_UP` `3.8462% -> 3.85% -> 3.9%` with the caveat that 3 other cells in Tables 1 and 3 round down to 1-step). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (16 flags across 3 articles):**
  - [PMC8447098, Table 4 rows 2–6](https://pmc.ncbi.nlm.nih.gov/articles/PMC8447098/) (BREV190000-090–099): all five predictors (`Age >= 70`, `Smoking`, `Diabetes`, `Nasotracheal intubation`, `Duration >= 180 min`) appear verbatim in the abstract with odds ratios and intervals that disagree with the printed coefficients and standard errors. See the [conditional checks below](#conditional-checks-on-two-respiratory-studies).
  - [PMC8853794, Table 9 rows 2–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8853794/) (BREV190000-027–031): printed `OR` values (`2.314, 2.564, 6.151 [above CI 3.119–5.243], 3.759`) and `Wald` statistics (`1.983–2.621`) disagree with `exp(β)` (`16.33–32.98`) and `(β/SE)^2` (`22.26–43.19`). The abstract and conclusion describe a `"decrease of IL-10"` despite positive `β = 3.169` and `OR = 6.151`.
  - [PMC6974678, Table 5 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6974678/) (BREV190000-114, `Medication literacy`): printed `b = -0.742, SE = 0.164` give `OR = 0.476, p = 0.00000606`, whereas Results repeats `OR 1.461 [95% CI: 0.114, 0.643]; P = 0.005` verbatim. On a coefficient-scale CI, `b = 0.3789, SE = 0.13495` simultaneously reproduces `CI (0.114398, 0.643402)`, `OR = 1.460677` and `p = 0.004990` (reconciling OR/P/CI while printed `b` and `SE` do not; rows 3–5 appear on a negated `b` scale).
- **Secondary claims (2 flags across 2 articles):**
  - [PMC9181244, Table 1 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9181244/) (BREV190000-125, `Female sex`): Results repeats `"44.8% of female patients"`, while subgroup counts sum to `220/493 = 44.62%`.
  - [PMC4342282, Table 2 row 3 col 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC4342282/) (BREV190000-062, `Multivitamin use`, Black, 12 months): prints `53/120 (29.2%)` vs exact `44.17%` (`35/120 = 29.17%`); Results claims `"rates dropping at each follow-up visit"`, contradicted by pooled counts rising from `72/268 (26.9%)` at 9 months to `87/270 (32.2%)` at 12 months.

## Conditional checks on two respiratory studies

Assume ordinary unweighted logistic regression with independent observations, an intercept, a finite unpenalized maximum likelihood fit and binary predictors coded one unit apart. After accounting for the intercept, information for one predictor is at most a quarter of the sum of the fitted Bernoulli variances. Each variance is at most 1/4, so the conventional model-based SE is at least `4/√n`. With the same cohort and `d` events, the intercept equation fixes the sum of fitted probabilities at `d`. Concavity bounds the variance sum by `d(n−d)/n`, raising the SE floor to `2√[n/(d(n−d))]`. For 95% log-Wald intervals, we allow for rounding with `ln[(upper + 0.0005)/(lower − 0.0005)] / (2 × 1.959964)`, rounding SE limits upward.

**[Postoperative infection, Tables 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8447098/) (090–099).** With 39 infections among 418 patients, the floors are approximately 0.19565 and 0.33633. All five Table 4 SEs (0.114–0.306) fall below the latter. Interval widths give upper limits of 0.30240, 0.35003, 0.34095, 0.38923 and 0.16321 in row order. Only age and surgery duration fail the stronger check on width alone.

With all 418 observations, exactly the five Table 3 main effects and no offset, the intercept and smoking score equations force group mean fitted probabilities of 30/131 and 9/287, or their complements. Their logits differ by `ln[(30 × 278)/(101 × 9)] = 2.21647` in absolute value. Both logits must lie within the fitted logit range. Yet the five unit-step coefficients bound that range by their absolute sum of 0.674 (at most 0.6765 allowing for rounding), regardless of covariate imbalance or coding direction.

Separately, Table 2 smoking, diabetes and oral/nasal intubation counts give uncorrected Pearson χ² values of 41.535, 12.072 and 64.228 versus 1.093, 1.187 and 1.128 in the test column.

**[COPD and pulmonary hypertension, Tables 1, 8 and 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC8853794/) (027–031).** For 112 participants and Table 8 coding, the first SE floor is about 0.37796. Table 9 interval widths imply upper limits of 0.34168, 0.37218, 0.13257 and 0.36396 in row order. Treating the Wald entries as χ² with one degree of freedom gives P values of 0.1591, 0.1383, 0.1353 and 0.1055 versus the reported P < 0.01.

Different samples, scales, terms or estimators can change which checks apply. These rows do not establish corrected effects or asthma-specific findings.

## Alternative explanations, notices and versions

- **Column and scale mismatches (44 flags across 7 articles):**
  - [PMC8892603, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8892603/) (18 flags): Spearman `ρ` rows labeled ASCII `'p'`.
  - [PMC9280294](https://pmc.ncbi.nlm.nih.gov/articles/PMC9280294/) (8), [PMC8472405](https://pmc.ncbi.nlm.nih.gov/articles/PMC8472405/) (6), [PMC10213883](https://pmc.ncbi.nlm.nih.gov/articles/PMC10213883/) (2) and [PMC7494874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7494874/) (1): symbol `P` denotes phosphorus (`p_range`).
  - [PMC11130401, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11130401/) (5 flags): `'HR'` column prints rounded log-HR `B` and linear `B ± 1.96 × SE` across all 11 rows (caption references mortality while Results discusses COVID-19 infection and also writes `'HR = -0.90'`).
  - [PMC8673624, Table 2 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8673624/) (4 flags; `124` `18/10 [64.00]` vs `64.29%` confirmed): `male/female (%)` format.
- **Denominator, rounding and truncation explanations (20 flags across 9 articles):**
  - **Two-step `ROUND_HALF_UP` (11 flags):** [PMC9181244](https://pmc.ncbi.nlm.nih.gov/articles/PMC9181244/) (5, incl. `128` `Asthma` `3/78 [3.9%]` and `133` `101/289 [35.0%]`; caveat that 3 other cells in Tables 1 and 3 round down to 1-step), [PMC8349698](https://pmc.ncbi.nlm.nih.gov/articles/PMC8349698/) (3), [PMC7457101](https://pmc.ncbi.nlm.nih.gov/articles/PMC7457101/) (1, `004` `45.6%` gives `100.0%` sum while `003` `48.8%` gives `100.2%`, so no uniform residual policy), [PMC8005564](https://pmc.ncbi.nlm.nih.gov/articles/PMC8005564/) (1) and [PMC10245420, Table 2 row 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC10245420/) (1, `119`: `2/17 = 11.764706% -> 11.765% -> 11.77%`; separate unflagged row discrepancy: `1/3 vs 2/17` yields `OR = 3.75` with Wald CI `0.22404–62.767` at `z = 1.96` matching printed `0.22–62.77` vs printed `OR = 0.75`).
  - **Uniform 2-decimal truncation toward zero (4 flags):** [PMC7164173, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7164173/) (`035–038`): all 10/10 non-REF Table 2 rows admit joint compatible witnesses under uniform 2-dp truncation of `B`, `SE`, `OR` and both CI limits (`r7`: `B = 1.62805, SE = 0.09904`; `r22`: `-0.69657, 0.12318`; `r28`: `-0.89580, 0.22490`; `r30`: `-0.62301, 0.20185`).
  - **Truncation of `t` and `p` (5 flags):** [PMC9880371](https://pmc.ncbi.nlm.nih.gov/articles/PMC9880371/) (2, `df = 28` assuming 37 complete observations, `k = 8`; T4 `F = 1.530` at `R^2 = 0.304` consistent, T6 `F = 2.575` vs `0.453` not exact: `0.04522/0.38 = 0.119 -> p = 0.90613`, `-0.30687/0.53 = -0.579 -> p = 0.56722`), [PMC8221883](https://pmc.ncbi.nlm.nih.gov/articles/PMC8221883/) (2, 3-dp truncation at `df = 98`) and [PMC6534795, Table 4 row 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6534795/) (1, `104`: `df = 109`, `t = 0.544 -> p = 0.58755`, truncating both to `0.54` and `0.58`).
- **Other notable confirmed discrepancies:** [PMC6664828, Table 3 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6664828/) (`039`, `n = 40/41` pooled `PaO2` `|t| = 0.0409` supports printed `t = 0.041` rather than `P = 0.928`, exact `p = 0.9675`), [PMC9491474](https://pmc.ncbi.nlm.nih.gov/articles/PMC9491474/) (`042–044`) and [PMC5567897](https://pmc.ncbi.nlm.nih.gov/articles/PMC5567897/) (`023–024`, missing leading `"0."`), [PMC5749837](https://pmc.ncbi.nlm.nih.gov/articles/PMC5749837/) (`045–050`, all 6 flagged `OR < 1` rows have reversed/inconsistent CIs), [PMC8274121](https://pmc.ncbi.nlm.nih.gov/articles/PMC8274121/) (Methods states two-tailed while `r12–r13` fit one-tailed values with truncation on row 13), [PMC7756282](https://pmc.ncbi.nlm.nih.gov/articles/PMC7756282/) (one-tailed match), [PMC10052803](https://pmc.ncbi.nlm.nih.gov/articles/PMC10052803/) (`071`), [PMC6277149](https://pmc.ncbi.nlm.nih.gov/articles/PMC6277149/) (`041`), [PMC8273222](https://pmc.ncbi.nlm.nih.gov/articles/PMC8273222/) (`052`) and [PMC8380427](https://pmc.ncbi.nlm.nih.gov/articles/PMC8380427/).
- **Notices (PubMed):** none across all 58 articles (0 retractions, errata, expressions of concern, or comments).
- **Second versions (2 articles in [versions.csv](../../discovery/pmc/versions.csv)):**
  - [PMC6476682](https://pmc.ncbi.nlm.nih.gov/articles/PMC6476682/) (`063–065`): Tables 1–4 differ between versions 1 and 2 (glyphs and Table 3 row formatting), and all three flagged cells persist unchanged in version 2 (`11.49 [0.65–3.38]`, `0.2 [0.7–0.8]`, `'086 [0.38–1.97]'`).
  - [PMC8521512](https://pmc.ncbi.nlm.nih.gov/articles/PMC8521512/) (`134`): table-identical between versions 1 and 2 (`51/51` table rows unchanged); literal `'049'` persists.

## Verification

Checked 29 December 2026 Eastern time against the local 195,000-record screening export. All 58 archived version 1 XML digests match the inventory. PubMed returned records for all 58 articles (no missing PMIDs, no notices). Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 190000 195000 broad-review-190000
```
