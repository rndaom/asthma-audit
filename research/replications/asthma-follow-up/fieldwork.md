# Asthma at two years in the participation study

The [2013 report, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC3706448/#pone-0067912-t005) gives counts for doctor-diagnosed asthma in three deprivation groups. The counts sum to both whole-sample fractions. The odds ratio for the whole sample agrees with those fractions, but the printed absolute difference does not.

| Deprivation group | First arm | Second arm | Printed odds ratio | Crude odds ratio |
|---|---:|---:|---:|---:|
| Least deprived fifth | 5/64 | 5/65 | 1.02 | 1.02 |
| Middle three fifths | 10/87 | 8/79 | 1.50 | 1.15 |
| Most deprived fifth | 7/42 | 7/55 | 1.37 | 1.37 |
| All, unweighted | 22/193 | 20/199 | 1.15 | 1.15 |

For the middle group the printed 95% limits, 0.43 and 3.09, have a geometric midpoint of 1.153. The counts give an odds ratio of 1.153 with log-Wald limits of 0.431 and 3.084. Both intervals include one.

## Two ways of reading the denominator

The unweighted absolute difference, taking the first proportion minus the second, is **1.35 percentage points**. The independent binomial normal interval runs from −4.78 to 7.48. The table gives 0.2 (−6.2 to 6.7).

In the second arm, 199 children minus 20 cases leaves 179 noncases. Substituting 20/179 for 20/199 while leaving the first arm unchanged gives 0.226 points (−6.209 to 6.660). All three round to the printed values. Dividing by noncases gives odds, so this substitution would mix two different measures. It is a diagnostic check only.

The [2014 paper, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4215350/#ARCHDISCHILD2013305799TB3) also prints 20/179 in the second arm. Its 23/171 in the first arm uses a denominator equal to 193 minus 22. That paper includes reports with or without professional diagnosis. These coincidences cannot establish which denominators the analyses used. Both readings of the unweighted absolute difference give intervals that include zero.

## Weighted counts

The weighted column gives 24/189 and 21/200 with a difference of 1.1 points. The displayed fractions give 2.20 points. The footnote says the counts were rounded. Even varying each of the four numbers independently by half a unit gives differences from about 1.62 to 2.77 points. Rounding the four counts alone would not explain 1.1. The original weights, estimation procedure for this difference and unrounded output are unavailable here.

Run [fieldwork.py](fieldwork.py) with Python 3 to check the arithmetic. The unweighted calculations use independent groups and 1.96 standard errors. No weighted variance is estimated. See the [five-year comparison](README.md) for the later report and the notice check.
