# Broad full-text review, records 120,001–125,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 248 flags from 70 articles, including 8 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV120000-001 through BREV120000-248.

| Outcome | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|
| Numerical or table discrepancy | 40 | 49 | 23 | 112 |
| Column or scale mismatch in screening | 11 | 92 | 9 | 112 |
| Plausible denominator or rounding explanation | 8 | 12 | 0 | 20 |
| Unresolved | 0 | 4 | 0 | 4 |
| Total | 59 | 157 | 32 | 248 |

Of the 70 articles, 21 concern respiratory or allergy topics, 36 mention asthma incidentally in the XML text and 13 are other broad matches with no asthma mention. None is a direct asthma study, and none of the flags concerns a clinical asthma variable. Fifty-seven articles have at least one discrepancy among the selected entries. These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- [Osteoporotic vertebral re-fracture study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11389243/) (2 flags) lists trauma with `B = 0.414`, `SE = 0.258`, `Wald = 2.567`, `P = 0.029`, `OR = 3.512 (0.912–2.508)`. Both `exp(0.414) = 1.51286` and the Wald 95% interval `(0.91240, 2.50849)` agree with `B` and `SE`, while `chi2(1)` for `Wald = 2.567` gives `P = 0.10911`. The abstract reports trauma as a significant risk factor (`P = 0.029, OR = 3.512`), whereas Results assigns `OR = 3.512 (0.912–2.508), P < 0.029` to mental abnormalities and reports trauma as `RR = 1.36 (1.19–1.56), P < 0.001`. Note Table 1 crude trauma counts give `OR = 5.59`; the true adjusted trauma estimate remains uncertain.
- [Pulmonary tuberculosis nutrition score study, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11671349/) lists `NRS-2002` with `beta = -0.491`, `OR = 0.612 (4.961–39.161), P < 0.0001`. Both Abstract and Results repeat `OR = 0.612 (95% CI: 4.961–39.161, p < 0.0001)` as an independent predictor of unfavorable outcomes, with point estimate and interval on opposite sides of `1`, leaving the effect direction unclear.
- [COVID-19 ICU admission study, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC12460181/) reports obesity with `B = 4.641`, `SE = 1.047`, `Wald = 19.668`, `AOR = 66.736 (12.723–350.066)`. While `(4.641/1.047)^2 = 19.649` corroborates `Wald = 19.668` within rounding, `exp(4.641) = 103.65` differs from `66.736` (which matches the interval geometric mean `66.737`). The abstract cites `OR = 66.7, p < 0.001`, and Results cites `66.736` plus a separate post hoc Firth penalized model `OR = exp(3.697), CI [11 to 228]`, leaving exact magnitude uncertain.
- [Metabolic syndrome study, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC10523223/) (3 discrepancy flags, 3 `<`-omission rounding flags) displays three `exp(B)` mismatches: hypertension (`exp(2.08) = 8.00` vs `5.09 [3.15–14.91]`, Results), smoking and drinking (`exp(2.94) = 18.92` vs `8.99 [5.74–21.72]`, Results) and obesity/abdominal obesity (`exp(3.75) = 42.52` vs `17.67 [14.45–25.33]`, Abstract [interval `14.5–25.3`] and Results). All three printed intervals are asymmetric around both the printed odds ratio and `exp(B)`. Results explicitly writes `P < .001` for all three rows; the abstract also writes `P < .001` for obesity/abdominal obesity.
- [ART duration study, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9242666/) reports a reversed 95% interval for `ART duration > 36 months`: `AOR 8.7 (6.4, 4.2), P < 0.001`. The abstract cites `AOR 8.7, P < 0.001` without quoting the interval limits.

## Alternative explanations, notices and versions

- Screening column or unit mismatches (`112` flags) are led by 91 HPLC-MS2 cells across 26 rows in [PMC10754523](https://pmc.ncbi.nlm.nih.gov/articles/PMC10754523/) (`tR`, `m/z` and `ppm` columns read as P values), 9 phosphorus `P` cells across 2 rows in [PMC12249502](https://pmc.ncbi.nlm.nih.gov/articles/PMC12249502/), 3 phosphorus `P` correlation cells across 3 rows in [PMC10798295](https://pmc.ncbi.nlm.nih.gov/articles/PMC10798295/), 1 phosphorus `P` cell in [PMC9380939](https://pmc.ncbi.nlm.nih.gov/articles/PMC9380939/), 4 `chi2(1)` statistics under a `t` column across 4 rows in [PMC10792925](https://pmc.ncbi.nlm.nih.gov/articles/PMC10792925/), 3 White/Other count cells in 1 row in [PMC10203309](https://pmc.ncbi.nlm.nih.gov/articles/PMC10203309/) and 1 sex-specific count pair (`91/91 (45%)` matching `(91+91)/402 = 45.27%`) in [PMC7682701](https://pmc.ncbi.nlm.nih.gov/articles/PMC7682701/).
- In [PMC8619090, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8619090/), the column heading reads `Regression Coefficient (95% CI)` while Methods describe logistic regression without stating the table scale explicitly. All five flagged intervals exclude zero: fever (`1.302 [1.126–2.032], P = 0.124`) excludes both zero and one (counted as a discrepancy), while the other four include one and remain unresolved (4 rows).
- [PMC10009880, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10009880/) prints `OR = 3.14 (1.55–6.33)` alongside `B = 1.142`, `SE = 0.359`, `Wald = 10.136`. For example, `B = 1.14249`, `SE = B/sqrt(10.136) = 0.35885508659` yields `exp(B) = 3.13456372 -> 3.135 -> 3.14` (both half-up and half-even) and 95% CI `[1.55138, 6.33337]` rounding to `[1.55, 6.33]` (counted among plausible rounding explanations).
- [PMC11242062, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11242062/) (`Smoking`) displays `beta = -16.87`, `SE = 1.95`, `p = 0.998`, `Exp(beta) = 0.890 (0.030–26.597)`. The printed coefficient, standard error, odds ratio, interval and P value are mutually incongruent; the 95% marginal smoking prevalence alone does not establish separation, and the true estimate remains uncertain.
- [PMC10152434, Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC10152434/) (3 flags) falls outside nearest-rounding bounds on all three `t` statistics (`3.084`, `4.609`, `5.592`), though truncation of displayed values remains arithmetically possible.
- [PMC11395859, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11395859/) reports `SE = 10.90, t = 4.16, P = 0.00` in both the COPD column (`Est = 45.36`) and the CHF column (`Est = -1.38`).
- [PMC10820137, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10820137/) (`GGT >= 5 ULN`) prints `40/58 (20.7%)` vs exact `68.9655%`; `40/58` repeats the row above, while neither `40` nor `12` (`20.69%`) reproduces the printed crude OR `1.03`.
- [PMC10910994, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10910994/) (`Own sheep or goat`, Male) prints `AOR 4.15 (4.20–57.02)` with heading `P (adj. P)` displaying `0.0023 (0.092)` (nominal `P = 0.0023`, adjusted `P = 0.092` per the table footnote on variables significant prior to adjustment).
- [PMC11211741, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11211741/) (`Income`) reports `t = -0.32, p = 0.710` inside a model printing `F(8,231) = 7.73`; two-sided `t(231)` gives `p = 0.7493`.
- [PMC11266824, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11266824/) (3 flags) shows uncentered intervals whose approximate log-Wald normal P values disagree sharply with the printed P values (`0.4840` vs `0.003`, `0.0033` vs `0.89`, `<0.0001` vs `0.77`).
- [PMC11854639, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11854639/) (`nonA-nonB`) displays `OR = 0.006` matching its printed `p = 0.006`, while `exp(1.536) = 4.6460` matches the interval geometric mean `4.6449`.
- A retraction covers [PMC9050245](https://pmc.ncbi.nlm.nih.gov/articles/PMC9050245/) ([PMC10356506](https://pmc.ncbi.nlm.nih.gov/articles/PMC10356506/), PMID 37476793, `doi:10.1155/2023/9826989`), whose publisher notice questions the reliability of the article without addressing the two flagged comparisons. Direct `erfc` normal P values for `T = 0.086` and `2.065` are `0.9314664` and `0.0389230` (`t(60)` two-sided `0.9318` and `0.0433`).
- PubMed linked a comment and listed no erratum or retraction for [PMC8925012](https://pmc.ncbi.nlm.nih.gov/articles/PMC8925012/) (`CommentIn` PMID 35129297).
- Four articles have a second version in the [version catalog](../../discovery/pmc/versions.csv): [PMC11600724](https://pmc.ncbi.nlm.nih.gov/articles/PMC11600724/) (Tables 1–3 edited in version 2, with all 8 flagged Table 2 entries found in rows 7, 8, 13, 24, 32, 18, 19 and 35 with identical counts and percentages), [PMC8014602](https://pmc.ncbi.nlm.nih.gov/articles/PMC8014602/), [PMC8925012](https://pmc.ncbi.nlm.nih.gov/articles/PMC8925012/) and [PMC9878028](https://pmc.ncbi.nlm.nih.gov/articles/PMC9878028/) (all tables identical between versions 1 and 2).

## Verification

Checked 28–29 December 2026 Eastern time. All 70 archived version 1 XML digests match the inventory. PubMed and Europe PMC returned records for all 70 articles. Crossref was not queried during this run because of an active rate-limit window. Additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 120000 125000 broad-review-120000
```
