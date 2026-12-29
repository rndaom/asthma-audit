# Broad full-text review, records 96,264–100,000

The [screening inventory](../broad/files.csv) adds 3,737 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 148 flags from 45 articles, including six pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV96263-001 through BREV96263-148.

| Outcome | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|
| Numerical or table discrepancy | 39 | 17 | 14 | 70 |
| Column or scale mismatch in screening | 3 | 58 | 5 | 66 |
| Plausible denominator or rounding explanation | 4 | 3 | 4 | 11 |
| Unresolved | 0 | 1 | 0 | 1 |
| Total | 46 | 79 | 23 | 148 |

Of the 45 articles, 18 concern respiratory or allergy topics, 14 mention asthma incidentally and 13 are other broad matches. None is a direct asthma study. Thirty-seven have at least one discrepancy among the selected entries. These counts describe the flagged sample. They cannot estimate prevalence across the literature.

## Findings that affect reported claims

- [COVID-19 severity, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC8857879/) reports an odds ratio of 6.7 for mean platelet volume and limits of 1.32–3.68. The results give 6.67. Both estimates exceed the upper bound. The geometric center of the interval is 2.204. The analysis identifies platelet volume as a predictor, but its reported magnitude remains uncertain. The asthma counts are a separate comorbidity comparison.
- [Reflux and sleep, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8863731/) gives Wald statistics of 12.469 and 12.558 for high-fat diet and sleep quality. With one degree of freedom these imply P near 0.00041 and 0.00039. The table and abstract give 0.012 and 0.007. The comparisons remain below 0.05.
- [Renal dysfunction, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC12249259/) accounts for two discrepancies, one small difference compatible with truncation and one unresolved comparison. For antibiotics, 1.106 divided by 0.719 gives a two-sided normal P near 0.124 versus 0.054 in the table. A different test could account for the difference. The original output was unavailable.

## Checks on alternative explanations

- [Tables 2 and 4–7 of PMC11424805](https://pmc.ncbi.nlm.nih.gov/articles/PMC11424805/) account for 48 flags. After allowing for rounding, the product of the t statistic and standard error is compatible with the interval midpoint in all 48 rows. A standardized coefficient alongside an original-scale standard error could explain the screen. In [PMC11002501, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11002501/), dividing the printed standard errors by the odds ratios reproduces the three flagged P values to their displayed precision.
- [Seasonal coronavirus and COVID-19, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9284965/) gives 46/67 and 26/61 ICU discharges, or 68.66% and 42.62%. Both versions print 73% and 43.3%. Denominators of 63 and 60 would fit both percentages and give Pearson P near 0.00084, rounding to the published 0.001. The printed counts give 0.00302. A restricted subset is possible but unverified. The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC10788996/) concerns virus naming.
- The [retracted thoracoscopy paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9448614/) contributes five incompatible pairs under a two-sided t test. The [publisher's notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC10551538/) is separate from this arithmetic check.

## Verification

Checked 28 December 2026 Eastern time. All 45 archived version 1 XML digests match the inventory. The [version catalog](../../discovery/pmc/versions.csv) lists a second version only for PMC9284965 in this slice. Its four tables were unchanged. The review checked available PubMed and Europe PMC records. Two XML files lacked PubMed IDs and Crossref rate limits prevented complete update searches. Additional notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 96263 100000 broad-review-96263
```
