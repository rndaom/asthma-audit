# Air pollution, asthma and lung function in 1,300 adults

The [2025 paper](https://doi.org/10.3389/fpubh.2025.1507882) reports 208 asthma cases. **Table 1 gives a higher average lung volume than any age-by-exposure group in Table 4.** A separate check on Table 2 finds less statistical uncertainty than would be possible for the usual logistic regressions on those participants. The first check assumes comparable arithmetic means. The second depends on the fitting and variance methods.

The [publisher PDF](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2025.1507882/pdf) and [archived XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC11937007.1/PMC11937007.1.xml) agree on the checked values. All calculations below use published summaries. They require no attribution of an outside dataset. The results warrant clarification of the tables. They cannot establish fabrication or the true effect of pollution.

## Which participants contributed to the lung measurements?

FEV1 measures how much air someone can exhale in one second. The paper describes using each participant's best reading. Table 1 gives 2.90 L with SD 0.68. In Table 4 the largest of six means covering two age bands and three exposure levels is 2.80 L. Another conflict occurs within the high-exposure group aged 50 or older. Its reported mean is 2.10 L, above both the male mean of 2.05 and female mean of 2.00. These comparisons use the final column labelled mean and SD, separate from the adjusted coefficients.

The smoking strata give an even stronger test. To give the paper every benefit of rounding, take the largest mean among current, former and never smokers at each exposure level and add 0.005 L.

| Exposure | Count in Table 1 | Highest smoking-stratum mean in Table 4 | Upper bound with rounding |
|---|---:|---:|---:|
| Low | 338 | 2.65 | 2.655 |
| Moderate | 611 | 2.50 | 2.505 |
| High | 351 | 2.18 | 2.185 |

Multiplying each bound by its count and dividing the sum by 1,300 gives **at most 2.4576 L**, compared with **at least 2.895 L** in Table 1. This ignores the need to accommodate lower subgroup means, making it generous.

### Could a smaller analysis sample explain this?

The authors mention complete-case exclusions and sensitivity analyses using imputation. Suppose all 1,300 contributed to the overall mean and SD but some were absent from the smoking analysis. If everyone retained has the same reading and exposure classification as in Table 1, **omitting up to 283 people still cannot reconcile these summaries**. This is a necessary condition only. It does not establish that anyone was omitted.

For m omissions up to 351, an upper bound on the retained mean is (1,300 × 2.4576 − m × 2.185) / (1,300 − m). Dropping the lowest exposure-specific bound first maximizes this ceiling. Let d be the positive gap between 2.895 and that ceiling. The between-group sum of squares for those retained and omitted is at least (1,300 − m) × 1,300 × d² / m. Even treating 0.685 as a population SD, the total sum of squares cannot exceed 1,300 × 0.685². The first m where these bounds permit overlap is 284.

Different measurement scales, standardized or adjusted predictions, changed readings after imputation, or a smaller denominator for Table 1 could defeat these comparisons. The paper does not supply the subgroup counts and sufficient summaries needed to distinguish them.

## Does the reported regression precision fit the sample?

Table 2 presents adjusted odds ratios versus low exposure. Assume ordinary unweighted maximum-likelihood logistic regression with an intercept, separate exposure indicators, a single binary outcome per person, common covariate effects and inverse-information standard errors. Under those assumptions **five of the six standard errors are too small even tested individually**, allowing ±0.005 rounding.

| Outcome | Cases | Moderate SE | Minimum | High SE | Minimum | At least one SE must reach |
|---|---:|---:|---:|---:|---:|---:|
| Asthma | 208 | 0.14 | 0.15694 | 0.16 | 0.16597 | 0.18264 |
| COPD | 78 | 0.17 | 0.23638 | 0.22 | 0.24048 | 0.28195 |
| Chronic bronchitis | 169 | 0.15 | 0.16970 | 0.18 | 0.17709 | 0.19910 |

The last column is a joint constraint. Even the larger standard error in each reported pair falls short. A separate log-Wald check allows rounding both ends of every 95% confidence interval. None of the six intervals yields the reported SE. For asthma the largest SE compatible with either interval is below 0.18168, below the joint floor. For moderate exposure and chronic bronchitis, exponentiating the coefficient of 0.65 gives about 1.92, inconsistent with the displayed 1.75 if both describe the same logit contrast.

### Derivation

Use a separate intercept for each of the three exposure groups. Let Wg be the sum of fitted p(1 − p) in group g. The [logistic information matrix](https://www.stat.cmu.edu/~brian/valerie/617-2022/week05/resources/mlelr.pdf) has diagonal intercept block with entries Wg. Estimating additional coefficients can only reduce information for this block by the positive semidefinite Schur complement term. Each variance for group j relative to group 0 is therefore at least 1/W0 + 1/Wj.

At a finite fit the intercept score in each group makes the sum of fitted probabilities equal its case count. By Cauchy–Schwarz, for any collection of groups with n participants and e cases, their total W cannot exceed e(1 − e/n). For each pair use its maximum size from Table 1 and allow it **all** cases of that disease. All case counts are below half of either pair's capacity. Smaller complete-case samples or fewer events cannot increase these ceilings. The pairwise SE is at least 2/√W for the pair.

For the joint bound let W cover all three groups. The smaller of W1 and W2 is at most (W − W0)/2. Thus the larger variance must be at least 1/W0 + 2/(W − W0), minimized at (1 + √2)²/W. Finally, a log-Wald interval with limits L and U implies SE = ln(U/L) divided by twice the 97.5th standard normal percentile.

These information bounds do not generally apply to robust or survey variance estimators, weighted or penalized fits, pooled analyses with different case counts, or different parameterizations of the exposure effect. The methods identify multivariable logistic regression but give insufficient detail to determine every fitting choice. Group denominators, exposure coding, event counts and the fitted coefficient and covariance tables would allow a direct check.

Run `python3 research/replications/pollution/check.py` for the [calculation](check.py). Checked 28 December 2026.
