# How many independent comparisons support the heart disease estimate?

[Jiang et al. (2025)](https://doi.org/10.1177/17534666251333965) report a relative risk of 1.30 for cardiovascular disease in people with asthma. [Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig1-17534666251333965) contains **30 estimates from 22 papers**. Six papers contribute 14 estimates with 49.74% of the displayed weight. For example, one Australian cohort contributes overall cardiovascular disease, coronary disease and heart failure.

We tested how much this matters. Selecting a single result from each of the 22 papers in all 144 possible ways gave pooled estimates from **1.26 to 1.36**. The association stayed positive throughout. The magnitude depends on which outcomes the calculation includes. Papers can also share participants. These observational comparisons cannot establish causation or give a person's absolute risk.

This check covers disease occurrence and the participant counts. The [mortality analysis](../README.md) addresses a separate question.

## Counting people

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#table1-17534666251333965) lists 29 studies spanning both questions. The [29 displayed counts](participants.csv) sum to **11,918,065**. The abstract and text give **11,380,027**, a difference of 538,038. The counts for references 25 and 44 sum to that difference. So do 95 other combinations. The arithmetic cannot show which counts the authors used.

Neither total measures distinct participants reliably. The [source notes](evidence.csv) distinguish enrolment, analysis and follow-up. They link each table row to the corresponding PubMed record and identify where we had only an abstract or preview.

- [Reference 25](https://pubmed.ncbi.nlm.nih.gov/33371008/) starts with 91,692 people with spirometry. Figure 3 reports adjusted comparisons among 51,763 participants across several respiratory groups.
- [Reference 28](../../finland-rates/README.md) lists 4,958 invitations. The Finnish sample had 3,792 respondents. The [thesis flow chart](https://helda.helsinki.fi/server/api/core/bitstreams/9eab7a09-343a-44ef-a124-df524ed89317/content) places the 2,941 complete cases in reference 43 within that sample. The two papers address different outcomes.
- [Reference 46](../../danish-mortality/README.md) lists all 57,053 enrollees. The analysis of mortality after asthma onset involved 785 of them.
- [Reference 39](https://pubmed.ncbi.nlm.nih.gov/37865213/) illustrates why a difference from an abstract alone is insufficient. The review count of 337,756 agrees with the article's Results, though the abstract gives 366,387.

## Recalculating the figures

The [transcription](plots.csv) numbers rows from the top of each figure, excluding subtotals. We use the ratios and limits as displayed. A numerical match supports a possible calculation. It cannot confirm the original code, unrounded inputs or conversion of each source measure.

| Figure and outcome | Rows | Distinct references | Recalculation with conventional 95% limits | Modified Hartung–Knapp limits |
| --- | ---: | ---: | --- | --- |
| 1, cardiovascular disease | 30 | 22 | 1.305 (1.201–1.419) | 1.196–1.425 |
| 2, coronary heart disease | 15 | 15 | 1.346 (1.273–1.422) | 1.238–1.463 |
| 3, angina | 3 | 3 | 1.480 (1.160–1.888) | 0.867–2.526 |
| 3, myocardial infarction | 3 | 3 | 1.326 (1.247–1.409) | 1.153–1.525 |
| 3, heart failure | 5 | 5 | 1.526 (1.042–2.234) | 0.889–2.619 |
| 3, atrial fibrillation | 3 | 3 | 1.149 (0.961–1.373) | 0.777–1.700 |

For Figure 1 the largest difference in weight was 0.030 percentage points. Heterogeneity was high, with I² of 96.89% against 97.0% printed. The Egger test from the displayed rows gave P = 0.552 against 0.559. All three comparisons use rounded inputs and treat the rows as independent. The modified limits protect against some small-sample uncertainty but still assume independent rows. For angina and heart failure the modified intervals include 1. For atrial fibrillation both conventional and modified intervals include 1.

The text cites 15 papers for specific disease types. [Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig2-17534666251333965) has 15 references, including 19, which is absent from that citation list. [Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig3-17534666251333965) adds references 20 and 36 to the Figure 2 set. Together the plots use 17 references. The text's list omits 19 and 36. The atrial fibrillation comparison appears in the plot.

### What the omission plot checks

The [supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#suppl1-17534666251333965) contains a 30-line sensitivity plot in Figure S2. Leaving out each plotted result separately gives 1.279 to 1.323. Leaving out each entire paper, including all its outcomes, gives 1.272 to 1.328. The former exercise can retain other results from the very same participants.

We recorded [the marker centers and interval endpoints](s2_pixels.csv) in the 885 by 590 embedded image, with horizontal coordinates starting at zero. Mapping the extreme recalculated limits linearly to the extreme displayed caps at x = 82 and 821 gives [residuals](s2_residuals.csv) of at most 1.27 pixels for centers and 2.07 pixels for limits. The extremes calibrate the scale. Agreement of the intervening marks supports the single-row interpretation.

### One estimate per paper or cohort

These are [sensitivity ranges](selections.csv), with no preference for larger or smaller effects. Each choice changes the mix of outcomes.

| Selection rule | Rows retained | Combinations | Range of pooled estimates |
| --- | ---: | ---: | ---: |
| One outcome per reference | 22 | 144 | 1.258–1.362 |
| Also group papers from ARIC, MESA and HUNT in pairs | 19 | 1,152 | 1.259–1.414 |

In both exercises every modified interval stayed above 1. We grouped references 30 and 33 (ARIC), 36 and 37 (MESA), and 19 and 20 (HUNT) for the second exercise. If the two [ARIC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2396340/) samples of 14,567 and [13,501](https://pubmed.ncbi.nlm.nih.gov/16061703/) are both subsets of the original 15,792, at least 12,276 participants are common to them. Similarly the [MESA samples](https://pubmed.ncbi.nlm.nih.gov/32013555/) of 6,615 and [6,792](https://pmc.ncbi.nlm.nih.gov/articles/PMC4441553/) out of 6,814 must share at least 6,593 participants under that assumption. The exact HUNT overlap is unknown. Sharing a participant does not mean the same event was counted twice.

Selecting only the six rows labeled overall cardiovascular disease gives 1.183 (1.145–1.222). This narrower definition drops 16 papers. It addresses a different mix of populations and outcomes.

## Which effects enter the pool?

The Methods describe conversion from hazards and odds to risks. The necessary baseline risks and time horizons are unavailable for some comparisons. We used the plotted values without inferring a conversion history.

- **Two comparisons with uncertain timing or comparator.** [Carter et al.](https://pubmed.ncbi.nlm.nih.gov/30846341/) studied hospital patients. An [indexed copy of Table 2](https://www.scribd.com/document/1069881407/Association-of-Cardiovascular-Disease-with-respiratory-disease) shows odds ratios for coexisting disease of 1.483, 1.057 and 1.016, close to the three plotted estimates. The timing of first disease onset is unclear. We did not verify these cells against the publisher PDF. [Hung et al.](../angina-comparison/README.md) compared two selected coronary disease groups. Omitting all four entries from these two papers gives 1.310 (1.195–1.436) for Figure 1.
- **Shared controls.** For seven plotted estimates we pooled [16 subgroup results](strata.csv) from the cited studies as if independent. Six of the seven [recalculations](strata_check.csv) reproduce the point and both limits to two decimals. In five of those six, at least two subgroups share a reference group. The exception is the comparison of women and men in reference 26. For reference 36 the reconstructed upper limit is 1.67 against 1.68. Without within-study covariance we cannot establish the correct precision.
- **A source match after checking adjustment.** [Yun et al., Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3538394/) gives 1.47 before adjustment and 1.50 (1.07–2.10) after adjustment. The latter matches the plot. The article appeared in 2012, whereas the table and plot say 2011.
- **Subgroups.** Figure S6 contains seven pairs from six references. Pairing each female result with the male result for the same outcome and pooling the log differences gives a female-to-male ratio of 1.145 (1.089–1.204). This exploratory comparison assumes independence between strata and across pairs. Reference 27 contributes two outcomes. Removing both gives 1.207 (1.107–1.316). Differences in adjustment or baseline risks can affect the comparison. The Oceania subgroup in Figure S8 draws all three entries from one paper. Differences between those outcomes cannot measure variation between studies in that region.

## Reproduction and limits

From the repository root run

```sh
python3 -B research/replications/cardiovascular-mortality/incidence/reproduce.py --check
```

The script uses the [parent calculation](../recalculate.py) and the Python standard library. It estimates the standard error of each log ratio as ln(upper limit / lower limit) / 3.92. It then pools with the DerSimonian–Laird random-effects method. Conventional limits use 1.96. Hartung–Knapp limits use a t quantile with one fewer degree of freedom than rows. The modified version sets a floor of 1 on the variance multiplier. The [full results](estimates.csv) include the design, region and coding splits in Figures S7–S9, single omissions and alternative outcome selections. Blank weight differences indicate no printed weights were compared. The script checks numerical reproduction and file consistency. The source interpretations require reading the originals.

On 29 December 2026, among PubMed records for the review and its 29 references, we found one linked erratum, [PMID 39401976](https://pubmed.ncbi.nlm.nih.gov/39401976/) for reference 28. It left both plotted cardiac rows unchanged. No linked retraction or expression of concern appeared in the records checked. A missing link cannot exclude an unindexed update.
