# Broad full-text review, records 245,001–250,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 129 flags in 48 articles, including 5 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 33 | 17 | 3 | 53 |
| Plausible rounding or denominator explanation | 0 | 10 | 8 | 0 | 18 |
| Screening mismatch | 0 | 25 | 33 | 0 | 58 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 68 | 58 | 3 | 129 |

The article counts in those four scope categories are 0, 31, 14, 3, respectively. At least one discrepancy appears in 35 articles. Multiple flags can refer to one row. Claim tags identify 3 flags bearing on primary claims and 18 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

No flag concerns a standalone asthma variable. The [family comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC7493374/) has an unflagged asthma row in Table 3 (row 30). The [follow-up cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC8113108/) combines asthma with COPD in Table 1 (row 27), separate from flags 008–010. Two other flagged tables mention asthma in footnotes, outside the flagged cells.

## Effect estimates and their intervals

**[Childhood pneumonia](https://pmc.ncbi.nlm.nih.gov/articles/PMC3684098/) (054–059).** Table 6 pairs regression coefficients with odds ratios and intervals. Tables 3–5 permit separate crude comparisons. For each row below, a and b are the respective counts with the characteristic among 81 children with hypoxaemia and 339 without. The crude OR is a(339−b) / [b(81−a)].

| Table 6 row | a, b | Crude OR | Reported OR | exp(β) | Geometric midpoint of limits |
|---|---|---:|---:|---:|---:|
| 2, age 2–11 months | 41, 127 | 1.711 | 1.711 | 1.605 | 1.604 |
| 3, heart failure | 21, 32 | 3.358 | 3.358 | 0.823 | 0.822 |
| 4, head nodding | 28, 53 | 2.851 | 2.851 | 1.721 | 1.722 |
| 5, grunting | 49, 77 | 5.210 | 5.210 | 4.137 | 4.137 |
| 6, cyanosis | 16, 1 | 83.200 | 83.200 | 43.164 | 43.170 |
| 7, cardiomegaly | 4, 3 | 5.818 | 5.812 | 0.230 | 0.230 |

Five displayed ratios reproduce crude calculations. All six intervals center approximately on exp(β) on a log scale. The abstract and Results identify grunting and cyanosis as independent predictors using the displayed ratios. Using exp(β) would change their magnitudes, while these same two rows would still have intervals excluding one. The table is compatible with a mixture of crude and adjusted estimates. The fitted output and exact contrasts are unavailable.

**[Spinal structural damage](https://pmc.ncbi.nlm.nih.gov/articles/PMC5956108/) (060).** Table 3, row 7 gives an IL-31 odds ratio of 0.587 with limits 0.917–0.979. Results gives 0.948, close to their geometric midpoint of 0.94749. The tenth root of 0.587 is 0.94812, but both descriptions specify a 10 pg/mL increase. Even the tenth root of 0.5865 (0.948040) exceeds the maximum midpoint under nearest rounding of both limits (0.947994 as an upper bound). A unit change alone would not reconcile all entries under log symmetry.

**[Age-adjusted breast cancer comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC5522378/) (124).** Table 2, row 6 gives −1.603 and SE 0.606, implying OR 0.201 and two-sided Wald P = 0.00816. The interval 0.0955–1.0282 instead implies a log midpoint of −1.16041 and SE 0.60625 under symmetric 95% log-Wald limits. Those give OR 0.31336 and P = 0.05561, consistent with the table’s ratio and P and with the P repeated in Results. The readings fall on opposite sides of 0.05. This calculation does not establish which coefficient was fitted.

## Interval order and precision

All nine ratios in [Table 4 of the high-altitude COVID-19 study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8130933/) (064–072) fall between their endpoints. The table consistently puts the upper endpoint first, as does the Results paragraph for rows 2, 3, 5, 7, 8 and 10. The ordering flags are screening mismatches. Two separate checks depend on additional assumptions.

- **Hypertension, row 3.** Table 1, row 16 gives 17/43 among symptomatic patients and 3/24 among asymptomatic patients. This gives crude OR 4.577 and log SE 0.692. Adjustment can change the estimate. With a unit binary predictor, intercept, independent observations, ordinary unweighted logistic likelihood and conventional information-based SE, each weight is at most ¼. After intercept adjustment, information is at most one quarter of the centered predictor sum of squares. Thus SE ≥ 4/√67 ≈ 0.489, or 2√(67/(20 × 47)) ≈ 0.534 using the margins. Restricting to a subset cannot increase the centered sum of squares. The table gives SE 0.005, and the interval 1.003–1.023 permits at most 0.005289 from its log width even allowing half a last digit. Predictor coding, scale and the fitted analysis require clarification.
- **Lactate dehydrogenase, row 10.** If 1.001–1.010 are nearest-rounded 95% log-Wald limits, SE ≤ ln(1.0105/1.0005)/(2 × 1.959964) ≈ 0.00253714. The lower limit then requires z ≥ 1.959964 + ln(1.0005)/SE, giving two-sided P ≤ 0.03101 versus 0.033 printed. Both are below 0.05. Other tests, intervals or rounding conventions could differ.

## Checks against other entries

- **Anxiety at six months (010).** In [Table 3, row 17](https://pmc.ncbi.nlm.nih.gov/articles/PMC8113108/), 79/143 is 55.2% against 45% printed. The complement 64/143 gives 44.8%, sums with 64/137 to the 128/280 overall in Results and gives Pearson P = 0.742 versus 0.74 reported. The literal counts give P = 0.154. The alternative is illustrative.
- **Quality of life (077–078).** [Tables 3 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4453882/) and Results repeat two t and P combinations. Assuming 20 complete pairs, t = −0.16 gives two-sided P = 0.875 against 0.58. For the between-group emotional role comparison, t = 1.83 on 38 df gives P = 0.0751 against 0.05. Table 2 gives post means 46.56 and 30.58, each with SE 6.16, supporting t ≈ 1.83 for independent groups. The time-by-group test is distinct.
- **Count notation.** In [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5336701/) (096–120), dividing the first count by the sum matches 24 of 25 percentages. For 101, 10/29 gives 34.48% against 33.33%. The three groups 11/30, 13/30 and 10/29 give Pearson P = 0.76549 versus 0.765 printed. In contrast, [Table 4, row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7351042/) (092) uses total then affected, so 253/301 gives the stated 84.1%.
- **Mixed effects (029–030).** In [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8057420/), all six rows allow truncation of the SE to three decimals and nearest rounding of coefficient and statistic. This does not resolve the separate unflagged second intercept, where t = 2.735 gives a two-sided normal P about 0.00624, above the reported P < 0.001.

## Source limits

Version 1 XML hashes matched for all 48 articles. The only listed second version, [PMC7358999](https://pmc.ncbi.nlm.nih.gov/articles/PMC7358999/), has matching table text. Flag 001 overlaps [LB-0721](../listed-broad/adjudications.csv) and counts once across versions. PubMed returned 48 records on 29 December 2026 with one [linked comment](https://pubmed.ncbi.nlm.nih.gov/33097080/) and no linked correction or retraction. Later or unlinked updates may exist.

Review was confined to aggregate Tables 4 and 6 of [PMC8797989](https://pmc.ncbi.nlm.nih.gov/articles/PMC8797989/) and aggregate Tables 3 and 4 of [PMC7409595](https://pmc.ncbi.nlm.nih.gov/articles/PMC7409595/). The decisions for those two articles address table arithmetic and layout only.

Verify the flag keys and source references from the repository root.

    python3 -B research/fulltext/verify_reviews.py broad 245000 250000 broad-review-245000
