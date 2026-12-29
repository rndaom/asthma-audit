# Which group sizes reproduce the table comparisons?

[Table III](https://pmc.ncbi.nlm.nih.gov/articles/PMC7212209/#t0003) reports a P value of 2.25 for ventilation duration. The Results give 2.259. Neither is a valid probability. The [original screen](../../fulltext/broad-review-205000/README.md) flagged that entry as BREV205000-181. This follow-up checks whether the other comparisons help explain the discrepancy. The paper concerns pediatric intensive care. Asthma appears among admission diagnoses, with no separate asthma outcome here.

## What the counts show

The Methods and [Table I](https://pmc.ncbi.nlm.nih.gov/articles/PMC7212209/#t0001) specify **90 per group**. All nine pairs of binary counts below are divisible by three. To test sensitivity to the denominator, we also divided both counts and both group sizes by three. This preserves each proportion exactly. The resulting 30 per group is hypothetical.

| Table and variable | Counts out of 90 | Printed P | Pearson P at 90 | Pearson P at 30 |
|---|---:|---:|---:|---:|
| I, male | 63 vs 51 | .284 | .0634 | .2839 |
| II, gastric residual volume above threshold | 60 vs 12 | .001 | <.0001 | <.0001 |
| II, abdominal distention | 60 vs 3 | .001 | <.0001 | <.0001 |
| II, vomiting | 21 vs 3 | .023 | .000079 | .0227 |
| II, hematemesis | 36 vs 12 | .020 | .000052 | .0195 |
| II, extubation | 27 vs 39 | .284 | .0634 | .2839 |
| II, septic shock | 15 vs 9 | .448 | .1883 | .4475 |
| II, systemic bleeding | 27 vs 3 | .006 | .0000016 | .0056 |
| III, mortality | 33 vs 27 | .57 | .3428 | .5839 |

Six of nine printed values match the uncorrected Pearson test to three decimals in the smaller scenario. Two entries of .001 could represent reporting floors. Mortality does not match either calculation. These nine comparisons exclude the multi-category list of admission diagnoses.

The Methods mention Fisher's exact test for small expected counts. For vomiting, the hypothetical 7/30 versus 1/30 gives four expected events in each group. Two-sided Fisher P = .0523 and continuity-corrected Pearson P = .0576, both above .05. At the stated sizes, Fisher P = .000103. Matching a printed P under one test does not identify the analysis.

## What the means show

The [study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7212209/) specifies independent t tests for parametric between-group comparisons. Using the printed means and standard deviations with equal variances gives the following results.

| Table and variable | Printed P | At 90 per group | At 30 per group |
|---|---:|---:|---:|
| I, age | .194 | .0252 | .1975 |
| II, weight gain | .045 | .000014 | .0123 |
| II, resting energy expenditure | .137 | .0098 | .1372 |
| II, interval before feeding | .704 | .5049 | .7011 |
| III, sepsis duration | .028 | .000132 | .0278 |
| III, ventilation duration | 2.25 | .050019 | .2593 |
| III, length of stay | .491 | .2306 | .4901 |

Allowing each mean and SD half a unit in its last printed place, five rows can reproduce the displayed P to three decimals at 30 per group. Weight gain cannot. The three other duration or frequency comparisons in [Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC7212209/#t0002) give P below .001 in both scenarios. Table I and Results also reverse which group has the higher mean age. Interchanging columns does not affect a two-sided test.

For ventilation, 6.77 ± 5.11 versus 5.17 ± 5.75 gives a rounding interval for P of **.0484 to .0517** at 90 per group. The rounded data do not determine which side of .05 the result falls on. At 30 per group the interval is .2559 to .2627. The resemblance to the last digits of 2.259 cannot establish the intended value.

## Reproduction and limits

Run `python3 -B research/replications/admission-tables-7212209/check.py`. The script uses the printed column order. It reports uncorrected Pearson, continuity-corrected Pearson and two-sided Fisher tests, then pooled and Welch t tests with the pooled rounding bounds. Row numbers count from the first table header. The checks assume independent unweighted groups with complete data for each outcome.

Checked 29 December 2026 against version 1. No linked correction or retraction appeared in the [PubMed record](https://pubmed.ncbi.nlm.nih.gov/32399107/) checked. The tables do not establish the analysis denominators, exclusions, variance choices or reporting conventions. The exercise cannot establish how the discrepancies arose or support a treatment recommendation.
