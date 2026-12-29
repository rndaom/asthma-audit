# Precision of reliever-use estimates after stepping down asthma medication

[Bloom et al. (2020)](https://doi.org/10.1371/journal.pmed.1003145) report four adjusted odds ratios for an increase of at least one reliever prescription in the following year. All four 95% intervals in Table 5 are narrower than possible under ordinary unweighted logistic regression with one independent binary outcome per patient, separate group indicators and Wald intervals based on the inverse information matrix. This check is conditional on those assumptions.

## How narrow could the intervals be?

The [published PDF](https://journals.plos.org/plosmedicine/article/file?id=10.1371/journal.pmed.1003145&type=printable) describes the regression on p. 7 and lists group sizes on pp. 9–10 in Results and Table 3. The four groups and 85,460 controls sum to the reported 125,341. Table 5 on p. 12 compares each group with those controls.

With a separate intercept for each group, a patient with fitted probability p supplies p(1 − p) ≤ 1/4 information for their group's log odds. If all other coefficients were known, the two group intercepts would have independent information and the variance of their difference would be at least 4/n + 4/85,460. Estimating the other coefficients cannot improve on that bound. Excluding incomplete cases would only raise it.

For an interval printed as L to U, allow both limits to round outward by 0.005. The largest compatible standard error on the log scale is log((U + 0.005)/(L − 0.005)) divided by twice the 97.5th percentile of the standard normal distribution.

| Group | Patients | Table 5 odds ratio (95% CI) | Minimum SE from counts | Maximum SE from interval |
|---|---:|---:|---:|---:|
| ICS inhaler dose | 6,182 | 0.99 (0.98–1.00) | 0.026341 | 0.007731 |
| ICS mean daily | 26,603 | 0.78 (0.76–0.79) | 0.014042 | 0.013170 |
| LABA | 4,078 | 0.83 (0.82–0.85) | 0.032057 | 0.012223 |
| Other add-on | 3,018 | 0.86 (0.85–0.87) | 0.037043 | 0.008900 |

The Results text repeats these intervals. The inhaler-dose row also reports P = 0.594. Even the estimate closest to one allowed by rounding (0.995) paired with the maximum interval-based SE gives a two-sided Wald P of at most 0.517. This second comparison assumes the same coefficient and SE were used for the test and interval.

The Methods include only the first stepdown, so repeated stepdowns are unlikely to explain the precision. Other possibilities include frequency weights, a different variance estimator, a different effect scale or a table transcription error. The paper discusses weighting separately for time to first exacerbation. The regression commands, analysis row counts and covariance output would help resolve the comparison. These bounds cannot recover the adjusted estimates, establish whether a significance decision changes or test the separate primary exacerbation analysis.

For the primary outcome, the abstract (pp. 1–2) gives hazard ratios of 1.01 for LABA and 1.00 for other add-on therapy. Results on p. 9 and Table 4 give 0.99 for each, with the same respective intervals of 0.92–1.11 and 0.91–1.09. Both intervals include one in both locations.

## Which percentages use the listed counts?

The Table 5 footnote gives 832 cases of increased reliever use in the other add-on group, or 27.3%. Dividing by 3,018 gives 27.57%. The [S5 workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC7373267.1/pmed.1003145.s006.xlsx) concerns a different outcome, escalation of treatment. Its percentages recur on p. 9. Two of seven rows agree with ordinary rounding of the raw fraction. These are the five differences already flagged in the [supplement screen](../../supplements/null-checks/flags.csv).

| S5 row | Escalations / total | Raw | Printed |
|---|---:|---:|---:|
| 5, ICS inhaler dose | 1,760 / 6,182 | 28.47% | 29.5% |
| 6, LABA | 464 / 4,078 | 11.38% | 11.0% |
| 7, LTRA | 375 / 1,751 | 21.42% | 20.5% |
| 8, theophylline | 375 / 605 | 61.98% | 59.8% |
| 9, LAMA | 157 / 663 | 23.68% | 23.2% |

Table 3 lists 662 for LAMA. Using 662 gives 23.72%, so the one-person difference cannot account for 23.2%. Different analysis populations or adjusted proportions could matter. The workbook does not explain the calculation. All five raw percentages remain on the same side of the 16.7% control percentage as their printed counterparts.

Checked the PDF, [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC7373267.1/PMC7373267.1.xml) and S5 on 29 December 2026 UTC. No linked correction appeared in the [Europe PMC record](https://europepmc.org/article/MED/32692744) or [Crossref update query](https://api.crossref.org/works?filter=updates:10.1371/journal.pmed.1003145) checked that day.

Run `python -B check.py` here. Append the path to the original S5 XLSX to verify the digest and literal counts and percentages as well.
