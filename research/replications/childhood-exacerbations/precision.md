# What the reported precision permits

The [95 versus 107 comparison](README.md) uses subtraction. The two tests below require additional statistical assumptions. They ask whether the counts could support the precision implied by the printed confidence intervals. Neither test identifies a replacement result.

The sources are the [journal PDF](https://dspace.library.uu.nl/bitstreams/3327d18c-f864-47e1-8d57-1a4d791d3b7d/download) at pages 108–111 and 113.e3, [Tables I–III](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/#T1) and the [transcribed Table E2](table_e2.csv). The authors describe an additive logistic regression with adjustment for age, sex and exposure to cigarette smoke. They do not specify every inference option needed for these tests.

## Assumptions

Assume independent observations, one per child, ordinary unpenalized and unweighted logistic regression with a fitted intercept, a common slope per A allele, conventional inverse-information covariance and a two-sided normal 95% Wald interval on the log odds scale. Allow each endpoint to round to the nearest 0.01. A different endpoint or population, weighting, repeated observations, an alternative variance estimator, a penalty or a different type of interval can change the comparison.

Code AA, AG and GG as 1, 0 and −1. This is allele count shifted by one. For fitted probability `pᵢ`, put `wᵢ = pᵢ(1 − pᵢ)`. Information for the slope after allowing for nuisance coefficients is the minimum weighted residual sum of squares when regressing the allele score `xᵢ` on the intercept and other covariates with weights `wᵢ`. A constant `c` is one possible prediction. Therefore

```
I = 1 / SE² ≤ Σ wᵢ (xᵢ − c)² ≤ Σ (xᵢ − c)² / 4.
```

For printed lower and upper odds ratio limits L and U, the widest standard error consistent with rounding is bounded above by `log((U + 0.005) / (L − 0.005)) / (2 × 1.959964)`. This gives a necessary minimum for I.

## Could the 169 be a subset of the 230?

Table III gives 35 AA, 101 AG and 94 GG for PASS on all three medicines. Table II reports 169 children and an odds ratio of 1.02 (0.70 to 1.48). The interval requires I of at least 26.6549.

For any retained counts a, b, g summing to 169, choose `c = (a − g) / 169`. The upper bound is `(a + g − (a − g)² / 169) / 4`. Of 1,602 possible genotype count combinations within the published totals, [seven](subset_bound.csv) meet this necessary condition. In each, at least 56 of the 61 omitted children would have to come from the AG group. This counts combinations, not their probabilities. We have no evidence that any of these subsets was used or that a fitted regression on them would reproduce the table.

## Can the 295 and Table E2 both describe PASS?

This check concerns **all treatments**. Online Table E2 reports an odds ratio of 1.08 (0.81 to 1.43) for 390 children. It requires I of at least 45.9815. Table I gives 61 AA, 169 AG and 160 GG, with 295 children reporting a recent attack.

The intercept score equation gives `Σ pᵢ = Σ yᵢ`, the number of affected children in the fitted sample. If only a subset of the 390 was analyzed, set `qᵢ = pᵢ` for included children and `qᵢ = yᵢ` for omitted children solely for this bound. The latter are binary, so their information weights are zero. Now `Σ qᵢ = 295` and the information sum is unchanged. This needs neither missing covariate values nor random selection, but it does require the same outcome and a nested sample.

Take `c = −1/3` so no score equals c. Write `dᵢ = xᵢ − c`. Since `qᵢ(1 − qᵢ) = 1/4 − (qᵢ − 1/2)²`, Cauchy–Schwarz gives

```
[Σ (qᵢ − 1/2)]² ≤ [Σ dᵢ² (qᵢ − 1/2)²] × [Σ 1/dᵢ²].
I ≤ Σ dᵢ² / 4 − (295 − 390/2)² / Σ (1/dᵢ²)
  = 49.583333… − 10000 / 1915.3125
  = 44.362253… .
```

That ceiling falls below 45.9815. The [calculated standard error](appendix_bound.csv) would have to be at least 0.15014, whereas the printed limits permit at most 0.14748. Totals from 112 to 278 survive this particular bound. It cannot establish the correct total or distinguish a table error from an unreported analytical difference. The underlying count conflict remains even if the statistical assumptions fail.

## Sensitivity of the separate all-treatment estimate

The article also reports a smaller association across all treatments, 1.11 (1.01 to 1.22), p = 0.035. Applying the fixed-effect calculation to the rounded odds ratios and limits in Table E2 gives the following [approximations](appendix_pools.csv).

| Cohort omitted | Children | Odds ratio | 95% interval | p | Range of the lower limit in the rounding test |
|---|---:|---:|---:|---:|---:|
| None | 4,226 | 1.1101 | 1.0087 to 1.2217 | 0.0327 | 1.0007 to 1.0166 |
| PASS | 3,836 | 1.1140 | 1.0062 to 1.2333 | 0.0376 | 0.9980 to 1.0145 |
| PACMAN | 3,466 | 1.1191 | 1.0131 to 1.2361 | 0.0266 | 1.0053 to 1.0211 |
| PACMAN and PASS | 3,076 | 1.1247 | 1.0114 to 1.2506 | 0.0301 | 1.0032 to 1.0196 |

We separated PACMAN because Table E2 gives 1.00 (0.69 to 1.41). A log-symmetric interval would put the estimate at the geometric mean of its endpoints. Even taking the largest limits consistent with rounding gives at most `sqrt(0.695 × 1.415) = 0.9917`, below 0.995. The other four rows allow a common center. An asymmetric interval could explain the PACMAN difference. The printed p-value for the pool is close to the reconstructed one.

In the rounding test, let each odds ratio and both interval limits vary independently by 0.005 in either direction. This includes choices that would be impossible under exact log symmetry. Derive each possible weight range from the widest and narrowest interval. To minimize the pooled lower limit at a fixed total weight W, set all estimates to their low values. Starting at the minimum weights, allocate remaining weight to the lowest log estimate first, up to its maximum weight, then to the next lowest. For the maximum, use high estimates and reverse the order. On each segment the log lower limit has the form `y + a/W − z/√W`. Check endpoints and, for positive a, the stationary point `W = (2a/z)²` if in range.

Under this deliberately broad stress test, the interval after dropping PASS alone can reach 1. This tests the precision of an approximation made with rounded published numbers. It does not establish what an analysis of the original data would yield. The all-treatment association here is distinct from the [637-child analysis](README.md) of ICS and LABA.
