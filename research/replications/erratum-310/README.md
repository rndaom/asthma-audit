# What changed in the Pennsylvania asthma hospitalization correction?

**29 December 2026 · [IDX-310](../../notices/errata-recheck/ledger.csv)**

The [2024 correction](https://doi.org/10.1371/journal.pone.0309010) restores a rural regression table that had been replaced by a copy of the statewide results. For the stated increase in annual well density, the published changes of 3.0% statewide and 3.31% rural are more than twice the fitted changes of 1.40% and 1.47%. The positive coefficients and their original tests reproduce.

## From the published tables to the stated increment

The Results of the [2022 article](https://doi.org/10.1371/journal.pone.0265513) specify **0.01 newly started wells per square mile in a year**, equivalent to one additional well per 100 square miles. The abstract gives both percentage changes in county asthma hospital admission rates without specifying this step.

We refitted the regressions from the [aggregate file](https://github.com/bolandlab/Bushong_HydraulicFracturingPaper_PlosOne_2022/blob/83010d5d82658e36b46239c37f9e6a61eb345a87/Data/diff_streamlined_07_28_2020.csv). Each contrast holds year, median household income and particulate exposure fixed, along with urban population share statewide or White population share in the rural analysis. The percentages describe associations on the fitted geometric mean scale for county rates. We made no retransformation adjustment to estimate arithmetic means.

In the [publisher PDF](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0265513&type=printable), publisher XML and [archived article](https://pmc.ncbi.nlm.nih.gov/articles/PMC8970380/) checked here, Table 2 has a rural caption but repeats Table 1's rows and statewide heading. Use the [separate replacement](https://pmc.ncbi.nlm.nih.gov/articles/PMC11321561/) for Table 2. Its four point estimates and White population covariate match the original rural Results paragraph. The notice identifies duplication and gives no attribution for how it arose.

| Analysis | Printed change (95% CI) | At 0.01, retaining ±2 SE | At 0.01, 95% t interval | Refit two-sided P |
| --- | ---: | ---: | ---: | ---: |
| Statewide, Table 1 | 3.0% (0.95–7.21) | 1.40% (0.67–2.13) | 1.40% (0.68–2.11) | 0.000127 |
| Rural, replacement Table 2 | 3.31% (1.14–7.70) | 1.47% (0.76–2.19) | 1.47% (0.78–2.17) | 0.0000376 |

The fitted response is the natural log of the county rate. For coefficient **b** and increment **d**, the fitted ratio is **exp(d × b)**. The percentage change is **100 × (exp(d × b) − 1)**. The [published analysis script](https://github.com/bolandlab/Bushong_HydraulicFracturingPaper_PlosOne_2022/blob/83010d5d82658e36b46239c37f9e6a61eb345a87/AGB_Scripts_1_28_22_FINAL_GitHub.R#L104-L216) instead calculates the percentage for a full unit and multiplies that percentage by d. This gives a fraction of a full-unit contrast. The full unit exceeds the observed density range of 0–0.431.

For example, the rural coefficient is 1.46204. Taking 1% of the full-unit percentage gives 3.315% approximately. Evaluating the fitted rate at a step of 0.01 gives 1.473%. Expressing density in hundredths before fitting also gives 1.473%. Multiplying the slope and its SE by the same positive constant preserves their ratio, sign and P value.

**Each well row is compatible with a single regression.** Applying the script's ordering to the rounded slopes and bounds at ±2 SE reproduces both well rows, including all four endpoints. Converting the printed limits directly to log ratios for the stated step fails the symmetry check even allowing half a last digit of rounding. Reversing the script's outer multiplier first restores compatibility. The column `p_if_log_span_3.92` illustrates the misleading test obtained by assuming log symmetry and 1.96 SE limits. The actual tests use the slope divided by its SE with 564 or 374 residual degrees of freedom. All ten printed P values or thresholds reproduce.

The same order of operations changes the estimates per $1,000 of median income only slightly, from −1.46% to −1.45% statewide and −1.90% to −1.88% rural. The statewide Results text separately says −1.56%. Unit steps give identical transformations. The abstract's 7.52% particulate estimate matches [S1](https://doi.org/10.1371/journal.pone.0265513.s002) with year effects alone alongside particulate exposure. The rural multivariable estimate is 7.33%. [S2](https://doi.org/10.1371/journal.pone.0265513.s003) uses a one-year lag. Two last-digit differences remain across the ten rows using the script's rounded inputs. The statewide particulate upper limit gives 5.22% versus 5.23% and S1 lower gives 4.17% versus 4.16%. Intermediate rounding or transcription could matter.

## Which comparison is supported?

The aggregate file covers 2001–2014. Script lines 59–73, 88 and 154 select 2005–2014 for both regressions. The [county list](https://doi.org/10.1371/journal.pone.0265513.s004) gives 67 statewide and 48 rural. The same 92 county-years lack rates in each sample. The fits use 578 observations in 62 counties and a nested rural subset of 388 in 43 counties. Adjusted R² values reproduce at 0.3211 and 0.2899. The published ranges match the years selected before missing rates are removed. For example, rural White population spans 71–99% before exclusion and 79–99% among fitted rows.

- Allowing errors to correlate within counties leaves both original well estimates positive with 95% intervals of 0.24–2.57% and 0.45–2.51%.
- Adding county effects asks about changes within the same county after accounting for common year effects. The well estimates become −0.47% (−1.34 to 0.40) and −0.60% (−1.40 to 0.20) with county-clustered intervals. The time-invariant urban share drops out statewide. This sensitivity shows dependence on the comparison chosen. It cannot establish a protective effect.

Scaling alone changes magnitude. Neither analysis identifies an individual clinical risk, a causal effect or an absolute change in admissions. These checks hold the selected covariates fixed and do not resolve suppressed rates, spatial correlation between counties, selection uncertainty or residual confounding.

## Citation check and reproduction

NCBI ELink on 29 December 2026 returned the same seven links for PMID 35358226 through PubMed cited-in and PMC reference links. One is the correction. Neither route returned an incoming link for PMID 39137203. In the [six other full texts](citations.csv), the citation passages and linked table gave qualitative, background or methods uses. No exact reuse of the two percentages was identified in those contexts. This check excludes unindexed citations and does not cover every image or supplement.

Run from this folder with Python 3.10 or later. [Reported values](reported.csv) transcribe Tables 1, corrected 2, S1 and S2 with the rounded script inputs. [Slopes](slopes.csv) are sufficient to regenerate the [comparison](comparison.csv) offline.

```sh
python3 check.py > comparison.csv
```

To refit, save the [pinned raw CSV](https://raw.githubusercontent.com/bolandlab/Bushong_HydraulicFracturingPaper_PlosOne_2022/83010d5d82658e36b46239c37f9e6a61eb345a87/Data/diff_streamlined_07_28_2020.csv) without changing line endings, then run `python3 refit.py /path/to/file.csv` before the check. The independent implementation verifies the input digest, removes year means, solves least squares and converts slopes and SEs back to original units. Rows 1C and 2C add county effects by alternating projections. The cluster check uses CR1 with G counties, n observations and k fitted parameters, variance multiplier G/(G−1) × (n−1)/(n−k) and G−1 degrees of freedom. Student tails use numerical integration. Blank script fields indicate an added sensitivity. No external analysis code runs.
