# Rounding in the biologics regression table

29 December 2026 · [Printed values and checks](rows.csv) · [Calculation](check.py)

Eight of nine rows in [Supplementary Table 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC9066086.1/apa-12-e13-s002.xls) fit a common two-sided Wald calculation after rounding. The ninth misses by about 0.000041 in p. **Rounding twice can account for the difference.** All 11 rows in [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/#T4) pass the same direct rounding check.

## Why one row is close

Model 4, cells E8–G8, reports an odds ratio of 13.8 for the absolute eosinophil count indicator, a 95% interval of 0.9–223 and p = 0.07. Allowing half a unit in each last printed place, the compatible Wald p range is 0.063562–0.064959. Direct rounding to 0.07 requires at least 0.065.

For example, unrounded limits of 0.852 and 223 give an odds ratio of 13.7839 and p ≈ 0.06472. Reporting that p to three decimals gives 0.065. Rounding again to two gives 0.07 with ties upward or 0.06 with ties to even. The reported and calculated values stay above the study’s 0.05 threshold. This example illustrates a possible explanation. We have no unrounded output or record of the rounding sequence.

## Scope and reproduction

The [pilot](../README.md) screened this [existing workbook](../triage.csv#L25). This follow-up checks individual rows of its two regressions on biologic treatment. The main table combines biologic treatment and bronchial thermoplasty. S2 does not specify how the thermoplasty group enters the comparison. We did not refit the models. The [erratum](https://pmc.ncbi.nlm.nih.gov/articles/PMC9669461/) concerns a society name.

The check assumes the odds ratio, limits and p come from one coefficient and standard error, with symmetric 95% limits on the log scale and a two-sided normal test. For each feasible pair of limits, the odds ratio is their geometric mean. The standard error is the difference between their natural logarithms divided by twice the 97.5th percentile of the standard normal distribution. Other interval or test methods could give different values. The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/) describes logistic regression without specifying that combination. This comparison does not establish a regression error.

Run `python3 -B check.py` here for the arithmetic. To compare against retained sources, add `--workbook FILE` for the original spreadsheet or `--article FILE` for the Europe PMC XML of PMC9066086.1. Both optional checks require the exact file hashes in the script.
