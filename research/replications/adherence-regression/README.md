# Family routines and asthma medication in adolescents

[Bruzzese and colleagues](https://pubmed.ncbi.nlm.nih.gov/23895200/) studied 168 adolescents with poorly controlled asthma. Of five factors considered together, they reported that only family routines clearly tracked how consistently the teenagers took their medication. **The study's own summary data support that finding.** They also reveal errors in the table and two conflicting accounts of the analysis.

This was a comparison at the start of a trial. It cannot tell us whether changing family routines would cause an improvement.

## A check using two different tables

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13662873/#T1) gives averages, spread and the correlations between the measures. That is enough to calculate what a standard linear regression would give if all measures used the same 168 participants. We did this without using the estimates in [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13662873/#T2) as inputs. These are approximate results because the correlations are rounded.

| Factor | Table 2 coefficient | From Table 1 | Table 2 p | From Table 1, p |
|---|---:|---:|---:|---:|
| Age | −0.006 | −0.0053 | 0.708 | 0.962 |
| Perceived importance | 0.006 | 0.0055 | 0.958 | 0.833 |
| Perceived confidence | 0.035 | 0.0345 | 0.067 | 0.067 |
| Family routines | 0.219 | 0.2181 | below 0.001 | 0.00036 |
| Parental support | 0.004 | 0.0041 | 0.616 | 0.615 |

We allowed every correlation to vary by half a unit in its last printed decimal. Even with those changes taken together, the [upper bound for the family routines p-value](rounding.csv) is below 0.00047 and the lower bounds for the other four exceed 0.05. This includes perceived confidence, the next closest result. The bounds cover rounding uncertainty under the stated calculation, not biases in measurement or the choice of analysis.

## What fails in the manuscript

For an ordinary regression, dividing a coefficient by its standard error should reproduce the reported t statistic up to rounding. For age, −0.006 divided by 2.169 is about −0.003, compared with −0.053 on the page. For importance, 0.006 divided by 0.112 gives 0.054, compared with 0.216. Neither gap fits three-decimal rounding. At 162 residual degrees of freedom, a t of −0.053 gives a two-sided p of about 0.958, the number printed **one row down**.

The study also reports two different summaries for the regression. With an intercept, five predictors and 168 observations, the usual F test has 5 and 162 degrees of freedom.

| Source or calculation | F statistic | Fraction of variation explained | p |
|---|---:|---:|---:|
| Table 1 reconstruction | F(5, 162) = 5.101 | 13.60% | 0.00023 |
| Table 2 note as printed | F(6, 162) = 5.110 | 13.6% | below 0.001 |
| Results text as printed | F(6, 138) = 4.443 | 11.0% | 0.002 |

Using 5 instead of 6 for the first degrees of freedom in the Table 2 note gives 13.62% explained and 10.96% after adjusting for the number of predictors. These round to the two reported percentages. That possible explanation leaves the F statistic in the prose unresolved. Taken literally, F(6, 138) = 4.443 implies 16.19% explained and p about 0.00038 for the usual test. See the [fit calculations](summaries.csv).

## How far does a shifted row explain this?

The printed age standard error of 2.169 is close to what we get for the intercept, a row absent from Table 2. The importance standard error of 0.112 is close to what we get for age. We tested whether the first two standard errors and p-values could belong to the intercept and age respectively. We left all five coefficients and t statistics on their original rows.

One detail matters. The text gives an age standard deviation of **1.40** while Table 1 prints **1.41**. With 1.40 and rounding allowed, a [constructed example](coefficients.csv) fits all 20 entries under that proposed alignment, plus the printed F value and R² using five predictors. With 1.41 the alignment fits the 18 entries other than the two assigned to the intercept in a second example. Under the same assumptions the [largest possible intercept standard error](intercept.csv) is at most 2.16808, below the 2.1685 needed to round to 2.169.

These examples show what is mathematically possible. They cannot establish the original row order or recover the authors' inputs. An unrounded coefficient table including the intercept, the sample size and the model summary for each analysis would resolve much of the uncertainty.

## Sources and reproduction

This concerns [version 1 of the public author manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC13662873.1/PMC13662873.1.xml) for [the 2014 article](https://doi.org/10.1037/a0033510). PubMed had no linked correction when checked on 28 December 2026, US Eastern time. We could not confirm the table against a final typeset copy. The [additional manuscript review](../../fulltext/listed-direct/README.md) counts three checks, LD-0088 through LD-0090, across the two rows.

Use Python 3.10 or later from this directory. The first command verifies all four result files offline. The second also checks the source digest, table entries and key text markers. Pass `--write` to regenerate the CSVs. [Calculation details](methods.md) give the assumptions and the rounding proof.

```sh
python3 -B check.py
python3 -B check.py --xml /path/to/PMC13662873.1.xml
```
