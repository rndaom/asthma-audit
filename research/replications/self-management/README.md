# Three comparisons in asthma care

In three papers, the body of the article repeats an estimate outside its own confidence interval. The discrepancies concern family income and inhaler technique, time since diagnosis and self-management, and follow-up after a childhood asthma attack. The tables allow several checks, but they do not identify unique replacement values. This review addresses reporting and cannot determine what treatment works for an individual.

These comparisons came from the [recovered abstract text](../../abstracts/markup-recovery/README.md). We compared the original tables and narrative with the indexed records on 29 December 2026. All three had only version 1 in the [PMC inventory](../../discovery/pmc/versions.csv). The PubMed records retrieved that day contained no linked correction. Publisher changes and unindexed notices remain possible.

## Inhaler technique

[Dalcin and colleagues](https://pubmed.ncbi.nlm.nih.gov/24626265/) counted two or more technique errors as incorrect use. The [device table](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/#t03) shows 59 of 120 metered-dose inhaler users and 22 of 148 other users with incorrect technique. The crude odds ratio is 5.54. Adjustment can legitimately change this estimate. The question is whether the **precision** in [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/#t04) is consistent with the comparison as labelled.

| Table 4 term | Reported adjusted odds ratio and 95% limits | What can be checked |
|---|---|---|
| Metered-dose inhaler | 1.58 (1.35–1.85) | The coefficient, test and limits can round together. For a binary device comparison with one observation per participant the limits are too narrow. |
| Family income below three minimum wages | 2.67 (1.35–1.85) | The same limits appear on the device row and exclude 2.67. The income coefficient and Wald statistic would imply limits around 1.29 and 5.50–5.54. |
| Widowed | 5.01 (1.74–14.41) | The printed coefficient −1.61 gives 0.20. Reversing the direction of comparison can reconcile the other entries. |

Both the [English table](https://pmc-oa-opendata.s3.amazonaws.com/PMC4075912.1/1806-3713-jbpneu-40-01-00013-gt04.jpg) and [Portuguese table](https://pmc-oa-opendata.s3.amazonaws.com/PMC4075912.1/1806-3713-jbpneu-40-01-00013-gt04-pt.jpg) show these entries. [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/#t02) gives 66 of 186 versus 15 of 82 for income and 16 of 26 versus 65 of 242 for widowhood. Those margins give crude ratios of 2.46 and 4.36.

For the binary device comparison, the smallest possible log standard error under the assumptions below is 0.24568. The printed interval allows at most 0.08202. At any odds ratio rounding to 1.58, the two-sided P value would be at least 0.0608 under those assumptions, against the reported P below 0.001. This is a lower bound for **that adjusted estimate**. It does not contradict the separate difference in device counts.

We also checked whether the five named devices could have been numbered in sequence. None of 120 possible orders fits two necessary conditions simultaneously using the reported intercept, full sample and the coding assumptions in the [calculation note](methods.md). Moving the starting code from 1 to 2 while keeping the reported intercept allows 13 orders through both checks. More general scoring, different reference levels, a transformed or centered predictor, different observations or an undisclosed variance calculation remain possible. The fitted equation and coding dictionary would distinguish these explanations.

## Time since diagnosis and self-management

The [study of 175 adults](https://www.frontiersin.org/journals/allergy/articles/10.3389/falgy.2024.1483897/full) reports 73 participants with autonomy in managing exacerbations. The proportion is 41.71%. The abstract's 31.19%–40.41% excludes it. The Results give 34.34%–49.09%, which can be reproduced by a t interval for a binary sample mean.

[Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11543570/#T4) shows 17 of 67 autonomous in the group diagnosed less than five years earlier and 56 of 108 in the longer-duration group. The crude odds ratio is 0.316, or 3.167 in the other direction. Neither agrees with the printed 0.57. The abstract describes longer duration for the adjusted estimate of 0.44. The table and the comparison in Results assign it to shorter duration. The separate descriptive paragraph assigns 108 to shorter duration, while [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11543570/#T3) gives 65 and 108, totaling 173.

The adjusted limits 1.04–1.26 exclude both 0.44 and its reciprocal. Under the binary model below, the interval allows a log standard error of at most 0.05120 against a minimum of 0.31103. Even allowing for rounding, the P value would be at least 0.00744 for that contrast. The abstract says P below 0.003 and the table prints 0.003 on the reference line. The Methods use 0.05 and the table note uses 0.005. Without the fitted output, we cannot resolve the intended comparison or decision threshold.

Two other rows illustrate why the denominator and direction matter. The exercise counts yield a crude odds ratio of 4.40, whose reciprocal rounds to the printed 0.23. The family history counts total 174. We used that row's own denominators.

## Follow-up after childhood exacerbations

[Seol and colleagues](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0255261) randomized 184 children. [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8328289/#pone.0255261.t002) reports 11 of 90 versus 14 of 94 children with exacerbations, P = 0.60. The separate time-to-follow-up analysis involved these 25 children. Its medians were 7 and 28 days, P = 0.10. The abstract and Results give a hazard ratio of 1.93 with limits 0.82–1.45.

For a conventional two-group Cox analysis with at most one follow-up event per child, those limits would require at least **183 events**. At most 25 are available under that reading, and censoring could reduce the count. The actual number of follow-up events is unknown. A separate check also excludes a fix to the upper endpoint alone under a common log-Wald calculation. A ratio rounding to 1.93 and P rounding to 0.10 would put the lower limit at 0.871 or higher. The printed lower limit rounds to 0.82.

The reported P value and interval both leave the possibility of no difference. The discrepancy affects the reported size and precision of this secondary comparison. It does not change the reported exacerbation counts. Tied times, repeated follow-ups, the test used for P and the variance method need clarification before inferring an alternative estimate.

## Reproduction

[Methods and assumptions](methods.md) · [Group counts and odds calculations](contrasts.csv) · [Device assignments](device_scores.csv) · [Further checks](checks.csv) · [Citation follow-up](citations/README.md)

Run `python3 -B research/replications/self-management/check.py` from the repository root. It compares the calculations with the saved files using Python's standard library. Append `--out PATH` to write them to a new directory. The source inputs are published aggregates transcribed in the script. No participant records or fitted output were available.
