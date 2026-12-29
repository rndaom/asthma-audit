# Checking counts and percentages in three asthma studies

Two reported standard deviations exceed the limit for percentages. In a separate study, a diagnosis count exceeds its group size. Several smaller differences can be explained by changing rounding precision or a single count. These checks use public aggregate tables.

## Neutrophil percentages in asthma–COPD overlap

[Shim et al. (2024)](https://doi.org/10.4168/aair.2024.16.6.601) label the figures in [S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11621477.1/aair-16-601-s001.xls) as means and standard deviations in the row 50 footnote. Row 23 gives **66.3 ± 81.0** for high IgE (D23) and **74.9 ± 79.0** for low blood eosinophils (I23). Both refer to neutrophil percentages. Row 24 separately reports absolute counts.

For any observations between 0 and 100, the mean squared distance from 50 cannot exceed 2,500. Measuring from the sample mean can only reduce that average. The sample variance divides the sum by n − 1, increasing the bound by a factor of n/(n − 1), at most two for n ≥ 2. Even with missing observations the sample SD cannot exceed √5,000 ≈ **70.71** percentage points. Rounding to one decimal cannot explain either value. Units, transcription and the range of the underlying measurements need checking before using these SDs for pooling. The groups may overlap.

### Absolute counts

The [article's Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11621477.1/PMC11621477.1.pdf) and S1 rows 20 and 24 give a second check. [Neutrophils are white blood cells](https://www.cancer.gov/publications/dictionaries/cancer-terms/def/neutrophil). If the counts are paired from the same samples in the same units, the neutrophil count cannot exceed the total white cell count for each sample. Squaring and averaging preserves this inequality.

The root mean square (RMS) equals √(mean² + (n − 1) SD²/n) for a sample SD. Allowing ±0.05 for rounding, using 1 for the white cell variance multiplier and ½ for neutrophils gives conservative bounds for any n ≥ 2.

| S1 column | Total white cells per µL, mean ± SD | Neutrophils per µL, mean ± SD | White cell RMS upper bound | Neutrophil RMS lower bound |
|---|---:|---:|---:|---:|
| D | 8,161.7 ± 2,558.2 | 6,111.7 ± 12,225.6 | 8,554 | 10,586 |
| I | 8,845.2 ± 3,497.8 | 7,392.6 ± 12,086.3 | 9,512 | 11,299 |

The ranges do not overlap in either group. Different subsets, collection times or units could invalidate the pairing assumption. The summaries cannot establish which values to change.

### Two smaller differences

The first Results paragraph gives P = 0.002 for allergic rhinitis by IgE group. Table 1 and S1 C13–E13 give 0.02. A chi-square test with Yates' correction gives 0.02031 for 3/44 versus 26/104. The adjacent atopy comparison (11/95 versus 25/79) gives 0.00217, matching its own printed 0.002. The Methods allow different tests. This numerical match cannot identify which one was used. Both printed values for the IgE comparison are below 0.05.

For smoking in the low IgE group, C10–C11 give 29 former and 15 current smokers, accounting for all 44 in C2. The current fraction is 34.09%, compared with 34.19% printed.

## Diagnoses and allergy tests in children

[Kim et al. (2026)](https://doi.org/10.4168/aair.2026.18.4.535) report **106** for “Other” under trajectory 9, age group 3, in [Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13441557.1/PMC13441557.1.pdf). Both the header and [S5, J5](https://pmc-oa-opendata.s3.amazonaws.com/PMC13441557.1/aair-18-535-s005.xls) give **43**. The Methods describe diagnosis presence within an age group. Counting multiple codes per person might exceed the group size, but the entry cannot be read as the number of distinct participants with the category.

Compare that row with the corresponding row for age group 1 in [S6, B7–J7](https://pmc-oa-opendata.s3.amazonaws.com/PMC13441557.1/aair-18-535-s006.xls). The first seven entries agree. S6 ends in 106 and 25, while Table 1 ends in 61 and 106. This pattern warrants checking the row alignment and counting unit. It does not identify the intended count or establish an error in the separate asthma row.

[S3, C6–D8](https://pmc-oa-opendata.s3.amazonaws.com/PMC13441557.1/aair-18-535-s003.xls) counts 1,656 participants and 3,402 tests from those participants. Both sets of counts add to their column totals. The Results repeat the test percentages.

| Test | People | Calculated | Printed | Tests | Calculated | Printed |
|---|---:|---:|---:|---:|---:|---:|
| Skin prick | 269 | 16.244% | 16.2% | 700 | 20.576% | 21.0% |
| MAST | 1,155 | 69.746% | 70.0% | 1,924 | 56.555% | 56.6% |
| Specific IgE | 232 | 14.010% | 13.8% | 778 | 22.869% | 22.4% |

Four of six entries differ from rounding to one decimal. Rounding the MAST share of participants and the skin prick share of tests to whole percentages, then calculating specific IgE by subtraction from 100%, reproduces both columns. This is one possible explanation. D4 also shows 66.0% for 2,242 of 3,402 tests, consistent with rounding 65.902% to a whole percent. The two columns describe overlapping observations.

## Diabetes in matched controls

[Shin et al. (2022)](https://doi.org/10.5415/apallergy.2022.12.e21) matched four controls per case. [Supplementary Table 3, B4–G7](https://pmc-oa-opendata.s3.amazonaws.com/PMC9066077.1/apa-12-e21-s003.xls) compares 512 controls with 128 participants with asthma or asthma–COPD overlap. Counts for age under 60, female sex and heart disease scale exactly fourfold.

For diabetes, Table 5 gives 21 plus 3 cases, matching the supplement's 24/128 (18.75%). The control row shows 97/512 and 18.75%. That count gives **18.95%**. A count of 96 would give 18.75% and exactly four times 24. A matching ratio alone does not guarantee equal prevalence. Either a one-person imbalance or a transcription difference remains possible. This check cannot resolve the matched outcomes.

## Sources and reproduction

Checked the article XMLs and workbooks on 29 December 2026 UTC, including the PDFs for Shim et al. and Kim et al. No linked correction appeared in the following records or update queries that day.

| Study | Europe PMC | Crossref |
|---|---|---|
| Shim | [39622685](https://europepmc.org/article/MED/39622685) | [Updates](https://api.crossref.org/works?filter=updates:10.4168/aair.2024.16.6.601) |
| Kim | [42547467](https://europepmc.org/article/MED/42547467) | [Updates](https://api.crossref.org/works?filter=updates:10.4168/aair.2026.18.4.535) |
| Shin | [35571550](https://europepmc.org/article/MED/35571550) | [Updates](https://api.crossref.org/works?filter=updates:10.5415/apallergy.2022.12.e21) |

Run `python -B check.py` here for the arithmetic. To verify workbook digests and source cells, append local paths for Shim S1, Kim S3, Kim S5, Kim S6 and Shin Supplementary Table 3 in that order. The script uses the repository's static reader for this optional step. Article table entries are transcribed above or in the script. No individual records were used.
