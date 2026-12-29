# Broad full-text review, records 180,001–185,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. In this slice the [candidate list](../broad/candidates.csv) contains 167 flags from 58 articles, including 3 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV180000-001 through BREV180000-167.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 61 | 43 | 13 | 117 |
| Column or scale mismatch in screening | 0 | 8 | 19 | 0 | 27 |
| Plausible denominator or rounding explanation | 0 | 11 | 11 | 1 | 23 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 80 | 73 | 14 | 167 |

Of the 58 articles, none is primarily a direct human asthma study, 17 concern respiratory or allergy topics, 31 mention asthma incidentally in the XML text and 10 are other broad matches with no asthma mention. Forty-six articles have at least one discrepancy among the selected entries. None of the flagged rows concerns a standalone explicit clinical asthma variable (one composite comorbidity row including `DM, HTN, COPD, asthma` is summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (15 flags across 2 articles):**
  - [PMC9810939, Table 5 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9810939/) (BREV180000-075, `Chronic obstructive lung disease`): the abstract Results names `"Chronic obstructive lung disease (OR = 1.362, P = 0.007)"` as a mortality-associated factor alongside `95% CI 0.409–4.537` (CI-derived ordinary log-Wald `SE = 0.61385` gives `p = 0.61475`).
  - [PMC9271245, Table 5 rows 2–8](https://pmc.ncbi.nlm.nih.gov/articles/PMC9271245/) (BREV180000-115–128). For each of seven binary predictors, the reported odds ratio differs from the exponential of the coefficient. The [precision check below](#conditional-precision-check-for-delirium-in-patients-with-copd) also tests the reported intervals and two correlations.
- **Secondary claims (8 flags across 3 articles):**
  - [PMC7318580, Table 4 row 57](https://pmc.ncbi.nlm.nih.gov/articles/PMC7318580/) (BREV180000-023): Table 4 and Results print `P = 0.209`, whereas the abstract and Discussion print `P = 0.374` (`OR, 0.29; 0.87–1.93`). Hypothetical counts `302/334 vs 1,782/1,928` yield `OR = 1.29330 [0.86559, 1.93234]`, Wald `p = 0.20933` (`1,929` fits `%` but yields worse CI/P).
  - [PMC6522720, Tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6522720/) (BREV180000-047, `Smoking, %`; BREV180000-069–073, `SBP`, `hs-CRP`, `PH < 7.3`): Results prose repeats smoking (`OR = 2.43, 95% CI: 1.21–4.85, P = 0.012`), `SBP`, `hs-CRP` and `PH`; the abstract centers on the separate adjusted `NLR > 4.19` finding.
  - [PMC8441896, Table 2 row 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441896/) (BREV180000-143, `2/199 [0.1%]` vs exact `1.005%`): Discussion explicitly reports `"only 14.1% of the patients had decreased WBC count"`, while `14.1% = 28/199` equals all abnormal WBC (`26` increased plus `2` decreased), not just the `2` decreased cases (unchanged in version 2).

## Conditional precision check for delirium in patients with COPD

[PMC9271245, Tables 1, 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9271245/) (PMID 35810306, flags 115–128) reports 52 patients with delirium and 185 without. Table 4 codes each of seven binary predictors as 1 or 2. Table 5 and the abstract give the same seven odds ratios and confidence intervals. The two-sided normal P values from the printed coefficients and standard errors range from 0.4963 to 0.7576, while Table 5 reports 0.007 to 0.032.

For an ordinary unweighted logistic regression with an intercept, one independent observation per patient and conventional information-based errors, let wᵢ = pᵢ(1 − pᵢ) for each fitted probability. After fitting the intercept, information for a unit binary contrast is the weighted sum of squared deviations of the predictor from its weighted mean. Centering at the midpoint instead gives an upper bound of Σwᵢ/4. Adjusting for other predictors cannot increase this bound. Since each wᵢ ≤ 1/4, the log-odds standard error is at least 4/√237 = 0.2598. With all 237 patients and a fitted event total of 52, concavity gives Σwᵢ ≤ 52 × 185 / 237, raising the minimum to 0.3139.

Even allowing half a unit in the last printed decimal at each endpoint, the largest implied standard error among all seven conventional 95% log-Wald intervals is only 0.2001, calculated as ln[(upper + 0.0005)/(lower − 0.0005)] / (2 × 1.959964). These bounds do not cover other interval constructions, weights, repeated observations or different predictor contrasts. The original fit is unavailable.

A separate check uses the hypertension and sedation counts in Table 1, rows 5 and 11. For counts a/52 and b/185, the absolute binary Pearson correlation is |185a − 52b| / √[52 × 185 × (a + b) × (237 − a − b)]. Hypertension (40, 66) gives 0.3433 and sedation (41, 59) gives 0.3935, compared with 0.696 and 0.626 in Table 3 and the abstract. The corresponding uncorrected Pearson statistics (237 times the squared correlation) are 27.934 and 36.690, compared with 1.065 and 1.251 in Table 1. This comparison assumes the same complete binary observations in both tables. These checks concern the published summaries and do not establish corrected effects.

## Composite comorbidity row

- [PMC6437856, Table 5 row 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC6437856/) (BREV180000-150, `Yes^a`: composite `DM, HTN, COPD, asthma`): prints `CHR 2.19 (1.64, 1.92)`.

## Alternative explanations, notices and versions

- **Column and scale mismatches (27 flags):**
  - [PMC8254970, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8254970/) (10 flags, `030–039`): column header reads `'Estimate'` rather than `'RRR'`; all 10 rows admit log-estimate (`RRR = exp(β)`) scale witnesses reconciling `SE`, `95% CI` and `p` within rounding.
  - [PMC9569238, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9569238/) (6 flags, `129–134`): column labeled `"SE"` cannot be literal standard errors (negative values on `TSF` rows); standardized `β` is plausible but not established (`BMI 0.971 × 3.69/1.86 ≈ 1.93` vs printed `0.420`; `FFMI MAC 2.126` vs `2.92`).
  - [PMC6600355](https://pmc.ncbi.nlm.nih.gov/articles/PMC6600355/) (flags 138–142). A row label was misread as a P value heading. The values are withheld.
  - [PMC7558647](https://pmc.ncbi.nlm.nih.gov/articles/PMC7558647/) (2 flags, `001–002`): column `'P'` is parity.
  - [PMC8058740](https://pmc.ncbi.nlm.nih.gov/articles/PMC8058740/) (2 flags, `093–094`): `M/F` ratios (`30/16 [65.2%]`, `47/26 [64.4%]`).
  - [PMC8670056, Table 6 row 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670056/) (2 flags, `017–018`): stacked `<p>-</p><p>0.001</p>` tags inside a single `<td>` concatenated as `'-0.001'`.
- **Denominator, coding, rounding and display explanations (23 flags):**
  - **Two-step `ROUND_HALF_UP` (12 flags):** [PMC9517979](https://pmc.ncbi.nlm.nih.gov/articles/PMC9517979/) (4, unchanged in version 2), [PMC9845099](https://pmc.ncbi.nlm.nih.gov/articles/PMC9845099/) (3, unchanged in version 2), [PMC6684854](https://pmc.ncbi.nlm.nih.gov/articles/PMC6684854/) (2), [PMC9981148](https://pmc.ncbi.nlm.nih.gov/articles/PMC9981148/) (1), [PMC6790827](https://pmc.ncbi.nlm.nih.gov/articles/PMC6790827/) (1) and [PMC8078707, Table 4 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8078707/) (`146`, joint witness `B = -0.2551, SE = 0.3017 → OR = 0.774839 → 0.775 → 0.78`, `CI 0.42894–1.39966 → 0.43–1.40`).
  - **Compatible with 2-unit coding (4 flags):** [PMC9596246, Table 4 rows 5–8](https://pmc.ncbi.nlm.nih.gov/articles/PMC9596246/) (`110–113`): all 4 rows admit joint `(B, SE)` witnesses for `exp(2B)`, `exp[2(B ± 1.96·SE)]` and `Wald = (B/SE)²` (`(0.2016061, 0.13224693)`, `(0.2272079, 0.09638362)`, `(0.3684997, 0.10457101)`, `(0.5398762, 0.10857405)`); actual coding is not asserted. Row 3 (`Gender`) is consistent with a one-unit contrast.
  - **Sum-to-100.0% / sub-part balancing (4 flags):** [PMC6966115](https://pmc.ncbi.nlm.nih.gov/articles/PMC6966115/) (`013`, Stage I–IV `16.8 + 29.8 + 24.5 + 28.9 = 100.0%`), [PMC5471959](https://pmc.ncbi.nlm.nih.gov/articles/PMC5471959/) (`024`, sum of rounded sub-parts `82.4% + 5.9% = 88.3%`), [PMC9810939](https://pmc.ncbi.nlm.nih.gov/articles/PMC9810939/) (`074`, `76.9% + 19.3% + 3.8% = 100.0%`) and [PMC9248198](https://pmc.ncbi.nlm.nih.gov/articles/PMC9248198/) (`149`, exact largest-remainder `65.5 + 24.1 + 10.4 = 100.0%`).
  - **Zero-padded display (2 flags):** [PMC7835625](https://pmc.ncbi.nlm.nih.gov/articles/PMC7835625/) (`104–105`, `3.10%`, `6.50%`).
  - **Zero-padded 3-decimal `0.000` (1 flag):** [PMC6210139, Table 9 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6210139/) (`095`, all 7 small values print `0.0000` while nonzero values print 3 decimals [`0.008`, `0.588`], consistent with nearest 3-decimal `0.000` from `Wald = 13.835` [`p = 0.000185`] padded with an extra trailing zero).
- **Other notable discrepancies:** [PMC8345675](https://pmc.ncbi.nlm.nih.gov/articles/PMC8345675/) (`003–004`, E group `11/8/2 = 21`, weighted grade `33/21 = 1.5714` vs `1.62`; `50%/9.1%` fit `22` while `38.1%` fits `8/21`), [PMC9244711](https://pmc.ncbi.nlm.nih.gov/articles/PMC9244711/) (`025`, `52/211 [19.40%]` vs header `n = 268` giving `19.40%`), [PMC8105542](https://pmc.ncbi.nlm.nih.gov/articles/PMC8105542/) (`043`, displayed means `t = 0.29052, P = 0.77188 [df = 130]`, printed `t = 1.45, P = 0.015`), [PMC9403689](https://pmc.ncbi.nlm.nih.gov/articles/PMC9403689/) (`044`, printed `t = 0.845, P = 0.39918 [df = 188]`, displayed means `t = 0.70256, P = 0.48320` vs `0.126`), [PMC8781464](https://pmc.ncbi.nlm.nih.gov/articles/PMC8781464/) (`096–097`, Fisher exact `2/23 vs 6/29 = 0.277666` matches printed `0.278` and rows `59–61` sex totals), [PMC9361075](https://pmc.ncbi.nlm.nih.gov/articles/PMC9361075/) (`098`, Group U header `n = 9`), [PMC8209333](https://pmc.ncbi.nlm.nih.gov/articles/PMC8209333/) (`114`, Methods specifies two-tailed, `n = 20/19, df = 37`: printed `t = 0.699` gives `p2 = 0.48892`, half `0.24446`; displayed means pooled `|t| = 0.69416, p2 = 0.49192`; abstract repeats `0.248`, null unchanged), [PMC9566039](https://pmc.ncbi.nlm.nih.gov/articles/PMC9566039/) (`160`, prose confirms `29/10` [`N = 39 → 74.36%`], printed `67.4%` unexplained) and [PMC8119406](https://pmc.ncbi.nlm.nih.gov/articles/PMC8119406/) (`165–167`, cohort `14 + 7,280 + 2,646 = 9,940`, `3/14 = 21.43%`).
- **Comments only (2 articles via PubMed; no retractions, errata or expressions of concern):** [PMC7318580](https://pmc.ncbi.nlm.nih.gov/articles/PMC7318580/) (PMID 32074408, `023`, `CommentIn` PMID 32203644) and [PMC7598769](https://pmc.ncbi.nlm.nih.gov/articles/PMC7598769/) (PMID 33129663, `021`, `CommentIn` PMID 33183508).
- **Second versions (4 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC8441896](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441896/), [PMC9517979](https://pmc.ncbi.nlm.nih.gov/articles/PMC9517979/), [PMC9533980](https://pmc.ncbi.nlm.nih.gov/articles/PMC9533980/) and [PMC9845099](https://pmc.ncbi.nlm.nih.gov/articles/PMC9845099/) are table-identical between versions 1 and 2; all flagged values persist unchanged.

## Verification

Checked 29 December 2026 Eastern time against the masked export `0e21c5c2018efc6853826083d345acbdad912f27`. All 58 archived version 1 XML digests match the inventory. PubMed returned records for all 58 articles (no missing PMIDs). Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 180000 185000 broad-review-180000
```
