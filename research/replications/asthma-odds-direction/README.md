# Odds ratios and comparison direction in two asthma studies

Three of 55 estimates in two tables are incompatible with the geometric centers of their 95% intervals after allowing for rounding. Two point estimates are outside their intervals. A third is inside its interval but the interval fits the adjacent row particularly closely.

## Uncontrolled asthma in a severe asthma cohort

[Table 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC10854120/#Tab8) reports uncontrolled asthma (ACT below 20). The [results text](https://doi.org/10.1186/s12890-023-02835-4) describes poorer control among women, gives an odds ratio of 0.406 and reports P = 0.013.

| Table 8 entry | Estimate | Interval | Geometric center | Printed P | P implied by interval |
|---|---|---|---|---|---|
| Number of exacerbations | 1.229 | 1.210–5.012 | 2.463 | 0.025 | 0.01293 |
| Female sex | 2.462 | 0.200–0.827 | 0.407 | 0.013 | 0.01297 |

The two intervals could describe the same effect in opposite directions. For example, limits of 1.2098 and 5.012 round to the exacerbation limits. Their reciprocals in reverse order round to the sex limits. The geometric center of that example is 2.46242, its reciprocal is 0.40610 and its implied P is 0.01295. These round to the sex estimate in the table, the estimate in the text and their shared P value.

This example shows how reversed coding and a misplaced interval could fit several entries. It cannot establish the actual coding, the direction of the sex comparison or the intended exacerbation limits. The remaining five estimates are compatible with their interval centers. The omnibus comorbidity test has no ratio and is excluded.

## Medication concerns and adherence

In [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC5478625/#Tab5), the unadjusted Morisky estimate for concerns about long-term effects is 2.3 with limits 0.27–0.71. The geometric center is 0.438. Inverting the interval gives 1.408–3.704 with center 2.284, which rounds to 2.3. Either the estimate or the limits could use the opposite comparison direction. The adjusted 2.43 (1.45–4.08) agrees with the [abstract](https://doi.org/10.1038/s41533-017-0042-x). All 47 other entries, including that adjusted result, are compatible with their interval centers.

## Reproduction and limits

Run `python3 check.py` to rebuild [results.csv](results.csv) from [inputs.csv](inputs.csv). Add `--online` to verify the digests and all values in the two archived XML tables. Row and column numbers start at one and include header rows. Each number may vary by half its last printed unit. The check tests overlap between the estimate range (or its reciprocal) and the possible geometric centers. For a log-symmetric Wald interval with limits L and U, the center is √(LU) and the approximate log standard error is log(U/L)/3.92. The implied two-sided P uses that center and standard error. Asymmetric intervals and alternative tests can change this comparison. Individual records and original regression output were unavailable for this check.

Checked 29 December 2026 UTC against the [severe asthma PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10854120.1/PMC10854120.1.pdf) and [adherence PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC5478625.1/PMC5478625.1.pdf). The initial flags were [REV10000-09](../../fulltext/review-10000/adjudications.csv) and [REV30000-042](../../fulltext/review-30000/adjudications.csv). The [archive catalog](../../discovery/pmc/versions.csv) lists one version each. The [first](https://europepmc.org/article/MED/38336682) and [second](https://europepmc.org/article/MED/28634371) Europe PMC records and Crossref DOI updates searches returned no linked correction. Unindexed revisions remain possible.
