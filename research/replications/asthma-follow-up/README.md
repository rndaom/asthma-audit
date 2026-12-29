# Asthma at five years in the PROBAT follow-up

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5955897/#Tab1) reports a **13.9 percentage point difference** in asthma at five years in the per-protocol analysis. Its printed 95% interval, **1.3 to 7.9**, excludes the estimate itself. The counts give 26/84 minus 15/88, or 13.91 points. A conventional unpooled normal interval gives **1.3 to 26.5**. This calculation reproduces the lower limit and suggests a much wider interval. It cannot establish the intended upper limit.

The [direct screen](../../fulltext/direct/files.csv) parsed this table without finding a comparison in the formats it checks. The discrepancy emerged while tracing a separate two-year outcome across papers.

## Check against the supplement

The [supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC5955897/#MOESM1) gives both groups in the first two data rows of Table S7. Its four unadjusted odds ratios and 95% limits reproduce from the counts to two decimals. The absolute differences below follow the direction of Table 1, first group minus second for asthma and second minus first for eczema. Odds ratios always compare the first group with the second.

| Outcome and analysis | Probiotic | Placebo | Printed difference (95% CI), points | Calculated difference (95% CI), points | S7 odds ratio (95% CI) |
|---|---:|---:|---:|---:|---:|
| Asthma, intention to treat | 43/183 | 40/187 | 2.1 (−6.4 to 10.6) | 2.1 (−6.4 to 10.6) | 1.13 (0.69–1.84) |
| Asthma, per protocol | 26/84 | 15/88 | 13.9 (1.3 to 7.9) | 13.9 (1.3 to 26.5) | 2.18 (1.06–4.50) |
| Eczema, intention to treat | 61/183 | 65/187 | 1.4 (−8.2 to 11.1) | 1.4 (−8.2 to 11.1) | 0.94 (0.61–1.44) |
| Eczema, per protocol | 29/84 | 33/88 | 3.0 (−11.4 to 17.3) | 3.0 (−11.4 to 17.3) | 0.88 (0.47–1.64) |

The discrepancy affects precision. Both intervals for the per-protocol asthma difference exclude zero. The larger intention-to-treat comparison includes zero. The per-protocol subset depends on adherence, and the paper reports multiple comparisons without adjustment. These calculations cannot establish a causal effect.

## Why the two-year counts differ

The [trial identifier](../../registries/international/isrctn/links.csv) links these three reports under ISRCTN26287422. At two years they use different sources or definitions.

- [Table 3 of the original trial report](https://pmc.ncbi.nlm.nih.gov/articles/PMC4215350/#ARCHDISCHILD2013305799TB3) includes all reported asthma, regardless of professional diagnosis. The [screening review](../../fulltext/broad-review-200000/README.md) examines 23/171 and 20/179 against 11.9% and 10.0%.
- [Table 5 of the participation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3706448/#pone-0067912-t005) gives 22/193 and 20/199 for doctor-diagnosed asthma in the unweighted whole sample. The numbers without that diagnosis are 171 and 179. This supports checking whether the first paper used noncases as denominators. The differing definitions and one extra reported case leave the intended denominators unresolved. Even 20/199 gives 10.0503%, which rounds to 10.1%.
- Table S6 of the electronic follow-up gives 23/209 and 17/213 for its two-year intention-to-treat comparison. The electronic definition uses prescription and diagnostic records. Table S9 compares the two sources for just 318 children with data in both. Those counts cannot resolve the fieldwork percentages.

## Reproduce

Run `python3 -B research/replications/asthma-follow-up/check.py`. For each group with proportion p and size n, the variance contribution is p(1−p)/n. The script adds both contributions, uses 1.96 standard errors for the difference and computes normal limits on the log odds ratio. Add `--sources DIR` to verify the five-year rows against the [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC5955897.1/PMC5955897.1.xml) and [original supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC5955897.1/41598_2018_25954_MOESM1_ESM.docx) saved together. The two-year counts were checked manually. A [separate calculation](fieldwork.md) examines the earlier study’s absolute differences and subgroup odds ratios.

The [three PubMed records](https://pubmed.ncbi.nlm.nih.gov/?term=29769554%2C24947281%2C23874465) had no linked correction or retraction in the 29 December 2026 check.
