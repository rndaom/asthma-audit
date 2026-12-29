# Response to omalizumab at 16 and 52 weeks

[Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7754267/#t0002) reports simple logistic regressions for 712 participants at week 16 and 549 at week 52. Two week 16 entries have point estimates that conflict with the printed limits. Three other estimates appear one row below the labels assigned in the results. Both the [journal PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC7754267.1/PMC7754267.1.pdf) on pages 663–664 and the [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC7754267.1/PMC7754267.1.xml) show these placements.

| Week 16 | Printed odds ratio (95% CI) | Printed P | Interval check |
|---|---|---|---|
| Age | 0.997 (0.962 to 0.992) | 0.003 | Geometric center 0.9769, implied P = 0.00283 |
| Asthma duration | 0.997 (0.964 to −0.991) | 0.001 | With a positive upper limit of 0.991, center 0.9774, implied P = 0.00118 |

The negative upper limit is invalid on an odds ratio scale. Removing the minus sign alone leaves 0.997 outside the interval. For both rows, a value near 0.977 would fit the limits and P value under a log-symmetric Wald calculation. Using 0.997 with the same log standard errors gives P near 0.70 and 0.67. The results repeat 0.997 for age. They also give 0.972 (0.948–0.996) for duration in the week 16 passage, identical to the week 52 entry. Neither the early duration estimate nor its intended interval is established by this comparison.

## Which row carries each estimate?

The near-fatal asthma row is blank. The next three numeric entries appear in the same sequence as the [results](https://doi.org/10.2147/JAA.S282203), with different labels.

| Estimate (95% CI) | Printed beside | Assigned in the results |
|---|---|---|
| 0.561 (0.369–0.852) | Cardiovascular disease | Near-fatal asthma episodes |
| 0.568 (0.374–0.865) | Diabetes | Cardiovascular disease |
| 0.418 (0.225–0.777) | Week 52 heading | Diabetes |

A one-row displacement could explain this pattern. Extracting the labels as printed would change the attribution of the associations. These simple regressions are separate from the adjusted results in [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7754267/#t0003). There the week 52 baseline FEV₁ estimate is 1.016 with limits 1.001–1032. The results supply 1.032 as the upper limit. This yields a center of 1.01638. The missing decimal explanation does not require changing the point estimate.

## Reproduction and limits

Run `python3 check.py` to rebuild [results.csv](results.csv) from [inputs.csv](inputs.csv). Add `--online` to verify all 18 numeric rows and the XML digest. Rows start at one, including headings. The two alternative upper limits appear separately from the printed entries. The calculation derives a log standard error of log(upper/lower)/3.92 and reports approximate two-sided normal P values at both the printed estimate and geometric center. Rounding, asymmetric intervals or different tests can change the comparison. The checks do not recover the fitted regressions or measure predictive performance.

Checked 29 December 2026 UTC. The [initial screen](../../fulltext/review-22500/adjudications.csv) flagged age at REV22500-061. The [archive catalog](../../discovery/pmc/versions.csv) lists one version. [Europe PMC](https://europepmc.org/article/MED/33363390) and the Crossref updates search returned no linked correction. Unindexed revisions remain possible.
