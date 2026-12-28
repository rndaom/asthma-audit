# Remaining public asthma supplement tables

All **446 previously unopened keys from 183 papers** have a [recorded decision](decisions.csv). Forty workbooks from ten papers were sufficiently clear for static numerical review. The strongest findings are two misclassified peak-flow results and a systematic displacement of uncertainty intervals in a sensitivity analysis. Neither establishes deliberate manipulation.

## Physical activity overview, PMID 40608793

The [overview's peak expiratory flow results](https://pmc.ncbi.nlm.nih.gov/articles/PMC12225870/) describe nine of 14 reviews reporting significant improvement. [Figure 5C](https://doi.org/10.1371/journal.pone.0325488.g005) marks nine with asterisks. In [S4 Data](https://pmc-oa-opendata.s3.amazonaws.com/PMC12225870.1/pone.0325488.s004.xlsx), rows 72–85, nine entries in column K are labelled p ≤ 0.05. **Only seven printed intervals exclude zero.** The two exceptions have explicit nonsignificant overall tests in the cited source reviews.

| S4 row | Pediatric outcome | Effect and 95% interval in columns H–J | Source review |
|---|---|---|---|
| 81 | Peak flow after inspiratory muscle training | 56.45 (−33.10 to 145.99) | [Xiang et al., forest plot](https://pmc.ncbi.nlm.nih.gov/articles/PMC10982517/pdf/#page=8), Z = 1.24, p = 0.22 |
| 85 | Peak flow after physical activity | 1.84 (−2.83 to 6.51) | [Zhou and Xu, Figure 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10364120/pdf/#page=6), p = 0.44 |

The overview explicitly describes one pediatric inspiratory training benefit in this peak-flow subgroup. Xiang is the only pediatric row in the subgroup. Correcting just the two labels would reduce the descriptive count to **7/14**. These are rows rather than necessarily independent reviews, as Li appears twice. No pooled effect was recalculated. This does not show that exercise has no benefit or establish a clinical treatment effect.

The same figure reproduces both yoga inconsistencies from S4. Row 32 gives FEV1 0.21 (0.23 to 0.64) and row 52 gives FVC 0.09 (0.70 to 0.52). Neither contains the point even after sorting. Row 52 triggers two checks. Rows 54, 61 and 99 have intervals excluding zero but a p > 0.05 label. Rows 62 and 100 cross zero with p ≤ 0.05. These checks assume a matched two-sided 95% interval and effect test. Other conventions, missing minus signs and copying errors are possible. In particular [the aquatic review](https://pubmed.ncbi.nlm.nih.gov/38197764/) also gives an FVC difference of 0.32 L (0.08 to 0.56) for 80 participants, while the overview describes no FVC benefit. The interval alone does not establish clinical importance.

## Childhood asthma burden forecasts, PMID 43127922

[The article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13844284/) uses a Bayesian age-period-cohort model (BAPC) for the main projections and an autoregressive integrated moving average model (ARIMA) for sensitivity analysis. [Table S6](https://pmc-oa-opendata.s3.amazonaws.com/PMC13844284.1/aair-18-833-s006.xls) reports customized age-standardized disability-adjusted life-year rates and mortality rates per 100,000 attributable to high BMI at ages 0–14. We checked each of the 15 forecast years, 2022–2036, across three sex/global groups and five sociodemographic index groups for both measures.

**All 32 ARIMA point estimates for 2035 and 2036 are outside their own intervals.** Two further exceptions occur in 2022, worksheet 2 E83 and E130. Worksheet 1 E49 gives the female disability rate in 2035 as 16.90 (15.91 to 16.11). Its interval midpoint, 16.01, matches the 2022 point at E36. Moving the last two pairs of limits to the start of each 15-year block, retaining the printed year and point order, resolves every mismatch.

| Columns and alignment | Points inside intervals | Midpoints match printed precision |
|---|---:|---:|
| E/F, ARIMA as printed | 206/240 | 0/240 |
| E/F, limits shifted down two years with wraparound | 240/240 | 240/240 |
| C/D, BAPC as printed | 240/240 | 240/240 |
| C/D, same two-year shift | 239/240 | 0/240 |

[All rotations](alignment.csv) are shown for each series. Across ARIMA the best alternative shift matches only one midpoint. Absolute tolerances are 0.005 for disability rates and 0.00005 for mortality rates. Midpoint symmetry is a diagnostic here, not a universal requirement. The pattern supports a systematic alignment error. Only the model output can establish whether years, estimates or intervals moved. The published BAPC global 2036 values agree with C97 and D97 after rounding. There is no basis here for rejecting the main forecast or replacing any interval. Historical descending limits were sorted solely for containment.

## Other numerical checks

- [Biologic switching review, PMID 43140101](https://pmc.ncbi.nlm.nih.gov/articles/PMC13835972/). [Additional file 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC13835972.1/12890_2026_4722_MOESM2_ESM.xlsx), Selvi 2025, B6:I6, has scores 2, 1, 0, 1, 1, 1, 1, 0 summing to **7**. J6 gives **11**. The other 20 totals match. The article says these quality scores did not determine eligibility. The correct component scores cannot be reconstructed.
- [Global burden analysis, PMID 42288503](https://pmc.ncbi.nlm.nih.gov/articles/PMC13623882/). [Table S5](https://pmc-oa-opendata.s3.amazonaws.com/PMC13623882.1/41533_2026_530_MOESM5_ESM.xlsx) I266:K266 has 0.00110993091 with both bounds zero for nitrogen dioxide in Micronesia. Skewed simulation draws with rare positive values can give positive means and zero percentile limits. No error established. All 12 performance metrics in Table S7 reproduce to rounding from the 48 prediction/observation pairs in Table S6.
- The other six papers had no retained flags under the checks applied. These included arithmetic on study counts, journal and country splits, variance inflation diagnostics, age-group totals, the listed frontier gaps and percentage ranges. Some checks are only structural, particularly the allowed symbols for pollution comparisons. No underlying models were fitted.

## Scope and reproduction

The frozen [input status](../content-next/status.csv) identifies 446 unopened files in the 490-key batch. Cached descriptions covered 120 keys from 56 articles. The public PMC version 1 XML for 127 further articles yielded 318 filename matches and eight keys without a confirmed supplement link. A match may have a blank or generic caption. Article context and additional targeted reference checks informed selection. No individual data, ambiguous underlying datasets, code, specimen or experimental materials were selected. The 406 exclusions are limits on coverage. They cannot establish a population discrepancy rate.

[Checks](counts.csv) include 31,234 comparisons and [46 flags](flags.csv) in four papers, including overlapping checks. Sheet, row and column numbers start at one. For interval containment the numbers are point and sorted endpoints. For p-label checks the last number is 1 for ≤ 0.05 and 0 for > 0.05. For sums the displayed total precedes the computed total. These flags and the additional alignment diagnostics have different denominators.

With the adjacent frozen inputs and static reader available, run `python -B stage.py` here to fetch only the [pinned aggregate files](pins.csv), then `python -B test_copy.py`. The latter copies only the scripts, public exports, required dependencies and pinned workbooks into an isolated folder in ignored scratch storage. It runs the synthetic tests and checks that the numerical outputs regenerate byte for byte, without network access. The static reader skips formulas. Continued BIFF8 strings are handled by a bounded literal reader. No macros or workbook programs execute. The tests cover only the listed comparisons.

To revisit metadata separately, run `python -B context.py`, `python -B cite.py` and `python -B compare.py` sequentially. The prior caption cache can be reused with `python -B preview.py` when the original direct index is present. Otherwise complete public XML retrieval substitutes for missing cached captions. `python -B ledger.py` uses the recorded decisions and classifies the link source by the cache available. That provenance field may differ in a fresh retrieval. Requests share a minimum 2.08-second spacing. Source documents and downloaded workbooks are excluded from the public files.
