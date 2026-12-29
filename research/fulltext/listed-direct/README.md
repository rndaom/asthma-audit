# Additional direct-search versions

The [selection rule](../listed.md) identifies 7,050 candidate files by matching the direct search to the PMC Cloud inventory. The [summary](summary.json) counts XML file versions. Use the commands below to verify the frozen rows and source matches. A flag asks for source inspection. A file without a flag might have no eligible comparison.

## First 250 versions

We retrieved 250 files for 250 PMCIDs. Of these, 190 contained tables and 42 contributed numerical comparisons. Of the 894 comparisons, one triggered a check. These counts describe the first 250 files in retrieval order.

[Table 3 of the school staff study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13718466/#T3) reports 1,034 of 1,387 respondents with a sore or dry throat and gives 75.5%. That fraction yields 74.5494%, which rounds directly to 74.5%. The other 36 count and percentage entries agree to one decimal place. We found no stated weighting for this cell. This is a symptom frequency in the author manuscript. We found no evidence that this difference changes the asthma results.

The first [review row](adjudications.csv) identifies the [versioned XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13718466.1/PMC13718466.1.xml), row, column, source hash and notice checks. The [published version](https://doi.org/10.1016/j.envpol.2026.129399) could differ.

## Versions 251–500

The next 250 files added 37 files with comparisons and two flags in a single article. Both refer to reversed interval endpoints in the COPD-only rows of a study that also included asthma. A [separate check of the smoking-group labels](../../replications/lung-screening/README.md) found that the reported percentages fit together when the smoking weights are exchanged. The published summaries cannot determine which labels the investigators intended.

Across the first 500 files representing 493 distinct PMCIDs, 498 were parsed and two were excluded as case reports. Of 380 files with tables, 79 contributed to 1,721 numerical comparisons. We checked all three flagged items against the manuscripts.

## Versions 501–1,200

The next 700 files added 17 flags in nine papers. Of these, eight concern discrepancies under the stated checks, seven came from reading the wrong kind of number, one was consistent with double rounding and one remains uncertain. For example, a variance of 2.17 and six predictor counts in a simulation were mistaken for probabilities. In the [walking study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10039461/), truncating a standard error could explain a difference that ordinary rounding cannot.

Two papers about emergency visits deserve closer attention.

- In the [pediatric referral study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10939958/), the prior hospitalization coefficient is 0.91 with standard error 0.28. Those imply an odds ratio of 2.48 and a two-sided Wald probability of about 0.0012. The reported ratio of 1.34, its interval of 0.77 to 2.30, the printed probability of 0.29 and the narrative agree more closely with each other. The conflict matters for this predictor. The age result retains its direction if the printed 0.001 was intended as an upper threshold.
- In the [adult follow-up study, Appendix B](https://pmc.ncbi.nlm.nih.gov/articles/PMC10014489/#APP2), all four non-reference probabilities in the race and ethnicity block equal the adjacent upper confidence limits. Three exceed one. The fourth, 0.90, accompanied an estimate of 0.32 with limits 0.12 to 0.9. A two-sided log-Wald reconstruction gives about 0.027 and stays below 0.05 across rounding choices. This fourth value illustrates a problem missed by checking only for probabilities outside zero to one. The appendix covers 2,072 encounters with a recorded primary care provider. The main follow-up comparison in Table 3 uses 4,365 encounters. Its estimate of 1.05 and interval of 0.69 to 1.61 are consistent with the main narrative.

[Recheck the calculations](emergency_checks.py) using the printed values. They assume conventional Wald tests and symmetric limits on the log scale. Neither assumption recovers the original statistical output. The 0.90 in Appendix B is an additional comparison within the same table and is excluded from the automated flag count.

Across the first 1,200 files (1,184 distinct PMCIDs), 227 files contributed 5,493 comparisons. All 20 flagged items in 11 files have review rows. The scope field describes the article. Some flagged cells concern other outcomes or combined asthma and COPD populations. Version suffixes such as 319 are the keys assigned in the PMC archive. They do not count revisions.

```sh
python3 -B research/fulltext/listed-direct/emergency_checks.py
python -B research/fulltext/listed.py direct verify
python -B research/fulltext/verify_reviews.py listed-direct 0 1200 listed-direct
```
