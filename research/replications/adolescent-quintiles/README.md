# Which triglyceride–glucose quintile is which?

[Cheng and Zhang (2024)](https://doi.org/10.4168/aair.2024.16.6.640) grouped 1,629 adolescents by their triglyceride–glucose index. Two different column orders reconcile the baseline and treatment tables with the asthma counts. **Exchanging Q1 and Q3 in the supplement also reproduces its crude trend P value.** The printed labels alone cannot establish the order used in the analysis.

## Following the denominators

Read the [paper](https://pmc-oa-opendata.s3.amazonaws.com/PMC11621484.1/PMC11621484.1.pdf) and [Supplementary Table S5](https://pmc-oa-opendata.s3.amazonaws.com/PMC11621484.1/aair-16-640-s005.xls) by quintile label. Table 2 and S5 display Q2 first because it is the reference.

| Source | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---:|---:|---:|---:|---:|
| Table 1 header and Table 2 totals | 324 | 317 | 333 | 329 | 326 |
| Table 1 sums within sex, asthma or treatment rows | 317 | 333 | 324 | 329 | 326 |
| Table 1 with asthma | 32 | 33 | 36 | 41 | 47 |
| Table 2 with asthma | 36 | 32 | 33 | 41 | 47 |
| S5 participants with asthma | 33 | 32 | 36 | 41 | 47 |
| S5 events | 10 | 6 | 15 | 13 | 21 |

For example, the first Table 1 column gives 157 males and 160 females, totaling 317. The same column contains 32 with asthma and 285 without. Taking Table 1 body columns in order **3, 1, 2, 4, 5** matches both the group sizes and asthma counts of Table 2. Taking S5 in order **3, 2, 1, 4, 5** matches Table 2's asthma counts.

## Testing the order against the trend

The crude odds ratios reproduce from the counts in each table. For trend, fit a grouped binomial logistic regression with an intercept and a single integer quintile score, using a two-sided Wald test for the slope. Table 2 gives P = 0.110704, matching 0.111. S5 in labeled order gives 0.082780, compared with 0.381 in E9.

Of all 120 assignments of scores 1–5 to the rows labeled Q1 through Q5, only (3, 2, 1, 4, 5) and its score reversal (3, 4, 5, 2, 1) give P rounding to 0.381. Reversing every score changes the sign of the slope while preserving its two-sided P value. Both the labeled and exchanged results exceed 0.05. This comparison assumes equal score spacing and an ordinary unweighted fit. The exact trend code is unavailable here.

The exchange leaves Q5 and Q2 in place. Their crude S5 odds ratio remains (21/26)/(6/26) = 3.50. The article interprets the adjusted ratio of 4.09 as higher odds of **untreated** asthma. S5 labels the event column only by count and percentage. If its 65 events are untreated, that leaves 124 treated among 189 adolescents with current asthma. Table 1 reports 128 treated across all 1,629. After both reorderings, Table 1 exceeds the implied treated count by two each in Q2 and Q4 and agrees elsewhere. Current asthma and recent medication use were separate questions, so four treated participants outside the current-asthma group could account for that difference.

## Remaining limits

The [earlier check](../../supplements/batch4000/README.md) noted the jump from 8.56 to above 8.65. Tables 1–2 and S5 share it. S5 also starts Q2 at 7.70 while Tables 1–2 use 7.68. Different thresholds, ties or a separate grouping could change subgroup sizes. The published counts cannot distinguish those possibilities from shifted labels. The cutoff list, outcome coding and regression output are needed to verify the adjusted results. No individual records were used.

Checked the PDF, [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC11621484.1/PMC11621484.1.xml) and workbook on 29 December 2026 UTC. No linked correction appeared in the [Europe PMC record](https://europepmc.org/article/MED/39622688) or [Crossref update query](https://api.crossref.org/works?filter=updates:10.4168/aair.2024.16.6.640) checked that day.

Run `python -B check.py` here. Append the path to S5 to verify its digest and literal counts and trend entry.
