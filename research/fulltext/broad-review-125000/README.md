# Broad full-text review, records 125,001–130,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 236 flags from 66 articles, including 8 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV125000-001 through BREV125000-236.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 1 | 40 | 58 | 8 | 107 |
| Column or scale mismatch in screening | 0 | 23 | 47 | 31 | 101 |
| Plausible denominator or rounding explanation | 1 | 7 | 19 | 1 | 28 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 2 | 70 | 124 | 40 | 236 |

Of the 66 articles, 1 is a veterinary feline mixed lower-airway survey ([PMC9743080](https://pmc.ncbi.nlm.nih.gov/articles/PMC9743080/), not human asthma), 22 concern respiratory or allergy topics, 34 mention asthma incidentally in the XML text and 9 are other broad matches with no asthma mention. None of the flags concerns a human clinical asthma variable. Fifty-four articles have at least one discrepancy among the selected entries. These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- [Iranian smokers risk-perception study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11514160/) reports a lung cancer coefficient of `-1.36` with a reversed 95% interval `[-2.42, -3.17]`. The abstract repeats `-1.36, 95% CI [-2.42, -3.17]` verbatim.
- [Mucositis-associated bloodstream infection study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11310222/) lists active COPD with `OR = 15.4 (1.61–14.7)`. Both Table 3 and the abstract repeat the point estimate above its upper interval limit.
- [Steroid-refractory aGVHD trial, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10900595/) (2 flags) prints 4-week complete response for grade III–IV disease as `26/33 (78.9%)` (exact `78.79%`, rounding to `78.8%`) and `11/33 (36.4%)` (exact `33.33%`; `12/33 = 36.36%`). Both percentages are repeated in Results prose.
- [Pediatric ASD sleep-disturbance study, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7849202/) prints `OR = 1.33 (3.674–8.045)`, outside the interval and inconsistent with `B = 5.242`, `SE = 0.648` and `Wald = 1.619`; the abstract cites longer sleep latency qualitatively (`p < 0.001`).
- [Interventional pulmonology CBCT study, Table 12](https://pmc.ncbi.nlm.nih.gov/articles/PMC12036083/) prints `OR = 6.58 (0.04–0.64)`, matching the reciprocal orientation (`1/6.58 = 0.152` vs geometric mean `0.160`). The abstract states the bronchus sign significantly predicts navigational yield.

## Alternative explanations, notices and versions

- [Feline chronic lower airway disease survey](https://pmc.ncbi.nlm.nih.gov/articles/PMC9743080/) (2 flags, veterinary feline mixed lower-airway population, not human asthma; versions 1 and 2 identical): Table 1 prints `22/153 (15%)` (exact `14.38%`), allowing age rows to sum to `100%` rather than `99%`; Table 3 prints `9/140 (7%)` for Owner unsure (separate row prints `9/140 [6%]`; exact `6.43%`, total/none/unsure summary `43 + 51 + 7 = 101%`). Both persist in version 2.
- [Hong Kong mothers family-satisfaction study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10631154/) row 7 (`Tutor children` by residents, parent row 5) prints `-0.36 (-0.81, -0.09), p = 0.116`, an interval excluding zero and centered at `-0.45` rather than `-0.36`; the abstract's lower-satisfaction finding refers to mothers' tutoring (rows 17–19: `-0.34 [-0.55, -0.12], p = 0.002`), not row 7.
- [PMC11742169, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11742169/) row 3 (`Gender (female)`) prints `8/9 (47)` and `21/6 (78)` as female/male count splits (`8/17 = 47.06%`, `21/27 = 77.78%`), both column-format mismatches rather than errors.
- [COPD inhaler nomogram study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11338172/) (8 flags) displays values consistent with omitted scientific exponents on four protective odds ratios (`6.502` vs `0.650`, `8.208` vs `0.821`, `2.345` vs `0.235`, `6.265` vs `0.627`, mechanism not proven) and on the intercept (`4.633` vs `4.634e9`), truncates education (`1.689` vs `1.6896`) and displays unexponentiated log-odds intervals.
- [PMC10712272](https://pmc.ncbi.nlm.nih.gov/articles/PMC10712272/) (18 flags): in Table 3 across the 9 predictor rows, the `Coefficient` column matches Wald `z` statistics and `SE` matches delta-method odds-ratio-scale standard errors (`OR * SE_lnOR`), while on the Constant row `-4.53` is compatible with `z` (`P < 0.001`) but printed `SE = 0.35` fails (`ln(0.06) * 0.06 / 0.35 ≈ -0.482`), accounting for 16 column-label mismatches; Table 2 row 28 (`1.74 [4.30–12.40], p = 0.178`) and the Table 3 constant (`0.06 [0.16–0.19]`) remain discrepancies.
- [PMC9814633, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9814633/) (24 flags) displays logistic regression odds ratios and P values side by side with Poisson regression coefficients (`beta ± SE`).
- [PMC8466520, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8466520/) (14 flags) orders all 14 Non-AF triples as `LCL (UCL–HR)` rather than `HR (LCL–UCL)`. [PMC8560075](https://pmc.ncbi.nlm.nih.gov/articles/PMC8560075/) (2 flags) places log-odds coefficients in an `OR` column.
- [PMC9843563, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9843563/) prints `OR = 1.364` alongside `B = 0.3109`; across `[0.31085, 0.31095]`, `exp(B)` spans `[1.36458, 1.36472]`, excluding `1.364` under nearest rounding (truncation of `1.3646` remains possible).
- [PMC10905852, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10905852/) prints `86/217 (67.7%)` (plausibly `86/127 = 67.72%`, with `127 + 85 = 212`). [PMC8537812, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8537812/) prints `120/21 (99%)` (compare `120/121 (99%)` in row 15).
- [PMC9223779, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9223779/) (8 of 9 flags explained) sets the printed percentage to `100.0%` minus the truncated complement; row 23 column 4 (`355/445, 82.1%`, where `80 + 355 = 435`) remains a discrepancy. Two-step rounding accounts for selected percentages in [PMC10905852](https://pmc.ncbi.nlm.nih.gov/articles/PMC10905852/) (4 rows), [PMC11736443](https://pmc.ncbi.nlm.nih.gov/articles/PMC11736443/), [PMC7756749](https://pmc.ncbi.nlm.nih.gov/articles/PMC7756749/), [PMC8476038](https://pmc.ncbi.nlm.nih.gov/articles/PMC8476038/) and [PMC10086737](https://pmc.ncbi.nlm.nih.gov/articles/PMC10086737/) (3 rows).
- **Retractions and erratum (3 articles):**
  - [PMC8478539](https://pmc.ncbi.nlm.nih.gov/articles/PMC8478539/) (7 flags, COPD) is retracted via [PMC10718956](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718956/) (PMID 38094809, `doi:10.1155/2023/9817631`, citing systematic manipulation of publication/peer-review process); for Factor 1, printed `Wald = 3.547` implies `chi2(1) p = 0.05965` and the printed interval covers 1, conflicting with `P = 0.001`.
  - [PMC11021906](https://pmc.ncbi.nlm.nih.gov/articles/PMC11021906/) (6 `t_pairs` flags) is retracted via [PMC11947682](https://pmc.ncbi.nlm.nih.gov/articles/PMC11947682/) (PMID 40196794, `doi:10.1016/j.heliyon.2025.e42486`, citing unexplained authorship changes during revision); all six printed P values agree with one-sided normal tests (common PLS-SEM default).
  - [PMC9107162](https://pmc.ncbi.nlm.nih.gov/articles/PMC9107162/) has an erratum ([PMC10835876](https://pmc.ncbi.nlm.nih.gov/articles/PMC10835876/), PMID 38308242) correcting missing `0`-coded VAS birth-experience scores, which does not cover the flagged Table 3 OASI grade III+IV row (`0.10 [0.41–2.40]`; Table 2 counts `11/202 vs 10/183` give crude `OR = 0.9963`).
- **Second versions (3 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC8450845](https://pmc.ncbi.nlm.nih.gov/articles/PMC8450845/) edits formatting across Tables 1–4 while Table 3 row 3 (`1.097 [0.257–1.046]`) persists unchanged in version 2; [PMC7891465](https://pmc.ncbi.nlm.nih.gov/articles/PMC7891465/) and [PMC9743080](https://pmc.ncbi.nlm.nih.gov/articles/PMC9743080/) are table-identical between versions 1 and 2.

## Verification

Checked 29 December 2026 Eastern time. All 66 archived version 1 XML digests match the inventory. PubMed and Europe PMC returned records for all 66 articles. Crossref was not queried during this run because of an active rate-limit window. Additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 125000 130000 broad-review-125000
```
