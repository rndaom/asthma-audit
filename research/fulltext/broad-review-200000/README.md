# Broad full-text review, records 200,001–205,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 170 flags in 62 articles, including 14 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 44 | 36 | 14 | 94 |
| Plausible rounding or denominator explanation | 0 | 13 | 16 | 0 | 29 |
| Screening mismatch | 0 | 12 | 1 | 26 | 39 |
| Unresolved | 0 | 0 | 8 | 0 | 8 |
| Total | 0 | 69 | 61 | 40 | 170 |

The article counts in those four scope categories are 0, 29, 22, 11, respectively. At least one discrepancy appears in 50 articles. Multiple flags can refer to one row. Claim tags identify 6 flags bearing on primary claims and 18 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Clinical asthma variables

Four flags in three articles concern separate asthma variables. The two trial cells refer to one secondary outcome.

- **[Anticoagulation, Table 1 row 17](https://pmc.ncbi.nlm.nih.gov/articles/PMC8902052/) (010).** The bivalirudin group has 1/23 with asthma. Rounding 4.3478% to 4.35% and then half up to tenths gives 4.4%. The same calculation fits rows 16, 23 and 25. Comparing 1/23 with 2/60 gives Pearson P = 0.825, compatible with 0.8. Expected counts are small and two-sided Fisher P = 1.
- **[Twin pregnancies, Table 1 row 29](https://pmc.ncbi.nlm.nih.gov/articles/PMC6305379/) (031).** The younger group has 10/29, or 34.48%, versus 15.9% printed. The comparator has 29/154 (18.83%). No whole number out of 29 yields 15.9% at one decimal. The counts give two-sided Fisher P = 0.0814, consistent with the reported 0.08. Using the printed percentage instead of the count would reverse the descriptive ordering.
- **[Eczema prevention trial, Table 3 row 22](https://pmc.ncbi.nlm.nih.gov/articles/PMC4215350/) (089–090).** The row covers all reported asthma, with or without professional diagnosis. Table 3 gives 23/171 (11.9%) and 20/179 (10.0%), OR 1.2 (0.63–2.3), P = 0.57. The counts allow two readings.

| Reading | Intervention | Placebo | Crude OR (95% CI) | Pearson P |
|---|---:|---:|---:|---:|
| Printed fractions | 23/171 (13.45%) | 20/179 (11.17%) | 1.235 (0.652–2.342) | 0.517 |
| Second figures treated as noncases | 23/194 (11.86%) | 20/199 (10.05%) | 1.204 (0.638–2.271) | 0.566 |

The second reading comes closer to the published comparison. It does not reproduce every entry. In particular, 20/199 = 10.05025% rounds to 10.1%. After excluding the asthma cells and the flagged wheezing cell, 40 fractions report a percentage to one decimal in the two treatment columns. Of those, 39 match direct rounding and 4/151 (row 15) matches two-step rounding. All 22 that distinguish direct nearest rounding from truncation use nearest rounding. The intended asthma denominators remain uncertain. Both comparisons give P above 0.05.

Row 25 concerns wheezing without symptoms of viral infection (091), a separate outcome. The printed placebo fraction 55/171 gives 32.16%. With 226 as in neighboring rows, 55/226 gives 24.34%. Against 50/214 this reproduces the published OR 0.95 (0.61–1.47) and P = 0.81. These calculations use independent groups, uncorrected Pearson tests and log-Wald intervals.

**[Rhinosinusitis, Table 2 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC1343550/) (057)** concerns low FEV1/FVC. Clinical asthma is a different row. Results gives 75% in the aspirin-sensitive polyp group, matching 9/12. The table gives 83%, which would fit 10/12. Against 9/22 in the other polyp group, two-sided Fisher P changes from 0.0796 to 0.0297 between these readings. The table prints P below 0.05. This comparison does not determine the intended count.

## Checks on reported effects

**[COPD, Table 3 row 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5238810/) (134).** The smoking coefficient of 0.101 gives exp(0.101) = 1.106, versus the OR of 1.011 in Table 3 and Results. A hypothetical coefficient of 0.0109 and SE of 0.0025508 reproduce the displayed SE, Wald χ² of 18.260, OR and limits of 1.006–1.016 at printed precision. This example does not establish a corrected coefficient.

Table 2 gives smoking as yes/no in 120 cases and 481 controls. For a binary predictor one unit apart under ordinary unweighted independent logistic regression with intercept and conventional inverse-information SE, each observation has weight at most 1/4. Centering the predictor gives a sum of squares at most n/4. Adjusting for other terms can only reduce information, so SE must be at least 4/√601 = 0.1632. With 120 cases and 481 controls, the intercept score equation fixes the sum of fitted probabilities at 120 under a finite ordinary fit on those observations. Concavity bounds the sum of weights by 120 × 481 / 601, giving the stronger floor 2√(601/(120 × 481)) = 0.2041. The printed 0.003 falls below both bounds. By comparison, the separate binary counts in Table 4 give crude OR (65 × 318)/(55 × 163) = 2.306 and log-OR SE 0.2070. Methods also defines a smoking index. A different scale, design or variance estimator could change the comparison. This check does not test the separate interaction estimate.

**[Pressure injury, Table 4 rows 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8532509/) (101–102).** Results and the abstract give the ORs and P values shown in the table. The printed COPD coefficient and SE (0.982, 0.485) give OR 2.670 and Wald P = 0.0429, near the MODS entries one row below. The MODS pair (0.343, 0.083) gives OR 1.409 and P below 0.001, near the Braden score entries. Taking the absolute coefficients from the BMI and Braden rows with their respective SEs reproduces the COPD and BMI ORs and P values to displayed precision. Table 2 gives MODS in 10/41 versus 32/380. Under the same binary logistic assumptions, 4/√421 = 0.1949 rules out SE 0.083 for this term. The candidate SE of 0.485 clears this necessary bound. This pattern suggests possible row displacement and contrast reversal. The regression output would be needed to assign the estimates.

Other flags bearing on primary claims concern the FEF200–1200 test in [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5225322/) (001), the MMSE odds ratio in [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10169483/) (055), the shock reference line in [Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8410411/) (104), and the irritable bowel syndrome estimate in [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8575674/) (164). In the shock table, the interval appears beside the reference value, but the abstract pairs it with 0.016 and the discussion identifies absence of shock as the comparison. For recurrence in [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8486058/) (144), 12.9 lies outside 0.44–4.66. If those limits are on the log scale, their midpoint is 2.55 and exp(2.55) = 12.81. The implied two-sided Wald P near 0.018 fits the abstract threshold of 0.02 but would truncate to the table’s 0.01. Neither a log scale nor truncation was established.

## Interpretation limits

- [Anion gap, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9107697/) (060–084) places log coefficients between the odds ratios and their intervals. Matching the correct columns resolves all 25 flags.
- [Path analysis, Tables 6 and 7 in XML order](https://pmc.ncbi.nlm.nih.gov/articles/PMC9444892/) (047–054) may pair standardized coefficients with SEs on another scale. For H1, t × SE / β ≈ 0.801 is close to the ratio of construct SDs in Table 4 (1.061/1.309 ≈ 0.811). For H3 the corresponding numbers are 1.110 and 1.033. The reported R² values of 0.539 and 0.664 match the squared H4 and H5 coefficients (0.734² and 0.815²), supporting a standardized interpretation for those single paths. This does not identify the corresponding SE scales. Descriptive SDs need not equal latent variable SDs, and the interaction SDs are unavailable. All eight probabilities fit the printed statistics under a normal reference, but the source does not resolve the scales.
- **Retracted.** The [publisher notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC10567486/) (PMID 37829430) for the [sleep apnoea study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8486548/) (162) describes concerns about the publication process and the reliability of the article. The arithmetic check concerns its printed table only.

## Verification

Checked 29 December 2026 Eastern time. All 62 version 1 XML hashes match the inventory. PubMed returned all 61 records with a PMID. [The path analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9444892/) lacks a PMID in the XML. PubMed links comments on [PMC10627308](https://pmc.ncbi.nlm.nih.gov/articles/PMC10627308/) ([38035698](https://pubmed.ncbi.nlm.nih.gov/38035698/)) and [PMC7264560](https://pmc.ncbi.nlm.nih.gov/articles/PMC7264560/) ([32371101](https://pubmed.ncbi.nlm.nih.gov/32371101/)). Their contents were not assessed. The two available versions of PMC7264560 and [PMC9878039](https://pmc.ncbi.nlm.nih.gov/articles/PMC9878039/) have matching table text within each article. This check is limited to the archived versions and PubMed links. Europe PMC and Crossref were not queried.

From the repository root, verify the flags, locations and hashes against the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 200000 205000 broad-review-200000
```
