# Seven comparisons of asthma abstracts with their forest plots

Checked 29 December 2026. These are selected follow-ups to the [abstract screen](meta.md). A forest plot shows which results were combined and can help identify the source of a number. Agreement with a plot does not independently validate the underlying studies.

## Six differences in measures, estimates or limits

| Review and location | Abstract | Check against the figure |
|---|---|---|
| [Asthma Control Test scores](https://pmc.ncbi.nlm.nih.gov/articles/PMC11575415/), Figure 2 | Odds ratio 1.18 (1.18–3.64) | The plot pools **mean differences**. From two pairs of means, standard deviations and sample sizes, the fixed-effect difference is 2.41 points (1.18–3.64), Z = 3.84. The abstract and Results use the lower limit as the estimate. |
| [Asthma control threshold](https://pmc.ncbi.nlm.nih.gov/articles/PMC13110661/), Figure 4B(i) | Odds ratio 2.51 (2.51–4.35) | Five rows with 384/725 and 269/731 meeting the threshold reproduce the plotted 2.51 (1.45–4.35) and all five weights. The abstract and Results repeat the estimate as the lower limit. |
| [Exacerbations](https://pmc.ncbi.nlm.nih.gov/articles/PMC9300755/), Figure 4B | Risk ratio 0.69 (0.41–0.88) | The common-effect row gives 0.69 (0.56–0.84). The random-effects row gives 0.60 (0.41–0.88). The abstract combines the first estimate with the second interval. The source of the mismatch is uncertain. |
| [Severe exacerbations](https://pmc.ncbi.nlm.nih.gov/articles/PMC8213339/), Figure 2, first subtotal | Risk ratio 0.86 (0.62–1.04) | The plot gives 0.80 (0.62–1.04). The four rounded inputs give approximately 0.797 (0.614–1.034). The next sentence in Results reports 0.86 for a separate annual rate comparison. |
| [Relapse at one to five days](https://pmc.ncbi.nlm.nih.gov/articles/PMC6923200/), Figure 2 | Risk ratio 1.46 (0.69–3.7) | The count replay gives 1.46 (0.69–3.07), as plotted. The abstract and Results both give 3.7. See the shared control below. |
| [Maternal asthma and autism spectrum disorder in female offspring](https://pmc.ncbi.nlm.nih.gov/articles/PMC12234711/), Figure 3b | Odds ratio 1.81 (0.72–4.25) | The two plotted rows reproduce 1.81 (0.72–4.52), P = 0.205. The upper limit in Results and Discussion also reads 4.25. |

For Figure 4B of the exacerbation review, using the plotted between-study variance of 0.1348 reproduces all seven random-effects weights at the displayed precision. The normal effect test gives P ≈ 0.0083 and the heterogeneity test gives P ≈ 0.0099. Either fits the abstract’s P < 0.01. The replay uses a half-count adjustment in the single row with zero events in one group. The exact software options remain unknown.

### Shared control in the relapse review

Table 1 lists two groups of 29 and one comparison group of 23 for reference 19. Figure 2 pairs both 7/29 and 6/29 with 4/23. Treating the comparisons as independent gives the shared control two contributions. Combining the two groups and counting 4/23 once changes the short-term result to 1.56 (0.62–3.89) under the same inverse-variance calculation. The row with zero events in both groups contributes no weight.

The [cited study’s abstract](https://pubmed.ncbi.nlm.nih.gov/32419935/) says 60 children in three groups of 20. That differs from the 81 implied by Table 1. The calculation illustrates dependence on the review’s inputs. We could not establish which denominators belong in a revised analysis.

## A seventh plot illustrates the effect of scale

In the [asthma or wheeze analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9602204/), Figure 2 and the abstract agree on a risk ratio of 0.62 (0.34–0.91). Pooling the seven ratios directly reproduces all seven weights within 0.005 percentage points. The plot places P = 0.005 beside I² = 67.4%. The heterogeneity test gives P = 0.0053 and the normal test against a ratio of one gives P = 0.0097.

Pooling log ratios instead changes the last row’s weight from 20.80% to 4.14%. The back-transformed estimate is 0.724 (0.525–0.999). With a modified Knapp–Hartung interval it is 0.464–1.131. The upper normal limit is close to one and depends on rounded inputs. These sensitivity checks do not establish a treatment effect.

## Reproduction

Run `python3 -B research/abstracts/context-recheck/plot-checks.py`. The [script](plot-checks.py) uses aggregate rows in plot order and the chi-square tail calculation in [pollen.py](pollen.py). For ratios it uses inverse variance on the log scale unless specified above, DerSimonian–Laird between-study variance unless supplied, and normal limits with 1.96. With only published intervals, it divides the width on the relevant scale by 3.92. The modified interval uses the larger of one and the residual mean square as the variance multiplier and a t critical value with six degrees of freedom. The checks reproduce selected quantities, without assuming identical software settings or independently verifying the original data.
