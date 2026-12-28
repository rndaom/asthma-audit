# A targeted check of immune measurements in three pediatric asthma papers

The same mathematical check used on He et al. found **no definite ratio contradiction in 11 additional group summaries**. It did uncover an important separate statistical discrepancy in Diao et al. One reported inflammatory marker difference fails to reach the usual 5% threshold when calculated from the published groups.

## Scope and controls

I used targeted searches for childhood asthma, CD4, CD8 and the CD4/CD8 ratio. Eligible tables had to report CD4 and CD8 means, the mean ratio, CD8 and ratio standard deviations, and sample sizes. This was a convenience sample, not a systematic review. Group summaries from a single article are correlated. Only aggregate results were examined.

| Published table | Scope | Ratio check |
|---|---|---|
| [Diao et al., 2017, Table I](https://pmc.ncbi.nlm.nih.gov/articles/PMC5245138/#tI-etm-0-0-3912) | Pediatric asthma, groups of 44 and 42 before and after treatment | Three pass directly. One apparent discrepancy disappears within rounding uncertainty. |
| [Mi et al., 2022, Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC9378375/#T2) | Asthma, recurrent infection and control groups of 49, 31 and 40 | All three pass directly. |
| [Xiao et al., 2025, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12433292/#table-figure-8dc1fb2895e56b3ffad0dad4610e7e64) | Two groups of 30 before and after treatment | All four pass directly. |

The [acute asthma severity paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC5805192/) categorizes counts as normal or decreased. A [study of pneumococcal immune responses](https://pmc.ncbi.nlm.nih.gov/articles/PMC3694539/) reports activated subpopulations. Neither provided the needed combination of summary statistics.

### Why rounding matters

If the same children provide matched X = CD4, Y = CD8 and R = X/Y values on compatible scales at the same visit, then average(X) − average(Y) × average(R) equals the covariance of Y and R calculated with divisor n. Its magnitude cannot exceed (n−1)/n times the two sample standard deviations multiplied together. This accounts for the difference between the average ratio and the ratio of averages. Different assay denominators, missing samples or separately calculated group ratios can invalidate that assumption. Passing this necessary condition does not prove individual measurements valid.

The Diao observation group's baseline summary gives a gap of 1.35 versus a bound of 0.821. Their one-decimal reporting matters. Allowing each number ±0.05 gives a minimum required gap of 0.128 and maximum allowed gap of 1.038. This is insufficient evidence of an inconsistency.

## Diao et al. — a separate discrepancy in the same paper

The [publisher's PDF, pp. 118–119](https://www.spandidos-publications.com/10.3892/etm.2016.3912/download#page=2) specifies independent sample t tests between groups and paired tests for within-group changes. I checked only the between-group comparisons. The [archived Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC5245138/#tII-etm-0-0-3912) agrees with the publisher.

The observation group had a post-treatment interferon gamma mean of 21.3 (SD 5.2, n = 44) against 19.6 (SD 4.8, n = 42) in the control group.

| Method | Absolute t | Two-sided p |
|---|---:|---:|
| Published | 4.285 | 0.030 |
| Equal variances | 1.5733 | 0.1194 |
| Welch | 1.5763 | 0.1187 |
| Published t evaluated with 84 degrees of freedom | 4.285 | 0.0000484 |

Allowing each mean and SD ±0.05, the smallest two-sided p remains above 0.095 under either test. Standard independent-sample calculations cannot recover the reported claim of a significant difference. No claim follows about differences in changes from baseline, which would require within-person correlations.

Across Tables I–III, 18 of 24 printed t values lie beyond rounding bounds even allowing both variance assumptions. None of the 24 printed t and p pairs agree under a two-sided pooled test at 84 degrees of freedom. The arithmetic errors run in both directions. Eleven of twelve post-treatment contrasts still meet the 0.05 cutoff on unadjusted recalculation using the printed values. Table IV's overall response comparison of 40/44 and 31/42 gives Pearson p = 0.03672, matching 0.037, and Fisher two-sided p = 0.04802. These results warrant checking the original statistical output. They do not establish intent or refute the entire study.

## Reproduction

The published summaries are transcribed in `check.py`. Running it with Python 3 writes `compatibility.csv` and `diao-tests.csv` in the working directory. The first file includes the observed gap, its upper bound, the smallest possible gap and the largest possible bound with rounding. The second includes both sets of test results and rounding flags. Each of the 144 numeric inputs in the second analysis was checked against publisher PDF text. The p values use numerical integration of the Student t density. No individual-level data are needed for these calculations.
