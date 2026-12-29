# Broad full-text review, records 260,001–265,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 252 flags in 67 articles, including 51 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 32 | 41 | 43 | 116 |
| Plausible rounding or denominator explanation | 0 | 6 | 28 | 0 | 34 |
| Screening mismatch | 0 | 57 | 21 | 0 | 78 |
| Unresolved | 0 | 0 | 0 | 24 | 24 |
| Total | 0 | 95 | 90 | 67 | 252 |

The article counts in those four scope categories are 0, 27, 23, 17, respectively. At least one discrepancy appears in 56 articles. Multiple flags can refer to one row. Claim tags identify 17 flags bearing on primary claims and 20 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

Of these flags, 24 in one article were withheld for privacy (160–183). They are administrative exclusions in the unresolved column, with no numerical assessment or claim impact assigned. The other 228 refer to aggregate tables. For 007, 009–011, 069 and 184–185, review was limited to the flagged tables. No assessed flag isolates an asthma diagnosis. Examples outside that scope include coexisting atopy (041), a COPD covariate (074 and 156) and an advertising study (102–109) that mentions asthma.

## Contrasts and intervals

In the [pain study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6876185/) (012–030), the 19 flagged odds ratios differ from exp(B) beyond nearest rounding under a unit contrast. Table 3 row 33 has a negative estimate (−0.93) alongside 2.56 (2.40–2.72). Rows 52–54 give 1.69 for less than daily pain, 3.52 for daily nonsevere pain and 5.68 for daily severe pain. The text attributes about 3.5 to nondaily pain and repeats 5.68. The category labels matter even where the estimated direction agrees.

The [incontinence study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4974920/) (124–130) reports multivariable logistic regression. Table 6 labels n=56, the number with the outcome in Tables 1–2, which also include 76 without it. The following comparison assumes all 132 contributed, with the outcome coded as present. The counts in each pair are present/absent.

| Tables 1–2 grouping | Counts | Crude odds ratio | Table 6 odds ratio | exp(B) | Minimum SE under stated assumptions | Printed SE |
|---|---|---:|---:|---:|---:|---:|
| Working vs not working | 21/19 vs 35/57 | 1.800 | 1.800 | 1.667 | 0.383 | 0.276 |
| Miscarriage | 16/18 vs 40/58 | 1.289 | 1.219 | 2.707 | 0.400 | 0.296 |
| Anemia | 22/31 vs 34/45 | 0.939 | 0.939 | 1.545 | 0.360 | 0.274 |

The last two columns assume independent unweighted ordinary logistic regression, an intercept, a unit binary indicator, a finite unpenalized fit and model-based standard errors. The score equations fix each group's fitted total. Within each group the sum of Bernoulli variances is at most the group size times its observed event proportion times its complement. Accounting for the intercept and then any other covariates gives an SE at least the square root of the sum of the four reciprocal counts, shown rounded. Other codings, analytic sets or estimators could change this comparison.

The abstract attributes 1.800 to being a housewife. The occupational status paragraph gives 0.897 (0.392–2.055). Table 6 also reports 1.800 for rural residence, with limits 0.887–3.653 and P=0.020. For parity, exp(−0.656) gives 0.519, reversing the coefficient contrast. These checks cannot recover the fitted effects.

The [cardiomyopathy tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC6503477/) (071–089) use upper endpoint first in all 19 rows, so the ordering flags are screening mismatches. Separate checks assume conventional two-sided log-Wald tests and 95% intervals. Table 3 row 2 repeats the point 0.418 as the lower limit. Holding 0.589 and the point fixed gives a symmetric lower limit near 0.297. In Table 4 rows 2, 4 and 5 the points and interval widths give P about 0.00856, 0.00532 and 0.00113 versus 0.08, 0.05 and <0.001. Even rounding the last estimate up and both limits inward by 0.0005 gives P above 0.00110. The test and scale assumptions matter.

## Group summaries and tests

The [COPD study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5648322/) (136) reports unpaired tests. If the same 50 participants contributed complete, comparable measurements, combining the COPD groups in Table S1 (21, 22 and 7) and the sex groups in Table S2 (27 and 23) should give the same mean per measure. Matching by label, six of seven means disagree beyond displayed rounding. For quadriceps muscle thickness, the pooled means and sample SDs are 25.670 ± 7.989 and 19.650 ± 9.630 respectively, including between-group variation. Table S3 (18 and 32) gives 25.673 ± 7.989. For FACITF the first two means agree at 40.70.

For S2 rows 2–8, two-sided pooled t tests on the means and SDs with 48 degrees of freedom give P approximately 0.0088, 0.1105, 0.0670, 0.0239, 0.1521, 0.7808 and 0.3277. The table gives 0.003, <0.0001, <0.0001, 0.002, 0.0001, 0.023 and 0.120. Welch tests also give P above 0.05 for rows 3, 4, 6 and 7. For the flagged last row even the printed t of 1.532 gives P about 0.132 at 48 degrees of freedom. The checks concern the reported sex comparisons. Different samples, transformations or tests would require further information.

In the [advertising study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4814686/), one-sided normal probabilities could explain the first three Table 4 pairs (102–104), although no tail is specified. For the fourth, even that lower bound exceeds 0.024 versus 0.019. Table 5 and Results single out searches over weeks 1–3 (108) with P=0.032. Allowing rounding of t=1.037 gives a conventional one-sided lower bound above 0.1497. Survey weighting could change the statistic, but cannot by itself map that t to that probability.

In the [linear regression tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC4256548/) (195–221), treating each row as a simple regression on 80 observations gives 78 residual degrees of freedom. Fourteen of the 15 flagged test pairs can be reproduced by adding 0.009 to the printed absolute statistic and truncating both the statistic and the resulting two-sided P to hundredths. This example checks only the pair. The triglyceride rows repeat across outcomes (208 and 217), and the sign conflict in 204 remains. In the exception (195 and 212), 338.62/314.13 gives t about 1.078 and P about 0.284. Both fields display 0.28.

## Sources and versions

All 67 version 1 hashes matched. PubMed returned the 66 records with identifiers on 29 December 2026. The other notice status is unknown. The [scoring correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC7059520/) concerns Table 4 rather than the Table 2 interval in 063. The [proceedings correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9889712/) concerns funding and contributor names and specifies no change to the flagged table in 069. Three records have linked comments. No linked retractions appeared. Later or unlinked changes remain possible.

The [listed review](../listed-broad/adjudications.csv) has the same verdicts on eight matching flags across versions. Flags 031 and 092–097 correspond to LB-0830 and LB-0842–0847 in unchanged tables. Flag 226 matches LB-0867. The numbers in 225 also persist with spacing changes in version 2. Count each shared entry once.

Verify the flag keys and source references from the repository root.

    python3 -B research/fulltext/verify_reviews.py broad 260000 265000 broad-review-260000
