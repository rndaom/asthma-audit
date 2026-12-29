# Which denominators reproduce the cohort estimates?

[Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7789718/#Tab4) and [Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7789718/#Tab6) of the 2021 cohort report give both group sizes and the number with data for each outcome. **All eight crude odds ratios and their 95% limits for asthma and wheeze reproduce to two decimals** using the outcome rows. None of the eight complete triples reproduces using the larger group sizes from the headers. Both tables explain that some data are missing.

For asthma ever at age two in Table 4, the row gives 319/5,135 and 83/964. Dividing 319/4,816 by 83/881 gives an odds ratio of 0.70 (0.55–0.90). The header totals of 5,695 and 1,101 include children without that outcome recorded. The adjusted odds ratio of 0.77 (0.59–1.02) is a different comparison and was not refitted.

## An interval copied from a review

The same article's [Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC7789718/#Tab7) summarizes earlier reviews. Its eczema row for ages zero to four cites [reference 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC5830033/#pmed.1002507.s006). The relevant forest plot is Figure 8 in `Review_A_reports/ECZEMA.docx` in the [Review A supplement, S1 Data (ZIP)](https://s3.us-east-1.amazonaws.com/pmc-oa-opendata/PMC5830033.1/pmed.1002507.s006.zip). The comparison concerns total breastfeeding duration, using cutoffs of five to seven months.

| Studies | Cohort report, Table 7 | Cited review, Figure 8 |
|---|---:|---:|
| All four | 0.93 (0.80–1.07) | 0.93 (0.80–1.07) |
| Three prospective | 0.97 (0.75–1.12) | 0.97 (0.75–1.25) |

The prospective upper limit differs. Both intervals include one. The geometric midpoint of the plotted limits is 0.968, consistent with the plotted 0.97. The source figure establishes what was printed. Recalculation from its rounded inputs alone cannot establish the exact last digit.

## Reproduction

Run [check.py](check.py) with Python 3. Optionally pass [PMC7789718.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC7789718.1/PMC7789718.1.xml) to check its digest, group sizes, outcome counts, crude estimates, Table 7 row and cited DOI. The [direct file ledger](../../fulltext/direct/files.csv) lists the article with zero automated comparisons. PubMed records for the two papers (33407672 and 29489823) had no linked correction in the 29 December 2026 check.

The script uses the four cells of each two-by-two comparison for log-Wald intervals. For the figure it takes the displayed log interval width divided by 3.92 as the standard error and estimates DerSimonian–Laird variance separately for each pool. The three prospective rows give approximately 0.966 (0.750–1.245) and all four give 0.928 (0.806–1.069). These calculations use transcribed plot values. The underlying studies and the original pooling settings were not verified.
