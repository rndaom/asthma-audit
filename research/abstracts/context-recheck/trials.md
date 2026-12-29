# Checks within the two pediatric trial reports

Checked 29 December 2026. The [review comparison](magnesium.md) uses the published event counts. These additional checks concern other entries within each trial. We made no changes to those counts.

## Comparison with standard care

In [Table 3, page 294](https://www.sap.org.ar/docs/publicaciones/archivosarg/2012/v110n4a03e.pdf#page=4), the family history row reports 47/76 and 59/67, totaling 106/143, and marks the comparison as nonsignificant. With the column totals as denominators these are 61.8% and 88.1%. The two-sided Fisher test gives P = 0.000477 and the uncorrected Pearson test gives P = 0.000354. This is a baseline comparison. Neither calculation tests the treatment effect or determines how the groups were allocated.

Table 5 on page 295 gives adjusted odds ratios. Two entries do not match a conventional two-sided log-Wald calculation using the width of the printed 95% interval.

| Row | Odds ratio and limits | Printed P | Geometric midpoint | P from width and printed estimate |
|---|---|---:|---:|---:|
| Treatment | 0.680 (0.238–0.836) | 0.0147 | 0.446 | 0.229 |
| Age up to 60 months | 2.639 (1.205–4.108) | 0.041 | 2.225 | 0.0019 |

The first diagnostic crosses 0.05. The interval itself excludes one. The heading refers to use of mechanical ventilation, while the Results paragraph on page 294 refers to non-use. The outcome coding, test and interval method need clarification. Asymmetric intervals and tests other than Wald can produce different results. The table does not provide enough information to infer a replacement adjusted estimate.

## Comparison with aminophylline

[Table 2, page 370](https://www.scielo.cl/pdf/andesped/v92n3/en_2452-6053-andespediatr-v92i3-2969.pdf#page=4) gives pulmonary index scores at 180 minutes of 4.9 ± 2.5 and 8.6 ± 2.8 for groups of 65 and 66. The difference is −3.7. The printed interval runs from −4.6 to **2.8** alongside P = 0.001. Using the displayed SDs gives approximate limits of −4.62 to **−2.78**. A missing minus sign would explain the upper limit to one decimal place.

The same table gives baseline oxygen saturation means of 93.9 and 93.1, SDs of 1.3 and 2.6, and P = 0.028. The difference of 0.8 has approximate limits 0.09 to 1.51, consistent with Table 2. Table 1 gives rounded means of 94 and 93 and the same P value. The general statement of no initial differences on page 369 overlooks this row.

Run `python3 -B research/abstracts/context-recheck/trials.py`. The script uses the log interval width divided by 3.92 for odds ratios. For mean differences it uses the square root of the sum of the two group variances divided by their respective sample sizes, with an approximate t multiplier of 1.98. The results depend on rounded summaries.
