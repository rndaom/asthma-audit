# Does a one-point increase double the chance of changing medicines?

The published numbers do not support that size of effect. [Al-Ahmad and colleagues](https://karger.com/mpp/article/32/6/323/863431/Omalizumab-Transitions-in-Severe-Asthma-Factors) studied 116 adults taking omalizumab in Kuwait, of whom 26 switched. Their abstract describes a doubling for every percentage point more eosinophils in sputum. Higher levels in people who switched are compatible with the group summaries. The size of the association is unresolved.

## The reported effects and their ranges

[Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10727686/#T2) identifies logistic regression. In this analysis, exponentiating a coefficient converts it to an odds ratio for a one-unit increase. A change from 7% to 8% is one percentage point. An odds ratio alone does not specify the probability of switching.

| Sputum eosinophil analysis | Coefficient | Odds ratio in table | Range printed as 95% confidence interval | Odds ratio from coefficient | Geometric center of range |
|---|---:|---:|---:|---:|---:|
| Before adjustment | 0.09 | 1.91 | 1.0350–1.1581 | 1.094 | 1.095 |
| After adjustment | 0.11 | 1.53 | 1.0316–1.2117 | 1.116 | 1.118 |

Both printed ratios lie above the upper limits printed alongside them. The Results paragraph gives a third value of 1.51 for the adjusted ratio. The coefficients imply about 9% and 12% higher odds, conditional on the stated units. These calculations cannot establish the intended or correct estimates.

- Allowing half a last digit for rounding in the coefficients and ratios, the unadjusted ratio requires a step of 6.78–7.64 percentage points. The adjusted ratio requires 3.67–4.08. No common multiplier explains the pair. Different transformations or different analyses for each column would require documentation.
- Under the additional assumption of symmetric log-scale 95% Wald intervals paired with two-sided normal tests, the interval centers and widths imply approximately 0.00158 and 0.00657. The table reports both below 0.001. Different tests or asymmetric intervals could change this comparison.
- Five other rows agree with exponentiation within rounding. For access to other biologics the coefficient of −1.56 implies 0.210, versus 0.04 in the table. Its wide printed interval includes both.

## Could missing measurements explain Table 1?

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10727686/#T1) labels its entries as means and standard deviations. One discrepancy is independent of that label. For blood eosinophils a year earlier the overall mean of 415.7 exceeds both group means, 391 and 410. No ordinary weighted average of these two groups reaches 415.7, even allowing for rounding. A different set of people or measurement times, a transcription problem or a different estimator would need clarification.

The sputum eosinophil row gives group means of 7.42 and 39.3, with a total of 16.1. With all 90 continuing and 26 switching participants the weighted mean would be 14.57. Missing measurements could change the weights. We checked all 2,225 combinations of group sizes from 2 through 90 and 2 through 26. Each input may vary by half a unit of its last printed digit. For each pair we bound the difference of means consistent with all three rounded means, then use the sample variance identity including both within-group and between-group variation.

- Under the standard-deviation label no group sizes reproduce the three sputum eosinophil means and dispersions together. This also holds for seven other rows. Age fits the full cohort and body mass index can fit a smaller subset.
- As a sensitivity check we treated all three dispersions in each row as standard errors of the mean. For sputum eosinophils one pair survives, 32 continuing and 12 switching. For example, group means 7.42 and 39.3 with standard errors 1.66 and 7.64 give a combined mean of 16.115, standard error 3.194552, and two-sided Welch probability 0.001519. These reproduce all seven printed entries at their original precision. The sample size in this example is hypothetical. Missingness and a label change do not resolve the Table 2 conversions.

The separate [citation audit](../switch-citations/README.md) found no repetition of the doubling estimate in three readable citing articles. Two citing reviews remain unverified. A study from Türkiye in that set describes a different cohort. The [initial table flags](../../fulltext/review-10000/adjudications.csv) and this follow-up refer to the same Kuwait study. The remaining questions require per-measure denominators, the exact predictor units and the original regression output. They do not establish intent or justify changing treatment.

## Reproduce

Run `python -B research/replications/switch-effect/check.py` from the repository root. [Group checks](table1.csv) cover all ten continuous measures under both labels. [Regression checks](table2.csv) cover all eight reported rows. The script uses the existing [incomplete beta calculation](../../clinical/adult-reviews/meta_calc.py) for Student probabilities. Reference probabilities in the group file assume complete groups and the displayed centers. Only the separate illustrative 32 and 12 calculation uses the smaller groups for a probability. The size search tests compatibility of means and dispersions, without requiring a particular test, distribution or individual score grid. A compatible summary is necessary but may be insufficient for actual observations.

Sources checked 28 December 2026 against the [journal](https://doi.org/10.1159/000534319), [abstract](https://pubmed.ncbi.nlm.nih.gov/37757780/) and [archived article](https://pmc-oa-opendata.s3.amazonaws.com/PMC10727686.1/PMC10727686.1.xml).
