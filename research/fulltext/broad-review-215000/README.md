# Broad full-text review, records 215,001–220,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 175 flags in 53 articles, including 8 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 75 | 30 | 17 | 122 |
| Plausible rounding or denominator explanation | 0 | 13 | 5 | 0 | 18 |
| Screening mismatch | 0 | 8 | 0 | 22 | 30 |
| Unresolved | 0 | 4 | 0 | 1 | 5 |
| Total | 0 | 100 | 35 | 40 | 175 |

The article counts in those four scope categories are 0, 22, 19, 12, respectively. At least one discrepancy appears in 44 articles. Multiple flags can refer to one row. Claim tags identify 13 flags bearing on primary claims and 42 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Asthma and the version overlap

The sole flag on a standalone asthma variable is 098, a baseline condition in [a COVID-19 diagnostic study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9083481/). Printed Table 1 (XML table 2, row 15, cell 4) gives 4/28 as 15%, versus 14.29%. The three groups total 81/458 against 61/459 overall. This is the same cell as [LB-0547](../listed-broad/adjudications.csv) in version 2. Count it once across versions. The [earlier comparison](../listed-broad/README.md) also checks the two groups identified in the footnote. The counts do not establish a corrected value or a change in diagnostic accuracy.

## Conditional checks in two respiratory studies

### [28-day mortality after COPD exacerbation](https://pmc.ncbi.nlm.nih.gov/articles/PMC8242126/) (050–088)

Tables 3 and 4 show logistic coefficients, standard errors, Wald statistics, P values and odds ratios. The following checks assume one-unit contrasts, exp(B) for the odds ratio and (B/SE)² on one degree of freedom for the Wald test.

- Table 1, rows 7–8 give 38 deaths among 338 current or former smokers and 10 among 195 never-smokers. An ordinary unweighted univariate fit on those counts gives OR = (38 × 185)/(300 × 10) = 2.343, B = 0.852 and SE = √(1/38 + 1/300 + 1/10 + 1/185) = 0.3675. Table 3, row 3 gives B = 0.37, SE = 0.33 and OR = 1.27 (0.56–3.04). Those coefficients imply OR = 1.448 and P = 0.262. The printed Wald statistic 1.04 gives P near 0.308, also different from 0.015. These alternatives cross the P < 0.05 threshold used for selecting variables. The counts assume the same coding and complete cohort.
- Table 4, rows 7–8 address the main adjusted findings. For the neutrophil-to-lymphocyte ratio (NLR), B = 1.22 and SE = 0.52 imply OR = 3.387, Wald = 5.504 and P = 0.0190, versus 3.87, 52.28 and P < 0.001. For the platelet-to-lymphocyte ratio (PLR), 2.15 and 0.58 imply OR = 8.585, Wald = 13.741 and P = 0.00021, versus 3.45, 33.89 and 0.005. Both recalculated P values remain below 0.05. The intended estimates and adjustments cannot be recovered from the discrepancies.
- With complete groups of 485 and 48, the Table 1 subgroup means imply overall NLR 9.105 and PLR 218.474 (rows 22–23), versus 9.02 and 220.99. For the death group, Table 2 rows 4–5 show NLR 15.12 ± 12.99 at admission and 18.98 ± 24.34 after 7–10 days. Methods specify paired t tests and Results report P < 0.001. If these means and sample SDs summarize the same pairs, the SD of differences is at least the absolute difference between the SDs. Allowing for rounding and at most 48 pairs gives |t| ≤ 3.87√48 / 11.34 ≈ 2.3644, hence two-sided P at least about 0.0222 on at most 47 degrees of freedom. Different subsets, scales or summaries could change these checks.

### [28-day survival with and without extracorporeal carbon dioxide removal](https://pmc.ncbi.nlm.nih.gov/articles/PMC8569780/) (142–147)

Table 1, row 19 separates survivors and deaths with a slash. Five flags read that as a fraction. For COPD controls the displayed 11 and 94 do not sum to 207. Table 2, row 5 supplies 113 and 94, matching both 55% survival and the control totals. Using Table 2, rows 2–7 and independent groups gives the following two-sided comparisons. Methods specify chi-square comparisons of proportions. Pearson values omit continuity correction and Fisher values are sensitivity checks.

| Group | Survival with intervention | Control survival | Printed P | Pearson P | Fisher P |
|---|---:|---:|---:|---:|---:|
| Overall | 51/75 | 187/320 | 0.025 | 0.1277 | 0.1496 |
| COPD | 32/49 | 113/207 | 0.036 | 0.1735 | 0.2011 |
| ARDS | 19/26 | 74/113 | 0.042 | 0.4583 | 0.4991 |

All three printed odds ratio intervals include one. Figure 2 describes a separate 1:1 matched analysis with 31 per group. Table 4, row 3 gives 136 survivors and 109 deaths among controls, whereas rows 5 and 7 give 10 + 2 survivors and 10 + 9 deaths. With complete within-subgroup pairs, the survival differences of 15−10 and 6−2 set minimum two-sided exact McNemar P values of 0.0625 and 0.125, versus 0.016 and 0.021. The minima occur when all discordant pairs favor the same group. Pair assignments are unavailable and this check does not assume the authors used McNemar’s test. Neither comparison establishes a treatment effect.

## Other decisions

- [Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8727098/) (038) reports t = 1.90429 and P = 0.036491. A one-sided t test with 18 degrees of freedom reproduces that value. A two-sided test gives 0.072982. The text calls the result significant but leaves the tail unclear. Tenfold validation alone does not establish the reference distribution.
- [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6431757/) (044–047) lists beta-blocker coefficients whose exponentials differ from the corresponding odds ratios. Methods mention shrunken coefficients for the final score. Whether the table combines different stages of estimation remains unresolved.
- [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9545919/) (154–172) appears to combine standardized slopes with original-unit SEs. Under that interpretation |t × SE × SD(predictor) / beta| estimates the outcome SD. Using the baseline SDs gives approximately 3.93 and 4.26 in rows 10–11, 5.92 and 5.85 in rows 18–19, and 1.75 and 1.80 in rows 24–25. These within-block comparisons support a scale explanation. Rounding and sample differences limit precision.

## Coverage and verification

Checked 29 December 2026, Eastern time. All 53 first-version XML hashes matched. Versions 1 and 2 of PMC7888754, PMC9083481 and PMC9514976 have identical table text. PubMed returned all 52 available PMIDs. PMC11664321 lacked a PMID in the source XML. The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9645814/) to [the emergency attendance study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9467376/) addresses hospital admissions in Figure 3. Flag 152 concerns Table 2. Three records link comments whose contents were outside this review. No linked retraction appeared in the returned records. Other updates may exist.

From the repository root, check the flag keys, locations and references against the inventory.

```sh
python3 -B research/fulltext/verify_reviews.py broad 215000 220000 broad-review-215000
```
