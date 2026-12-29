# How much precision can 49 events support?

The [SENDO study](https://doi.org/10.1111/all.70378) reports a two-group Cox analysis comparing the upper two tertiles of the share of energy from ultra-processed foods with the lowest tertile. [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13646851/#all70378-tbl-0002) counts 49 new cases of atopy among 508 children at risk. [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC13646851/#all70378-tbl-0005) gives two 95% intervals that appear too narrow for that event count. Both intervals include 1.

| Atopy comparison | Hazard ratio (95% interval) | Largest standard error allowed by width | Minimum events required by width |
|---|---|---:|---:|
| Crude | 1.21 (0.76–1.91) | 0.23744 | 71 |
| Adjusted | 1.16 (0.71–1.90) | 0.25359 | 63 |

Standard errors here are on the log scale. At 49 events the smallest possible conventional standard error is 0.28571. This comparison assumes a binary exposure, one event per new case, unit case weights, an ordinary unpenalized Cox partial likelihood and conventional log-Wald limits. The result also applies to the usual profile partial-likelihood intervals under the same assumptions, as shown below. No assumption about the split of the 49 events between exposure groups is needed.

## Derivation

Let b be the log hazard ratio for an indicator taking values 0 and 1. Holding the other coefficients fixed, each failure contributes a linear term minus the logarithm of a weighted sum over the risk set. With terms grouped by exposure, the logarithm is log(A + B exp(b)), where A and B are nonnegative and independent of b. Its second derivative is q(1 − q), with q = B exp(b)/(A + B exp(b)). This is at most 1/4. The [Cox partial likelihood](https://web.stanford.edu/class/stats305b/notes/Survival_II.html) has one such term per event for untied failures.

For [Breslow or Efron handling of ties](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/coxph.html), a block of m failures contributes m such terms. Breslow repeats the risk set. Efron progressively reduces the weights of those who fail together, leaving nonnegative weights. Neither adjustment increases the bound.

With d events the diagonal information for b is therefore at most d/4. Estimating additional coefficients subtracts a nonnegative term from this information by the Schur complement. For an identifiable fit with the ordinary inverse-information covariance, SE(b) is at least 2/√d. With z = 1.95996, a 95% log-Wald interval must have log width at least 4z/√d.

The [calculation](precision.py) expands each reported lower and upper limit by 0.005 in the direction that makes the interval widest. If the expanded width is W = log((upper + 0.005)/(lower − 0.005)), the minimum event count from this check alone is the ceiling of (4z/W)². A larger count could still fail other requirements.

## Profile intervals and rounding

At a finite interior maximum, the first derivative is zero. Moving a distance h in b while holding the other fitted coefficients fixed reduces the log partial likelihood by at most d h²/8, by the same curvature bound **along the entire path**. Refitting the other coefficients at the new b can only make this loss smaller. Twice the profile loss is thus at most d h²/4. The conventional 95% one-parameter likelihood-ratio endpoint requires twice the loss to reach approximately 3.84146. Each endpoint must be at least 2z/√d from the fitted coefficient, even when the interval is asymmetric.

At 49 events the required distance is 0.55999 on each side. For the crude atopy interval the largest possible distances after rounding are 0.476 and 0.463. For the adjusted interval the maxima are 0.502 and 0.500. These are generous separate bounds, letting the estimate round in a different direction for each comparison. All four distances fall short.

## Other outcomes and limits

* The [twelve comparisons](precision.csv) use the five annual counts and their reported total for each outcome. All six totals reconcile. The ten comparisons for asthma, allergic asthma, atopic dermatitis, aeroallergen sensitization and food allergy satisfy this necessary width check.
* A separate symmetry test asks if the geometric mean of the two endpoints could round to the printed estimate. Only the adjusted asthma result, 3.76 (1.15–11.51), fails that check. The center could range from 3.6295 to 3.6469 after rounding. An asymmetric interval could explain this. There is no width violation for the asthma result and the symmetry check does not establish a change in the conclusion.
* [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13646851/#all70378-tbl-0004) gives atopy rates of 26.9 versus 36.9 per 1,000 person-years, a ratio near 0.73. The crude hazard ratio in Table 5 is 1.21. Rates and hazard ratios can differ with timing, censoring and changes in risk sets. This contrast alone is inconclusive.

The authors identify Cox models and the two-group comparison. Exact analysis commands, endpoint-specific data and the covariance method were unavailable for this check. Robust or resampled intervals, a different set of events, a different exposure scale, weighting, imputation and pooling, penalization or another interval method would require separate analysis. We do not extend the proof to exact discrete ties, arbitrary confidence procedures or the separate tertile estimates of Table 3.

The most useful clarifications would be the number of events actually passed to each fit, the estimated coefficient and its standard error, and how the confidence limits were calculated. Aggregate output would suffice to check these questions.
