# Exhaled nitric oxide thresholds in BREATHE

[Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10026007/#TB5) compares four groups within each asthma severity category. Two of the 16 fractions at the 25 and 50 ppb thresholds disagree with their percentages. The choice of which number to retain changes whether one comparison meets the paper's stated cutoff of 0.0001.

| At least 50 ppb | Printed | From the fraction | What else fits |
|---|---|---|---|
| Severe asthma, elevated blood eosinophils only | 3/8 (13%) | 37.5% | 1/8 gives 12.5%, or 13% with half-up rounding. |
| Mild-to-moderate asthma, both blood and sputum eosinophils elevated | 17/40 (39%) | 42.5% | No integer count out of 40 rounds to 39%. A nearby fraction, 16/41, gives 39.02%. |

The severe group has the same 3/8 count one row up, at 25 ppb, where the paper gives 38%. The continuous summary immediately above that gives a median of 17 and upper quartile of 39 ppb. If three of eight observations were at least 50, the sixth ordered observation would be at least 50. An upper quartile calculated from observations six and seven, including ordinary linear interpolation, would then be at least 50. This check assumes the same eight observations and a compatible quartile convention. Copying the count from the adjacent row is one possibility. Neither the summary nor the percentage establishes a corrected count.

## Do the tests agree?

| Severity and threshold | Printed P | Recalculation from the printed fractions |
|---|---|---|
| Severe, 25 ppb | 0.0004 | 0.0003663 by Fisher's exact test |
| Severe, 50 ppb | <0.0001 | 0.0000804 by Fisher's exact test |
| Mild-to-moderate, 25 ppb | <0.0001 | 0.0001128 by Pearson's chi-square test |
| Mild-to-moderate, 50 ppb | <0.0001 | 0.00000176 by Pearson's chi-square test |

Replacing three positives with one in the severe 50 ppb row gives P = 0.0001243. The sputum-only denominator also changes from 16 in the header to 14 in this row. Keeping all 16 and the same two positives gives P = 0.0001082 with one blood-only positive, or 0.0000618 with three. These scenarios cross the displayed threshold. All remain below 0.001.

In the mild-to-moderate group, the 50 ppb comparison stays below 0.0001 using 17/40, the header denominator of 42, or 16/41. For the 25 ppb row, Pearson's statistic is 20.8549 with three degrees of freedom. A likelihood-ratio test gives P = 0.0001548. Neither supports a strict inequality below 0.0001. Display rounding or different analysis inputs remain possible. The comparisons test differences across all four groups and cannot establish a specific pairwise effect.

## Which measurements reached a later review?

The [systematic review](https://doi.org/10.1016/j.jacig.2024.100366) uses BREATHE in two ways. Both can be reproduced without the flagged 50 ppb row.

- **Prevalence.** [Figure E2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11625304.1/mmc1.pdf#page=4) uses 193 of 303 participants with mild-to-moderate asthma. [BREATHE Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10026007/#TB1) gives 110 of 303 with sputum eosinophils at least 3%, leaving 193 below that threshold. Figure E2 gives this study 14.79% weight. All eight study weights match the plot to two decimal places. The counts total 2,109 participants and reproduce the pooled prevalence of 69.68% (95% CI 60.34–78.30%, I² 92.81%).
- **Agreement with sputum classification.** The review's Results and [Table E9](https://pmc-oa-opendata.s3.amazonaws.com/PMC11625304.1/mmc1.pdf#page=19) repeat the mild-to-moderate estimates from [BREATHE Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC10026007.1/00483-2022.SUPPLEMENT.pdf#page=4). Among 291 participants with paired markers, the blood counts in Table S3 give κ = 0.214 and P = 0.00019. Grouping Table 5's **25 ppb** row by sputum status gives 48 of 106 and 47 of 185 at or above the FeNO threshold. These counts give κ = 0.203 and P = 0.00050. Both pairs round to the published values. These checks cover the specified review and its supplement. [Europe PMC](https://europepmc.org/article/MED/39649686) listed no linked correction to the review on 29 December 2026 UTC.

### A separate conflict at 25 ppb

[BREATHE Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10026007.1/00483-2022.SUPPLEMENT.pdf#page=3) divides participants by asthma control. For mild-to-moderate asthma, the FeNO ≥25 ppb row gives 16/153 and 45/266. That makes 61 positives among 419 people. If these are subsets of the 421 in Table 1 with the same measurement and threshold, the two remaining participants could bring the total to at most 63. Table 1 reports **139**. The four FeNO-positive columns of [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10026007/#TB3) alone contain 46 + 36 + 29 + 26 = 137 of 413. Table S2 also mentions six exclusions in a footnote, which does not explain the printed group totals.

The 61 positives are close to Table 1's 62 at **50 ppb**. A different threshold in one part of Table S2 is possible. For severe asthma, 5/16 and 29/74 give 34/90, matching Table 1 at 25 ppb. Changing the entire row label would break that agreement. The summaries cannot determine the intended values. This discrepancy limits comparisons by asthma control. The prevalence calculation above uses sputum counts.

### A different study in the same pool

The review's [Figure E2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11625304.1/mmc1.pdf#page=4) uses **48/94** (51.06%) for Cowan et al. during inhaled corticosteroid treatment. The [original abstract](https://pubmed.ncbi.nlm.nih.gov/19996343/) reports 94 after withdrawal and 88 on treatment. The four percentages on treatment add to 93%. We could verify the abstract only. The journal PDF returned HTTP 403. [Europe PMC](https://europepmc.org/article/MED/19996343) listed two comments and no linked correction on 29 December 2026 UTC.

In the [review supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11625304.1/mmc1.pdf#page=16), Table E6 lists 37 and 48, totaling 85, beside 39% and 61% for a study of 94. Table E7 lists 37 eosinophilic, 5 neutrophilic, 43 paucigranulocytic and 3 mixed cases on treatment, totaling 88. Counting the two groups below the sputum eosinophil threshold gives 5 + 43 = 48. Dividing the four counts by 94 reproduces all four percentages in the original abstract after rounding. Table E8 instead lists 37 and 51 with 39% and 61%. The [review’s main Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC11625304/#tbl2) gives the same two counts with 42% and 58%, consistent with 88. The difference of three equals the mixed group size, but the tables do not establish how the authors assigned these participants.

Changing only this row raises the pooled estimate by 0.54 or 1.02 percentage points before rounding the estimates for display. Neither alternative establishes a corrected count.

| Cowan input | Pooled prevalence | 95% interval |
|---|---:|---:|
| 48/94 as plotted | 69.68% | 60.34–78.30% |
| 48/88 using Table E7 | 70.22% | 61.27–78.47% |
| 51/88 using Table E8 | 70.71% | 62.06–78.68% |

## Reproduction and limits

Checked 29 December 2026 UTC against [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC10026007.1/PMC10026007.1.xml), Table 5 rows 3 and 23–25, including the test symbols in the footnote. The [initial screen](../../fulltext/review-12500/adjudications.csv) records the two fraction flags as REV12500-45 and REV12500-46. The [archive catalog](../../discovery/pmc/versions.csv) lists one version. The [Europe PMC record](https://europepmc.org/article/MED/36949964) and the Crossref updates search for [the paper's DOI](https://doi.org/10.1183/23120541.00483-2022) returned no linked correction. Unindexed changes, missing measurements and the actual calculation settings remain unverified.

Run `python -B research/replications/breathe-feno/check.py --out tests.csv` and compare with [the saved results](tests.csv). Add `--online` to verify the XML hash, header totals, threshold cells and the severe blood-only quartiles. The four columns are neither elevated, both elevated, sputum only and blood only. Each test uses a two-by-four table of counts meeting and falling below the threshold. The exact test fixes both margins and sums tables with probability no greater than the observed table, including ties. The chi-square tests use three degrees of freedom without a continuity adjustment. Alternative inputs are sensitivity checks only.

Run `python -B research/replications/breathe-feno/reuse.py` to reproduce the six agreement checks and the pooled estimate from the displayed counts. Agreement uses Cohen's κ and uncorrected Pearson tests. The pooling calculation uses the Freeman–Tukey double arcsine transformation, DerSimonian–Laird random effects and Miller's inverse at the harmonic mean sample size. This reproduces the plot at its displayed precision. The review names the `metaprop` command without listing every option.
