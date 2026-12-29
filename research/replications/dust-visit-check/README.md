# Dust and pediatric emergency visits in Nagasaki

In [Nakamura et al., Journal of Epidemiology](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/), the humidity comparison does not reproduce from the published summaries under either common two-sample t test. The abstract and main text also give slightly different numbers for the same association with asthma visits. Both versions place the entire confidence interval above one. These discrepancies do not reverse the reported direction.

[Follow the estimates into later reviews](citations/README.md). Two reviews use numbers consistent with the original abstract. A separate review used adjusted estimates, and its four-day result reproduces from those values.

## The humidity comparison

[Table 2, final row](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/#tbl02) compares 321 days without Asian dust (mean 67.49%, SD 13.3) and 47 days with dust (mean 67.2%, SD 8.4). A superscript b identifies a t test. The displayed probability is 0.56.

| Independent two-sample calculation | Absolute t | Two-sided p | Conservative lower bound on p allowing rounding |
| --- | ---: | ---: | ---: |
| Common variance | 0.1452 | 0.8846 | 0.8623 |
| Welch | 0.2024 | 0.8401 | 0.8086 |

The largest mean difference allowed by the displayed precision is 67.495 − 67.15 = 0.345. The smallest standard deviations are 13.25 and 8.35. Combining those extremes maximizes the absolute statistic. Even the normal reference distribution gives a two-sided probability well above 0.565. The table gives lower bounds rounded down. A different test, day selection or an incorrect label could explain the difference. The daily observations needed to test those possibilities were unavailable here. This comparison concerns weather on the two sets of days.

## Which estimate is being cited?

For school children four days after a dust event, the [abstract](https://pubmed.ncbi.nlm.nih.gov/27180931/) gives a crude odds ratio of 1.829 (1.179–2.806). The Results paragraph accompanying [Figure 3A](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/#fig03) gives 1.820 (1.179–2.808). The geometric midpoints are 1.8189 and 1.8195 respectively. The latter agrees with 1.820 after rounding. The graph lacks the precision to settle the last digits.

[Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/#tbl03) gives a separate estimate of 1.807 (1.163–2.809) for lag 4 after adjusting for temperature and humidity. It should not be substituted for the crude estimate.

## Manual recovery of the tables

The [direct inventory](../../fulltext/direct/files.csv) records `pairs=ValueError` for this XML. Four blank formatting cells have a nonnumeric column span in the second header row of Tables 3 and 4. The [t screen](../../../scripts/tables.py) stopped when interpreting those spans. We checked all four tables. None prints a t statistic paired with a probability. The published humidity summaries permit a separate calculation.

The interval screen also excludes headings with row spans. Following the four-row stub and the eight effect columns recovers [176 adjusted estimates](intervals.csv) across Tables 3 and 4. Each table has six single-day labels and five additional labels beginning with zero. The labels retain the original distinction between Lag 3 and Lag 03. Table 3 covers school children with asthma visits. Table 4 covers preschool children with respiratory visits. The columns are alternative adjustments of the same study.

All estimates fall within their intervals. Allowing 0.0005 on each displayed value, 175 intervals could be symmetric on the log scale. The exception is Table 3, Lag 03, sulfur dioxide, 1.036 (0.718–1.485). The estimate squared and product of the bounds cannot agree within rounding. Asymmetric intervals are possible and the interval spans one. This is a conditional check. The count totals in Table 1 also reconcile by age group, sex, year and month.

## Reproduction and limits

Run `python3 -B research/replications/dust-visit-check/check.py` from the project root. Pass `--xml PATH` for a full check against the [archived XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC5083323.1/PMC5083323.1.xml), including the digest, all 176 locations, Table 1 margins, Table 2 inputs and the two text estimates. In the CSV, base denotes temperature and humidity. The other columns add the listed adjustment to that base.

Checked December 28, 2026. The [PubMed record](https://pubmed.ncbi.nlm.nih.gov/27180931/) and [Europe PMC](https://europepmc.org/article/MED/27180931) showed no linked correction. Crossref returned a rate limit. One public XML version was listed. These checks cannot rule out other changes.
