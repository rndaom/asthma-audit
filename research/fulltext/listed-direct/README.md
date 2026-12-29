# Additional direct-search versions

The [selection rule](../listed.md) identifies 7,050 candidate files by matching the direct search to the PMC Cloud inventory. The [summary](summary.json) counts XML file versions. Use the commands below to verify the frozen rows and source matches. A flag asks for source inspection. A file without a flag might have no eligible comparison.

## First 250 versions

We retrieved 250 files for 250 PMCIDs. Of these, 190 contained tables and 42 contributed numerical comparisons. Of the 894 comparisons, one triggered a check. These counts describe the first 250 files in retrieval order.

[Table 3 of the school staff study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13718466/#T3) reports 1,034 of 1,387 respondents with a sore or dry throat and gives 75.5%. That fraction yields 74.5494%, which rounds directly to 74.5%. The other 36 count and percentage entries agree to one decimal place. We found no stated weighting for this cell. This is a symptom frequency in the author manuscript. We found no evidence that this difference changes the asthma results.

The first [review row](adjudications.csv) identifies the [versioned XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13718466.1/PMC13718466.1.xml), row, column, source hash and notice checks. The [published version](https://doi.org/10.1016/j.envpol.2026.129399) could differ.

## Versions 251–500

The next 250 files added 37 files with comparisons and two flags in a single article. Both refer to reversed interval endpoints in the COPD-only rows of a study that also included asthma. A [separate check of the smoking-group labels](../../replications/lung-screening/README.md) found that the reported percentages fit together when the smoking weights are exchanged. The published summaries cannot determine which labels the investigators intended.

Across 500 files representing 493 distinct PMCIDs, 498 were parsed and two were excluded as case reports. Of 380 files with tables, 79 contributed to 1,721 numerical comparisons. We checked all three flagged items against the manuscripts.

```sh
python -B research/fulltext/listed.py direct verify
python -B research/fulltext/verify_reviews.py listed-direct 0 500 listed-direct
```
