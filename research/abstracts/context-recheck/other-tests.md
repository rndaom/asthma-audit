# When two P values fall on the same side of 0.05

Checked 29 December 2026. These selected follow-ups are separate from the [threshold comparison](meta.md). The [calculation](other-tests.py) estimates the standard error from the width of the printed 95% interval on the log scale divided by 3.92. It then applies a two-sided normal test to the log ratio. This assumes a log-Wald interval and matching effect test. Several methods or different tests can give other results.

## Asthma exacerbations

In the [review of short-acting bronchodilator use](https://pmc.ncbi.nlm.nih.gov/articles/PMC12186600/), the abstract gives P < 0.001 alongside both risk ratios below. In Figure 2 the same threshold appears beside each heterogeneity statistic.

| Figure | Risk ratio (95% CI) | I² | Approximate effect P |
|---|---|---:|---:|
| 2A, overall | 1.93 (1.24–3.03) | 99.9% | 0.0039 |
| 2B, cross-sectional studies | 2.23 (1.04–4.77) | 99.7% | 0.0390 |

The abstract does not specify which test each P describes. The cross-sectional studies also contribute to the overall estimate. The two rows are overlapping summaries.

## TLR9 and asthma

In [Table 2 of the genetic association review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4341334/), the TLR9 −1237 TT versus CC odds ratio of 0.408 (0.163–1.021) implies P near 0.0554. The abstract and table print 0.065. Figure 5 reports P = 0.055 for a different contrast, T versus C alleles. It cannot resolve the genotype comparison.

Two further checks concern that section of Table 2.

* For TT versus TC plus CC, 0.950 (0.570–1.583) gives P near 0.844. The printed 0.223 matches the heterogeneity test implied by three studies and I² of 33.33% (Q about 3 with two degrees of freedom).
* For TC versus CC and TT versus TC, Results gives 0.01 and 0.498. The corresponding table rows give 0.498 and 0.876. The intended estimates remain uncertain.

## Respiratory infections

In the [delivery-mode review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7662709/), the respiratory infection odds ratio is 1.30 (1.06–1.60). Figure 3 gives Z = 2.54 and P = 0.01, consistent with a two-sided P near 0.011. The abstract and Results give 0.001. The figure's heterogeneity P is below 0.00001. This discrepancy concerns respiratory infections only. Asthma has a [separate plot and denominator check](delivery.md).

Run `python3 -B research/abstracts/context-recheck/other-tests.py` from the repository root.
