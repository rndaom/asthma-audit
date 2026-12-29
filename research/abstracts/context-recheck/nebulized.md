# Four plots in an adult asthma review

The [review of nebulized magnesium](https://actamedindones.org/index.php/ijim/article/download/2563/pdf/11929#page=5) reports two different intervals for clinical severity. The aggregate counts support the interval in Figure 5. For respiratory rate, the upper limit changes sign between Figure 4 and the [abstract](https://pubmed.ncbi.nlm.nih.gov/38561891/).

Checked 29 December 2026. We reproduced all four plotted summaries and all nine displayed weights, using the inputs in the plots. MD denotes a mean difference in the original units. RR denotes a risk ratio.

| Figure | Plotted outcome | Recalculation, 95% interval | Comparison with the text |
|---|---|---|---|
| 3 | Oxygen saturation | MD 1.82 (−0.89 to 4.53) | Results use the label SMD, usually a standardized mean difference. The plot and the abstract use MD. |
| 4 | Respiratory rate | MD −1.72 (−3.10 to −0.35) | The abstract gives +0.35 for the upper limit. Results give −0.35 but label the estimate SMD. The plot gives Z = 2.46, consistent with P = 0.01 to two places. |
| 5 | Clinical severity | RR 0.29 (0.18 to 0.47) | The abstract and Results give 0.17 to 0.69. Results give P = 0.001. The plot gives Z = 4.95 and P < 0.00001. |
| 6 | Readmission | RR 1.00 (0.92 to 1.08) | The numbers agree with the abstract. The study contributing 98.9% of the weight measured a broader outcome. |

## What the events count

Figure 5 shows 11/60 versus 36/55 and 4/30 versus 13/30. The text cites studies 17 and 18. The second plotted row instead corresponds to reference 16 by study label, year and group sizes. The following checks suggest that events represent lack of relief.

* For the first row, [indexed trial text](https://ojs.zu.edu.pk/pjmd/article/download/452/188/904#page=4) gives 49 and 19 with relief at 120 minutes. Subtracting these from 60 and 55 gives 11 and 36. The reported 72% and 28% fit shares of the 68 reporting relief. The within-group percentages would be 81.7% and 34.5%. The direct trial PDF was unavailable for visual verification.
* For the second row, the review's own study summary on page 12 gives 26 and 17 with relief out of 30 per arm, leaving four and 13. The [primary abstract](https://pubmed.ncbi.nlm.nih.gov/20416389/) reports a different endpoint, emergency department admission, in five and 13 participants. With those counts the crude RR is 0.38 (0.16–0.94). The abstract's stated RR of 0.26 (0.079–0.870) matches a crude **odds ratio** and its log-Wald interval.

In Figure 6 the dominant row gives 261/332 versus 281/358, exactly the [seven-day admission counts](https://pubmed.ncbi.nlm.nih.gov/24429154/) in the 3Mg trial. Its [longer report](https://pubmed.ncbi.nlm.nih.gov/24731521/) includes admission after emergency treatment as well as admission during the next seven days. A previous discharge was not required. The counts cannot isolate readmissions.

That report also gives 52 versus 36 participants reporting side effects. Using the same group sizes gives a crude RR of 1.56 (1.05–2.32), P = 0.029, matching the numbers the review labels a hazard ratio. Counts alone cannot establish a time-to-event analysis.

## Four different admission counts in one trial

[Table 11 of the 3Mg report](https://www.ncbi.nlm.nih.gov/books/n/ukhta1822/pdf/#page=51) separates the admission outcomes. The table below transcribes the indexed PDF text for the two relevant groups. The original page image was unavailable. The [study abstract](https://pubmed.ncbi.nlm.nih.gov/24731521/) also describes the seven-day outcome.

| 3Mg outcome | Nebulized group, N = 332 | Placebo, N = 358 | Where these counts appear |
|---|---:|---:|---|
| Admitted at four hours | 254 | 278 | [Cochrane Analysis 1.4](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/68ff/6485984/8984efb734ad/nCD003898-CMP-001-04.jpg) |
| Subsequent admission within seven days | 15 | 7 | [Cochrane Analysis 1.6](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/68ff/6485984/ddf88f655986/nCD003898-CMP-001-06.jpg) |
| Subsequent admission after discharge at the first visit | 6 | 3 | Separate row in Table 11 |
| Any admission through seven days | 261 | 281 | Figure 6 of the adult review |

The trial counted unknown initial status as admission. This accounts for the seven-day totals of 254 + 6 + 1 = 261 and 278 + 3 + 0 = 281. Adding all subsequent admissions to the initial totals would count some participants twice.

Both Figure 6 and Cochrane Analysis 1.6 use 2/30 versus 3/30 in the smaller trial. **The choice of the 3Mg row changes the pooled RR and the precision.** With 15 versus 7 subsequent admissions, the same Mantel–Haenszel calculation gives 1.80 (0.84–3.87), matching Analysis 1.6. With any admission it gives 1.00 (0.92–1.08), matching Figure 6. Both intervals include one. The two analyses answer different questions.

The smaller trial also has distinct counts. [Table 1 of a separate review](https://www.frontiersin.org/journals/allergy/articles/10.3389/falgy.2023.1211949/full#T1) distinguishes 5/30 versus 13/30 emergency department admissions from 2/30 versus 7/30 hospital admissions. The latter match [the first-presentation analysis](../../registries/international/iran/findings.md#hospital-admissions-after-nebulized-magnesium). Only the emergency department counts were verified against the primary abstract. The smaller trial's full report was unavailable for checking the other outcomes. Its follow-up time is uncertain. The Analysis 1.6 footnote indicates seven days, but the [Cochrane text](https://pmc.ncbi.nlm.nih.gov/articles/PMC6485984/) describes the timing as unclear.

## Calculation and limits

Run `python3 -B research/abstracts/context-recheck/nebulized.py`. Figures 3 and 4 use inverse-variance weights with DerSimonian–Laird random effects and fixed effects respectively. Figures 5 and 6 use fixed Mantel–Haenszel risk ratios. The normal multiplier is 1.96. We used the displayed SD of 4.1 for the second row's first group in Figure 4. The study summary on page 12 gives 4.8 instead.

The retained index showed no correction link for the review. Reproducing the plots does not verify the choice of event, the source of each input or the clinical interpretation.
