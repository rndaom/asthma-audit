# Rate ordering in the abstract of PMID 21586508

29 December 2026 · [Trial screen, row 625](../README.md) · [Arithmetic and source checks](check.py)

The [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/21586508/) describes fewer exacerbations with 2×2 in each of three baseline strata. **Reading the two lists in parallel gives the opposite direction in the first two positions.** The retained [Europe PMC](https://europepmc.org/article/MED/21586508) and [publisher-deposited](https://api.crossref.org/works/10.1177/1753465811407236) abstracts give the same sequence. The abstract reports that none of the between-group differences in exacerbations within strata was statistically significant.

| Yearly rates in print order | First | Second | Third |
|---|---:|---:|---:|
| 2×2 | 0.268 | 0.172 | 0.094 |
| 1×2 | 0.232 | 0.138 | 0.764 |
| Difference, 2×2 minus 1×2 | +0.036 | +0.034 | −0.670 |

The rate sentence does not label the three positions. Rounding to three decimals cannot reverse these signs. A different order in the two lists could change the comparisons, but the abstract gives no instruction to reorder them.

## Limits of the article comparison

Only a partial indexed passage from the [publisher PDF](https://journals.sagepub.com/doi/pdf/10.1177/1753465811407236) was available for this comparison. The direct request returned 403. In the excerpt from page 292, Results, Exacerbations, the low, medium and high baseline strata appear to have annual rates of 0.094, 0.172 and 0.268 with 1×2 and 0.076, 0.138 and 0.232 with 2×2. Reversing the order within both excerpt lists and exchanging the group labels would match five abstract entries. The sixth would still differ, 0.076 versus 0.764. We could not check the complete page or establish a replacement value.

## Which population?

The abstract reports 1,339 participants in the high baseline stratum (17%) and 8,424 participants overall. [NCT00463866](https://clinicaltrials.gov/study/NCT00463866?tab=results) reports 4,203 and 4,221 randomized, with 195 and 176 lacking efficacy data after randomization. This leaves 4,008 and 4,045 in the primary results table. Dividing 1,339 by 8,424 gives 15.90%. Dividing by 8,053 gives 16.63%, which rounds to 17%. An analysis denominator could explain the percentage. The abstract does not establish the denominator used.

The registry reports overall mean severe exacerbation counts per participant over six months. Those counts cannot directly verify annual rates within each stratum. The [2012 correction](https://doi.org/10.1177/1753465812453517) is linked to this paper. The retained correction metadata does not say what changed.

Run `python3 check.py` for the arithmetic and inventory links. With the retained sources, add `--direct DIR --crossref DIR --registry DIR` for the Europe PMC pages, Crossref responses and registry archive. The optional `--excerpt FILE` checks only the saved transcription, without verifying the original page.
