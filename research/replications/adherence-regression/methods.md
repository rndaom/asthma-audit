# Reconstructing the adherence regression

The calculation follows the five predictors named in the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13662873/) and in Table 2. The Methods describe mean substitution for missing items. We assume one common sample of 168, ordinary least squares with an intercept, sample standard deviations, untransformed scores, conventional errors and two-sided t tests. Pairwise deletion, different subsets, weights, transformations or another error estimator could change the results.

## Reconstruction

Let R denote the five-by-five predictor correlation matrix and r their correlations with adherence. Let s and m denote standard deviations and means, with subscript y for adherence. Set `uᵢ = mᵢ / sᵢ`, `A = R⁻¹`, `b = A r`, and `d = 168 − 5 − 1 = 162`. The standardized coefficients are b. Centering the predictors and rescaling gives

```
R² = rᵀb
slopeᵢ = bᵢ sᵧ / sᵢ
intercept = mᵧ − sᵧ uᵀb
SE(slopeᵢ) = (sᵧ / sᵢ) √[Aᵢᵢ (1 − R²) / d]
SE(intercept) = sᵧ √[((167/168) + uᵀAu) (1 − R²) / d]
F = (R² / 5) / ((1 − R²) / d)
```

The [script](check.py) uses triangular solves and evaluates the upper F tail with a finite beta series for even residual degrees of freedom. For a two-sided t test it uses F with one numerator degree of freedom and statistic t². The first two calculation labels in [coefficients.csv](coefficients.csv) and [summaries.csv](summaries.csv) use the printed midpoints. The last three lines of summaries.csv derive what the stated or hypothesized F tests would imply.

## Rounding of all correlations at once

Use the infinity norm, the maximum absolute row sum for matrices and maximum absolute entry for vectors. Write `L = ‖A‖∞`. A perturbation E to R has at most four nonzero entries per row so `‖E‖∞ ≤ e = 4δ` for `δ = 0.0005`. Every entry of the perturbation h to r has magnitude at most δ. Here `Le < 0.006`. Expanding the inverse or applying the geometric series bound gives

```
‖(R+E)⁻¹ − A‖∞ ≤ L² e / (1 − Le) = D
‖(R+E)⁻¹(r+h) − b‖∞ ≤ L (δ + e ‖b‖∞) / (1 − Le) = B
|change in R²| ≤ δ ‖b‖₁ + (‖r‖₁ + 5δ) B = Q
```

The last line follows by expanding the new dot product. The standard deviations cancel from t. Bound its numerator `|bᵢ|` within B, each diagonal entry of A within D and R² within Q, using the largest possible denominator for a lower bound and conversely for the upper bound. All denominator lower bounds stay positive. The resulting ranges in [rounding.csv](rounding.csv) are conservative enclosures.

## Constructed examples and a check on the intercept

The two arrays in `EXAMPLES` encode deviations from the published values in units of **half** a last printed digit. Each entry has magnitude below 1. The order is six means, six standard deviations and 15 correlations from the lower triangle in row order. One calculation uses age standard deviation 1.40 from the text and the other 1.41 from the table. We selected deviations by minimizing violations of rounding intervals for the proposed alignment. The script checks each example directly, including positive definiteness and the stated output constraints. A successful fit proves existence at the level of aggregate moments only. The examples are neither observations nor estimates of the original unrounded values.

For an upper bound, allow the entries of u and R to vary independently within the input rounding limits. The function `uᵀR⁻¹u` is convex jointly in u and positive definite R because it is the maximum over v of `2uᵀv − vᵀRv`, which is affine in those inputs for each v. Every point in a box is a convex combination of corners, so a maximum occurs at a corner. For each age convention the script checks 32 corners of u against 1,024 corners of R. All predictor matrices pass a positive definiteness check. We also allow the largest outcome standard deviation of 2.115 and the smallest R² consistent with F of at least 5.1095 at 5 and 162 degrees of freedom. This gives [upper bounds](intercept.csv) even if not all these favorable extremes can occur together. The exclusion at 1.41 depends on the five-predictor F assumption.
