# Asthma diagnoses as a share of emergency visits

[Table 2 of the New York City study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8966116/#t0010) compares emergency visits by people under 21 at public hospitals in 2019 and 2020. The [direct review](../../fulltext/review-17500/adjudications.csv#L6) flagged a relative risk outside its interval in the minor complaints row. We checked the two asthma rows separately.

## Counts and shares give different comparisons

For asthma visits ending in discharge, the early count fell from 2,881 to 676, a 76.5% decline. Over the same dates total visits fell from 62,846 to 18,001. The share of visits with this diagnosis fell from 4.58% to 3.76%, a relative decline of 18.1%.

| Diagnosis and period | Visits in 2019 | Visits in 2020 | Count change | Change in share, percentage points | Ratio of shares (95% CI) |
|---|---:|---:|---:|---:|---:|
| Status asthmaticus, early | 433 | 103 | −76.2% | −0.117 | 0.830 (0.670–1.029) |
| Status asthmaticus, late | 822 | 255 | −69.0% | −0.173 | 0.727 (0.632–0.837) |
| Asthma and discharged, early | 2,881 | 676 | −76.5% | −0.829 | 0.819 (0.755–0.889) |
| Asthma and discharged, late | 5,788 | 1,337 | −76.9% | −2.049 | 0.542 (0.511–0.574) |

Early covers March 7 through June 7. Late covers June 8 through December 31, with 129,465 and 55,215 visits respectively. All four ratios and their limits match the table to one decimal. The late change of −2.049 points rounds to −2.0 directly or −2.1 after rounding to −2.05 and then away from zero at the tie. The table prints −2.1. The early discharge count change is −76.54% versus −76% printed, compatible with truncation.

## Other rows in the same table

- **Minor complaints and discharged, late.** The counts 57,987 and 30,987 give a ratio of 1.253 (1.241–1.265). The printed 1.3 is consistent with rounding. Its interval of 1.0 to 1.0 would fit the earlier period in the same row. The adjacent chest pain row gives a late upper limit of 1.3 versus 1.434 calculated.
- **Other ESI 3/4/5 and discharged, early.** The 2020 share is 7,172/18,001 (39.84%) versus 40.0% printed. The change from 2019 is +0.045 points versus +0.2 printed.
- **Otitis media, late.** The counts give −2.258 points (−2.397 to −2.118). The printed limits agree to one decimal, but the point estimate is −2.4.
- **Cough or viral respiratory infection, early.** The table gives −0.2 points with limits −0.7 to −0.3. The counts give −0.219 (−0.728 to **+0.290**). The sign of the upper limit changes whether the interval includes zero.
- **Visit shares, late.** With the column totals, status epilepticus accounts for 216/129,465 and 176/55,215, or 0.17% and 0.32%. The printed 1.9% and 2.7% match the rounded early-period ratio and its lower limit in reverse order. The COVID-19 row gives 199 visits (2.4%), whereas 199/55,215 gives 0.36%.
- **Count changes.** The early fever or other viral infection count fell from 6,285 to 1,673. The percentage column gives 73 without a minus sign. Extramural deliveries fell from 14 to 10 and from 25 to 20, changes of −28.6% and −20% versus −54% and −25%.

These comparisons cannot determine how any discrepancy arose. Visits may include multiple diagnoses, and the study does not give an independent population denominator for either period. Neither visit counts nor their shares measure population incidence.

## Reproduction

Run [check.py](check.py) with Python 3. Optionally pass the path to the [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC8966116.1/PMC8966116.1.xml) to verify its SHA-256 and the transcribed counts. The script counts rows from the first header and reports 2020 relative to 2019. It uses independent binomial variances for differences, log-Wald intervals for ratios and 1.96 standard errors. These are checks on published summaries. They do not account for repeat visits or clustering. The original review found no linked correction in PubMed or Crossref.
