# One cohort, two incompatible comparisons

[Figure 2 in the journal PDF, p. 438](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/PMC11331189.1.pdf#page=5) and the [separate figure file](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/aair-16-434-g002.jpg) give the same branch counts. The Results introduce this figure as covering the entire study population. [Table 1 on the preceding page](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/PMC11331189.1.pdf#page=4) uses the same overall total and number of recorded asthma flare-ups. Yet the two displays imply very different comparisons between pregnancies with multiple and single fetuses.

| Source | Multiple fetuses | Single fetus | Crude odds ratio and approximate 95% interval |
|---|---:|---:|---:|
| Table 1 | 4,719 / 22,110 (21.34%) | 98,407 / 1,359,735 (7.24%) | 3.478 (3.366 to 3.594) |
| Figure 2, sum of age branches | 4,719 / 63,565 (7.42%) | 98,407 / 1,318,280 (7.46%) | 0.994 (0.964 to 1.025) |
| Figure 2, sum of 16 final groups | 4,719 / 63,564 (7.42%) | 98,407 / 1,318,281 (7.46%) | 0.994 (0.964 to 1.025) |

These are [unadjusted calculations](rates.csv) using the same formula in every row. The adjusted result in the paper would require the actual analysis data. Age, rhinitis and other factors could change the adjusted result. Adjustment alone does not reconcile the conflicting counts.

## Where the two displays agree

Both give 103,126 cases among 1,381,845 deliveries. Adding the final groups reproduces both the number of cases and the total for first deliveries (52,287 of 609,808) and later deliveries (50,839 of 772,037). For the higher rhinitis visit category the figure's intermediate totals differ from the table by one delivery. [All reconstructed totals](margins.csv) show where each comparison was made.

All four percentages in the Results related to the high visit frequency or to first deliveries with multiple fetuses [reproduce from the figure](text_checks.csv). This makes a discrepancy in a single printed cell an incomplete explanation.

## A check independent of the two large boxes

For first deliveries with multiple fetuses, the older group contains 310 + 1,219 = 1,529 cases and the younger group 542 + 208 = 750. The Results and abstract give 22.7% and 3.5%. Even accepting the upper endpoints of the usual rounding ranges, those two groups would require the following minimum denominators.

- 1,529 ÷ 0.2275, rounded up to 6,721 deliveries
- 750 ÷ 0.0355, rounded up to 21,127 deliveries

That is at least **27,848 first deliveries** with multiple fetuses, already more than Table 1's **22,110 deliveries of any parity** with multiple fetuses. This argument assumes that the percentages describe the indicated counts, with the same classification throughout. A standardized or weighted percentage could require a different interpretation.

The [sensitivity table](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/aair-16-434-s004.xls) adds a third constraint. Its 25,753 multiple pregnancies fit below Figure 2's total but exceed Table 1. Whether first pregnancy in the study window coincides with the parity category is a separate question.

## What might explain the difference?

The two age-group denominators in Figure 2 are 331,643 and 1,050,202. In each, multiplying by **4.6%** and rounding produces the printed multiple-fetus count exactly. Their sum exceeds Table 1 by 41,455, with a corresponding decrease in the single-fetus count. Table 1 prints **4.6% for cases** with multiple fetuses, and **1.6% for the full population**. Multiplying the full sample by 1.6% and rounding gives 22,110.

Using the case percentage as the overall percentage is one possible explanation. The numerical fit is an observation made after seeing the discrepancies. It cannot identify how the figure was built. Other possibilities include different definitions, standardization, a data export error or an earlier version of the analysis. The [fraction comparison](branch_fractions.csv) records the other branches, including poor fits. The percentages for this diagnostic were selected from the displays or from observed branch fractions.

Five of the 30 printed percentages do not round conventionally from the associated counts. For instance, the two older, single-fetus groups with frequent rhinitis visits both display 22.8%. Their counts give 25.80% and 20.43%, while the parent group gives 22.80%. Two denominator splits differ by one on addition. [Branch checks](branch_checks.csv) show these separately.

## How to check it

[Transcribed counts](figure2.csv) were checked against both figure formats on 28 December 2026. The paths follow age (O for 34 and over, Y for under 34), fetal number (S single or M multiple), annual rhinitis visits (H at least two or L fewer), then parity (F first or R later). The standalone image had SHA-256 `6588eaa13297fbf01cd360853df46ad487dcc1cb82dc2b01245b797ce14882b8`. Run `python -B figure.py` and `python -B test_audit.py` in this directory.

The most useful evidence to request would be the original aggregate table of age group by fetal number, rhinitis group, parity and case status, plus the notes explaining any weighting or standardization. No patient records are needed for this comparison.
