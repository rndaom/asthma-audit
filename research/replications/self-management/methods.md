# What the published margins can rule out

The [three comparisons](README.md) fail different numerical checks. Whether a printed interval contains its estimate requires no assumption about how it was calculated. Bounds on interval width or P require explicit assumptions. Passing a bound is only a necessary condition.

## Group contrasts

[contrasts.csv](contrasts.csv) reports an event count and a non-event count in each group. The event is at least two technique errors in the inhaler study and autonomy in the duration study. With counts `a,b` versus `c,d`, the crude odds ratio is `ad/(bc)`. Its conventional log standard error is the square root of the sum of the four reciprocals. These descriptive calculations ignore adjustment.

For the adjusted quantities, assume independent, unweighted binary responses, one observation per person, an ordinary finite maximum likelihood logistic fit, a free intercept and a single freely estimated group contrast. There is no penalty, offset for group effects, interaction affecting the contrast, variance rescaling or robust variance estimate. The group sizes A and B must be upper bounds on the numbers analyzed. Taking fewer participants cannot improve the size bound. The tighter score tests below require the actual full sample.

Each response contributes at most 1/4 to curvature in its linear predictor because `p(1−p) ≤ 1/4`. To move the log odds ratio by δ, shift group A by `δB/(A+B)` and group B by `−δA/(A+B)`. The intercept and binary slope permit this path with all other terms fixed. Its negative log likelihood has curvature at most `AB/[4(A+B)]` per squared unit of δ. The derivative at the maximum is zero. Profiling other terms cannot give a larger drop in log likelihood.

* The log odds ratio's conventional standard error must be at least `s = 2√(1/A + 1/B)`. Estimating other coefficients cannot improve this bound.
* Twice the log likelihood drop at displacement δ is at most `(δ/s)²`. For a conventional two-sided 95% profile likelihood interval with a one-degree-of-freedom chi-squared cutoff, each endpoint must be at least `z s` away on the log scale, where `z = Φ⁻¹(0.975)`. The same width condition holds for a log-Wald interval. The profile argument requires no symmetry.
* For printed limits L, U with two decimals, `log_se_ceiling = log((U+0.005)/(L−0.005))/(2z)` is a generous equivalent half-width in standard error units. For a log-Wald interval it also bounds the fitted standard error. We count a width failure when this is smaller than s. The label does not imply that a profile likelihood calculation estimated a standard error.
* To test the same contrast against zero, take the largest absolute log estimate allowed by rounding the odds ratio by ±0.005. The square of this value divided by s² bounds either the ordinary Wald statistic or the likelihood-ratio statistic. `min_p` uses the corresponding two-sided normal or one-degree-of-freedom chi-squared reference. Other tests can differ.

The same [group-size argument](../../abstracts/pubmed-comparisons/README.md#can-the-intervals-be-this-narrow) applies to an unrelated pair of tables. For the income row we additionally intersected the rounding ranges for the log odds ratio and the coefficient, used `SE = |b|/√W` and evaluated `exp(b ± z SE)` at the interval corners. W is the printed one-degree-of-freedom Wald statistic rounded to two decimals. Those corners give the extremes here because b is positive and W exceeds z². The resulting limits are conditional reconstructions.

## Could the device row refer to a score?

This section uses [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/#t02), [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/#t03) and [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/#t04) from the inhaler study. It assumes all 268 participants entered one ordinary additive logistic regression. Age is in years without centering. Non-device indicators are coded one for the named condition and zero otherwise. The intercept and coefficients are on their fitted scales, with no omitted terms. Device type enters as one numeric predictor x. The investigators’ actual coding is unknown.

Write `y = 1` for incorrect technique, η for the linear predictor and p for the fitted probability. There are E = 81 events among N = 268 participants. The intercept and coefficient score equations imply

```text
Σ p = E
Σ px = Σ yx = Y
Σ yη = Σ pη
```

The last equality follows by multiplying each score equation by its coefficient and adding. The published counts bound the left side. In the event group, mean age is 52.7, and the male, widowed, low schooling, low income and comorbidity counts are 18, 16, 56, 66 and 8. To give each coefficient room for rounding, and even permit the more favorable positive widowhood coefficient, the upper bound is

```text
U = −4.135 × 81 + 0.0035 × 52.75 × 81 − 0.535 × 18
    + 1.615 × 16 + 0.415 × 56 + 0.985 × 66 + 1.345 × 8 + 0.455 Y
  = −204.760375 + 0.455 Y
```

For a two-level code the group score equations match fitted event totals in each group. Applying convexity of `f(p) = p log(p/(1−p))` within groups gives `Σ pη ≥ 59 log(59/61) + 22 log(22/126) = −40.3621`. For device codes 0 and 4, U is −97.3804. For 1 and 5 it is −60.5254. Both upper bounds are too low even though a four-unit step could clear the width check alone.

For five distinct scores, let `S = Σ(x−x̄)²`. Since `f″(p) = 1/[p(1−p)²] ≥ 27/4`, expanding about E/N gives a lower bound on the sum of f. The linear terms cancel. By Cauchy–Schwarz, `Σ(p−E/N)² ≥ (Y−E x̄)²/S`. Together these give

```text
Σ pη ≥ E log(E/(N−E)) + (27/8)(Y−E x̄)²/S = L.
```

Independently, moving the slope with the intercept adjusted to keep the mean linear predictor fixed gives information at most S/4. A conventional Wald statistic rounding to 31.75 with a coefficient rounding to 0.45 requires `S ≥ 4 × 31.745 / 0.455² = 613.35587`.

The [120 assignments](device_scores.csv) use the five Table 3 totals (120, 107, 21, 18, 2) and event counts (59, 18, 1, 3, 0). Twenty-six assignments of 1 through 5 pass the precision check, and 18 pass the score check alone. None pass both. Among the 26, the largest U minus L is −2.12078 at (5, 2, 4, 1, 3). Starting at 0 also gives no joint passes. Starting at 2 gives 13, holding the printed intercept fixed. Changing the origin in an actual recoding would normally change the intercept as well. A different scale, baseline or sample could alter these conclusions. Clearing both inequalities does not establish the existence of a fitted data set.

## Time to follow-up

Assume one first follow-up per child, binary assignment, a conventional Cox partial likelihood and model-based log-Wald limits. Each event contributes at most 1/4 in information because a binary assignment has variance at most 1/4 in any weighted risk set. The bound covers untied events and the usual Breslow or Efron calculations. See also the [event-count check](../sickle-cell-mortality/README.md). For D events the standard error is at least `2/√D`. Using 0.815 and 1.455 as the widest rounded endpoints gives at most 0.147853, so D must be at least 183. Only 25 children entered this secondary comparison.

The separate check of P assumes a two-sided normal Wald test with the same standard error. For hazard ratio H and probability P, take `SE = log(H)/Φ⁻¹(1−P/2)` and limits `exp(log(H) ± z SE)`. The smallest lower limit over H from 1.925 to 1.935 and P from 0.095 to 0.105 occurs at H = 1.935 and P = 0.105. [The calculations](checks.csv) include all corners. A log-rank test, other variance estimate or different analysis population could break this link to P.

The duration study's descriptive interval uses the 97.5th percentile of t with 174 degrees of freedom (1.97369144) and `√[p(1−p)/174]` for the standard error of the mean of 175 binary indicators. Agreement with the printed limits only identifies a compatible calculation.
