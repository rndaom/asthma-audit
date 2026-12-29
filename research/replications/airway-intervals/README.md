# Two interval checks in respiratory studies

Two previously flagged spreadsheet cells fail a test of log symmetry even after allowing for rounding. One is an age association in older adults with asthma. The other is a migraine estimate for people with allergic rhinitis.

## Age and fixed airflow obstruction

[Won et al. (2023)](https://doi.org/10.4168/aair.2023.15.2.160), [Supplementary Table S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC10079523.1/aair-15-160-s003.xls), C3–D3, report a crude odds ratio per year of age of **1.05 (0.99–1.19), P = 0.097** at two years. The sheet lists 173 and 50 participants in the two outcome groups.

For a conventional log-scale Wald interval, the product of the limits equals the square of the estimate. Allow each printed number to move by 0.005. Even the smallest endpoint product, 0.985 × 1.185 = 1.167225, exceeds the largest squared estimate, 1.055² = 1.113025.

Taking the displayed width on the log scale and the point estimate gives two-sided Wald P ≈ 0.299. Conversely, using P = 0.097 and the estimate gives an interval of about 0.991–1.112. Both calculations use the displayed central values. A transcription difference in the upper limit could explain the pattern. Both intervals include one. This check concerns the unadjusted age row, separate from the adjusted associations in article Table 4.

## Migraine by age group

[Han et al. (2023)](https://doi.org/10.4168/aair.2023.15.1.55), [Supplementary Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9880296.1/aair-15-55-s001.xls), H35, report a hazard ratio of **1.56 (1.52–1.58)** for allergic rhinitis at ages 30–39. Here the largest possible endpoint product is 1.525 × 1.585 = 2.417125. The smallest squared estimate is 1.555² = 2.418025. The gap is small. The adjacent adjustment in I35 gives 1.56 (1.53–1.58), compatible with rounding. Both intervals are entirely above one. The asthma rows are in a separate block, rows 17–30.

## Scope and reproduction

The [first screen](../../supplements/batch4000/flags.csv) and [second screen](../../supplements/batch12000/flags.csv) identify the cells. The static recheck covers 11 nonreference odds ratios in Won S3 and 144 hazard ratios in Han S1 (four blocks, six age groups and six columns). Only C3 and H35 fail this specific test. All 36 asthma-block estimates in Han S1 permit log symmetry within rounding. The calculation does not validate the underlying regressions. Profile intervals, nonstandard rounding or tests using a different estimator could alter the comparison. The original coefficient and interval output would distinguish these explanations.

On 29 December 2026 UTC, the [Won record](https://europepmc.org/article/MED/37021503), [Han record](https://europepmc.org/article/MED/36693358) and Crossref update queries for [Won](https://api.crossref.org/works?filter=updates:10.4168/aair.2023.15.2.160) and [Han](https://api.crossref.org/works?filter=updates:10.4168/aair.2023.15.1.55) showed no linked correction.

Run `python -B check.py` here for the two cells and the adjacent comparison. Append the paths to Won S3 and Han S1 in that order for the digest checks and full 155-interval scan. The script reads literal values with the repository's static reader.
