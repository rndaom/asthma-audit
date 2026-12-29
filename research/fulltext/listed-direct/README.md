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

## Versions 1,201–1,800

The next 600 files contributed 12 flags in eight articles. Seven flags identified numerical or display discrepancies, one is consistent with two rounding steps, and four came from a subheading that switched the columns from tests to bootstrap confidence limits. Across 1,800 files covering 1,779 distinct PMCIDs, 354 files contributed 8,178 comparisons. All 32 flags in 19 files have [review rows](adjudications.csv).

The [polyp recurrence follow-up](../../replications/polyp-recurrence/README.md) checks the one flagged asthma row and nine other entries in the same regression table. Four additional probability labels conflict with standard two-sided tests. Both asthma coefficients still meet their reported probability thresholds.

The clearest denominator example concerns the **COVID-SimpleLab score**. [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8343954/) labels mortality as the number of deaths divided by the stratum total. In the group used to develop the score, two displayed percentages match the number of deaths divided by the number of survivors instead.

| Stratum | Deaths / total | Printed | Deaths per 100 people | Deaths per 100 survivors |
|---|---:|---:|---:|---:|
| Moderate | 10 / 131 | 8.3% | 7.63 | 8.26 |
| High | 58 / 185 | 45.7% | 31.35 | 45.67 |

The [journal manuscript, p. 19](https://www.jabfm.org/sites/default/files/COVID_20-0464.pdf#page=19) shows both pairs. The counts reproduce the corresponding likelihood ratios of 0.46 and 2.53. All three validation percentages and the six percentages for the separate NoLab score follow the stated denominator. This check concerns COVID-19 deaths. Asthma is one predictor in the SimpleLab score. The arithmetic cannot establish which calculation was performed.

The [atopy study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10012391/) reports 5.35% for one death in 23. The counts give 4.35% and reproduce the printed two-sided Fisher test against 31 deaths in 177 controls. [Recheck both examples](denominators.py) from the counts.

## Versions 1,801–2,400

The next 600 files contributed seven discrepancies in six manuscripts. Two came from a [study of peer-led asthma education](https://pmc.ncbi.nlm.nih.gov/articles/PMC7047519/). The displayed t statistics in Table 2 (session 1) and Table 4 (skills) are too small in absolute value to produce the accompanying two-sided probabilities, even allowing rounding. Both comparisons remain above 0.05. Table 2’s group summaries are consistent with the printed probability if a Welch test was used.

The [influenza cohort, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7612747/) reports 30.1% next to 8 of 26. The counts yield 30.77% and reproduce the reported odds ratio and Fisher test. This discrepancy concerns a descriptive percentage.

## Versions 2,401–3,600

These 1,200 additional files produced 22 flags in 11 manuscripts. Fourteen entries were internally inconsistent, three can be explained by rounding in two stages, and five came from a change of heading within [Table 3 of the adolescent study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6586550/). The five numbers are adjusted odds ratios.

Several denominator choices can be tested using the published tables.

- In [the Colorado study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6943943/), reliever use of 1,240/2,687 is 46.148%. Rounding twice can give the printed 46.2%. Separately, the three asthma control categories total 540 observations and the percentages fit 540, although the table lists 543. Three scores may have lacked classifications.
- [The preterm infant study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5860938/), gives 9%, 7% and 4% for multiple gestation. Dividing each count by all 70 infants reproduces those percentages. The denominators beside the counts yield about 21%, 23% and 15% within the three groups.
- [The emergency care study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5117360/), prints `P=084` for nebulizer use by emergency department preference. Assuming two exhaustive subgroups, 115 valid responses and ordinary rounding, the printed percentages imply 38/38 and 71/77. A one-sided Fisher test gives 0.08426, consistent with a missing decimal. A two-sided test gives 0.17574. The test choice is unconfirmed. Neither calculation crosses 0.05.

## Versions 3,601–4,800

The next 1,200 files produced 23 flags in 13 manuscripts. Nineteen entries show reporting or arithmetic inconsistencies under the stated checks. Four percentages fit rounding in two stages. The [review rows](adjudications.csv) distinguish small precision differences and reversed displays from unusable intervals. None of these 23 items alone establishes a change in a main conclusion.

- [Table III of the five-cohort childhood study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/) has three flagged percentages. For example, rounding 15/38 to 39.5% and then to a whole percentage gives the printed 40%. Separately, the PACMAN row for combined inhaled corticosteroid and leukotriene receptor antagonist use shows 1/0 (11%) in the GG column. Tables I and II list 23 participants. If the first two groups of 5 and 9 are disjoint and complete apart from the third group, 9 remain and 1/9 rounds to 11%. This cell was outside the flag count. The [follow-up across five cohorts](../../replications/childhood-exacerbations/README.md) checks a separate discrepancy in PASS and recalculates the main result without that cohort.
- In the [glioma study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4454363/), the text assigns two pairs of atopy counts and percentages to the opposite sites from the table. Exchanging site denominators reduces all four discrepancies but leaves differences of 0.06 to 0.56 percentage points. Missing responses could account for those residuals. The exposure combines asthma with other conditions.
- In the [study of seasonal exacerbations, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4461505/), 27 of 188 is 14.36%. The text and table both give 14.5%. A denominator of 186 would fit that percentage. Summer remains the season with the lowest proportion.

Across 4,800 files (4,771 distinct PMCIDs), 942 files contributed 21,892 comparisons. All 84 flags in 49 manuscripts have review rows. Some filenames represent different versions of the same article.

```sh
python3 -B research/fulltext/listed-direct/additional_counts.py
python3 -B research/fulltext/listed-direct/denominators.py
python3 -B research/fulltext/listed-direct/emergency_checks.py
python -B research/fulltext/listed.py direct verify
python -B research/fulltext/verify_reviews.py listed-direct 0 4800 listed-direct
```
