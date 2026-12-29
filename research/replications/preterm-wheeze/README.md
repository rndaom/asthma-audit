# Wheezing and asthma after neonatal respiratory distress

[Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13293732/#tbl0002) compares 275 children with neonatal respiratory distress syndrome (RDS) and 250 controls. A reader extracting the column headed OR would mix measures and comparison directions.

| Outcome | Events in RDS and controls | Printed ratio (95% CI) | From counts |
|---|---|---|---|
| Current wheezing, primary | 31 and 14 | 2.01 (1.09–3.69) | RDS versus controls, risk ratio 2.013 or odds ratio 2.142 |
| Prior physician diagnosis of asthma | 35 and 36 | 0.15 (0.69–1.90) | Controls versus RDS, odds ratio 1.154 |
| Asthma under health care use | 23 and 16 | 0.75 (0.38–1.45) | Controls versus RDS, odds ratio 0.749 |

The primary ratio also appears in the results and discussion. A log-scale risk ratio interval gives 1.0966–3.6953, close to the printed limits if truncated. The corresponding odds ratio interval is 1.1114–4.1272. Both estimates have the same direction. Pearson's test gives P = 0.0204. This check does not reproduce the adjusted estimates in Table 3.

Of 46 secondary binary rows, 41 match the control-versus-RDS odds ratio to two decimals. Four others differ by less than 0.01 (XML rows 23, 24, 30 and 59). Reversing event coding could also yield this pattern. The results text repeats the prior asthma estimate and interval. For that row, neither that direction nor its reciprocal (0.867) gives 0.15. A leading 1 in place of the 0 would fit the other rows and the interval calculated from counts (0.699–1.903). The printed P = 0.576 agrees with Pearson's test. The intended entry remains unverified.

## Small cells and denominators

The statistical methods specify Fisher's exact test for small cells. For leukotriene receptor antagonists (row 45), 1/275 versus 6/250 gives expected event counts 3.67 and 3.33. The printed P = 0.042 matches uncorrected Pearson (0.042185). Two-sided Fisher gives 0.05763. The choice changes which side of 0.05 this comparison falls on. The printed odds ratio interval of 0.81–56.35 includes 1. This is one of many secondary comparisons and does not alter the primary test. Across all 47 rows, 45 printed P values match Pearson to three decimals. Penicillin and cephalosporin allergy (rows 53–54) match Fisher instead.

Three percentages disagree with their column totals. In the RDS column, 18/275 for gastric tube feeding gives 6.5% and 115/275 for bronchodilators gives 41.8%. The printed 47.4% and 52.8% match the shares of all events in their respective rows (18/38 and 115/218). Respiratory hospitalization shows 89 (170) overall, consistent with a missing decimal point in 17.0% of 525. All 47 pairs of event counts sum to the printed totals.

## Reproduction and limits

Run `python3 check.py` to rebuild [results.csv](results.csv) from [inputs.csv](inputs.csv). Add `--online` to compare every input with the [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13293732.1/PMC13293732.1.xml) and verify its SHA-256. Row numbers count all Table 2 XML rows from one, including headings. The two multi-category rows without ratios are excluded. Intervals use log-scale standard errors and 1.96. Fisher sums fixed-margin tables with probability no greater than the observed table. The calculation uses the published counts after any imputation. It cannot establish the original coding, recover missing observations or assess adjustment.

Checked 29 December 2026 UTC against the [archived PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC13293732.1/PMC13293732.1.pdf) and [article](https://doi.org/10.1016/j.clinsp.2026.101023). The [initial screen](../../fulltext/review-2500/adjudications.csv) flagged row 12 at REV2500-52. The [archive catalog](../../discovery/pmc/versions.csv) lists one version. [Europe PMC](https://europepmc.org/article/MED/42308723) and the Crossref updates query returned no linked correction. Unindexed revisions remain possible.
