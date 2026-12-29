# How much did children's asthma scores vary between visits?

[Thangavel et al. (2025)](https://doi.org/10.4103/jfmpc.jfmpc_3_25) studied 56 children who completed two visits. [Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12296371.1/PMC12296371.1.pdf) reports an average increase of 4.49 points on the Asthma Control Test (ACT), with a standard deviation of 0.27. **Whole-number paired scores cannot give that combination.** The FEV₁ and FeNO rows also have unusually small change SDs, but their reported values remain mathematically possible.

## A lower bound that survives missing scores

The paper describes age-specific questionnaires. Both the [childhood and adolescent forms](https://med.stanford.edu/content/dam/sm/ppc/documents/General_Primary_Care/Asthma_Control_Test.pdf) sum whole-number item scores. A difference between two such totals is an integer even if the questionnaires differ.

Let D be a child's change and m the mean. For every integer D, (D − 4)(D − 5) ≥ 0. Averaging and subtracting m² gives a variance of at least (m − 4)(5 − m) with the population divisor. The sample divisor increases the bound. Allowing the full rounding interval 4.485–4.495 gives an SD of at least √(0.485 × 0.515) = **0.49977**. Even the top of the printed SD interval, 0.275, falls short.

This holds for any number of complete pairs. There is also a denominator check. With 56 children, 18.77 can come from a total of 1,051, but neither 23.26 nor 4.49 can come from an integer total rounded to two decimals. Among sample sizes from 2 to 56, only 35, 39, 43, 47 and 53 can give all three means together. None removes the SD bound.

Those five smaller samples also fail a separate check on the second visit. For n integer scores totaling S with sample SD s, the sum of squares S²/n + (n − 1)s² must be an integer. For example, at n = 53 the only total giving 23.26 is 1,233. With s between 1.3125 and 1.3135, the sum of squares lies between 28,774.27 and 28,774.42. None of the five sample sizes permits an integer sum of squares. This test uses the table's precision. The Results give 23.3 ± 1.318 for visit two, compared with 23.26 ± 1.313 in Table 1, and repeat the same change.

Fractional scoring, imputation or a difference between separate group averages could change the interpretation. A standard error would also require a different label. The table specifies mean ± SD and the article does not supply a transformation or measure-specific pair counts.

## Correlations implied by the SDs

For the same pairs and SD convention at both visits, the change variance is a² + b² − 2rab, where a and b are the visit SDs and r is the within-child correlation **between visits for the same measure**. These correlations differ from the paper's comparisons between measures.

| Table 1 row | Visit 1 SD | Visit 2 SD | Change SD | Implied r at printed values | Minimum r allowing rounding, approximately |
|---|---:|---:|---:|---:|---:|
| ACT | 1.58 | 1.313 | 0.27 | 0.999612 | 0.998249 |
| Exhaled nitric oxide (FeNO) | 33.26 | 14.57 | 18.69 | 1 | 0.999422 |
| FEV₁ | 14.44 | 11.67 | 2.77 | 1 | 0.999754 |
| FVC | 16.435 | 10.997 | 13.394 | 0.585507 | — |
| FEF₂₅–₇₅ | 20.39 | 13.413 | 22.327 | 0.177640 | — |

For each flagged row the minimum occurs at the lowest first SD and the highest second and change SDs, allowing half a unit in the last printed digit. The visit SD difference reproduces the first three change SDs to displayed precision. That pattern alone cannot establish the calculation used. Different subsets at the two visits would also break the paired identity.

## Effect on the comparison

A sensitivity check uses only the printed changes and marginal SDs, assuming 56 complete pairs. The change SD cannot exceed a + b. Using that upper bound and allowing rounding, the absolute paired t statistic exceeds 11.57 for ACT, 3.36 for FeNO and 2.43 for FEV₁. All exceed the [two-sided 5% critical value of 2.004 for 55 degrees of freedom](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3672.htm). This check treats means as continuous summaries and does not resolve the ACT inconsistency. The Methods allow a signed-rank test as well. Neither the exact P values nor the reported associations between measures can be recovered from these marginals.

Checked the PDF and [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC12296371.1/PMC12296371.1.xml) on 29 December 2026 UTC. No linked correction appeared in [Europe PMC](https://europepmc.org/article/MED/40726673) or the [Crossref update search](https://api.crossref.org/works?filter=updates%3A10.4103%2Fjfmpc.jfmpc_3_25&rows=1). This follows up [REV5000-54 through 56](../../fulltext/review-5000/adjudications.csv).

Run `python -B check.py` here. Append the downloaded XML path to verify its digest and all five rows. The checks use aggregate data only.
