# What the pregnancy study's own counts support

[Lim et al., Allergy Asthma & Immunology Research, 2024](https://pubmed.ncbi.nlm.nih.gov/39155741/) studied 1,381,845 deliveries in South Korean insurance records. The overall fraction meeting the paper's definition of an asthma flare-up reproduces. Dividing 103,126 by 1,381,845 gives 7.46%, which rounds to 7.5%. The published comparison of pregnancy outcomes, several age estimates and the relationship between samples need clarification.

**[Figure 2 and Table 1 disagree about 41,455 deliveries](figure.md).** The numbers of flare-ups are identical. Table 1 implies 21.34% among multiple pregnancies. The figure implies 7.42%. The difference changes the crude comparison with single pregnancies. See also [the independent checks of the table and spreadsheet](../pregnancy-challenge/README.md).

**Four outcome comparisons also fail to reproduce in [Table 2 on page 439](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/PMC11331189.1.pdf#page=6).** The paper says four outcomes did not differ between the groups. Applying the ordinary chi-square test to the printed counts gives much smaller probabilities for all four. This finding concerns the published comparisons. It cannot establish the underlying risks, a causal effect or deliberate misconduct.

## Four outcomes and one comparison that holds up

The denominators are 103,126 deliveries with a recorded flare-up and 1,278,719 without. The first two columns give the event counts. The odds ratios below are crude comparisons. The table does not specify an adjustment set for these outcomes.

| Outcome | With | Without | Printed P | Pearson P from counts | Printed odds ratio | Crude odds ratio |
|---|---:|---:|---:|---:|---:|---:|
| Preterm labor | 2,681 | 28,132 | .2901 | 6.12 × 10⁻¹⁷ | 1.19 | 1.187 |
| Placenta previa | 19,388 | 254,465 | .5289 | 1.57 × 10⁻¹⁷ | 1.03 | 0.932 |
| Preeclampsia | 516 | 2,557 | .0867 | 2.16 × 10⁻⁸⁶ | 1.15 | 2.510 |
| Gestational diabetes | 12,788 | 131,708 | .1021 | 8.73 × 10⁻¹⁰⁰ | 1.13 | 1.233 |
| Cesarean delivery | 48,778 | 519,160 | <.0001 | <.0001 | 1.31 | 1.313 |

The cesarean comparison reproduces, including the printed interval. Its two counts add to **567,938**, or 41.1%, while the total is printed as **597,938**. The same discrepancy appears in the PDF and XML.

Nine of ten counts in these two columns equal the nearest integer obtained by multiplying the printed percentage by its denominator. The tenth differs by less than one. Percentages might have been used to reconstruct counts, including for masking or presentation. A [sensitivity check](bounds.csv) lets **every count** vary over the full range compatible with rounding to one decimal place. Even after a continuity correction, the largest conservative upper bound on P among the four disputed comparisons is **5.50 × 10⁻¹⁰**. Ordinary percentage rounding cannot reconcile them.

The primary analysis treats multiple deliveries to one woman separately. Repeated observations, design weights, a restricted denominator or a different statistical analysis could affect uncertainty. The [methods on pp. 435–436](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/PMC11331189.1.pdf#page=2) specify chi-square for baseline characteristics and describe separate nested analyses. The article does not explicitly identify how each Table 2 P value was computed. Reproducing the four printed values by scaling the crude one-degree-of-freedom variance alone would require factors ranging from about 62 to 183. These are diagnostics, not measured design effects. Statistical significance alone says little about clinical importance.

## Can a subset contain more multiple pregnancies?

The methods describe keeping one pregnancy per woman for [Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/aair-16-434-s004.xls). On unchanged definitions this can only remove deliveries.

- [Table 1, p. 437](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/PMC11331189.1.pdf#page=4) lists **22,110** multiple pregnancies among 1,381,845 deliveries. S4 row 23 lists **25,753** among 1,073,030. Even using just the rounded percentages, the full group permits at most 22,800 and the smaller group requires at least 25,217.
- The control column alone goes from 17,391 to 21,785. [All category comparisons](subset.csv) preserve the direction of subtraction. A change in coding, cohort or table labels would matter.
- Table 1's first-birth counts of 52,287 and 557,521 recur under **multi** in S4 row 19. Exchanging the two parity labels in S4 reconciles the first-birth counts with the Results narrative. It leaves the fetal-number issue unresolved. The change from 772,037 to 463,222 in the narrative is a 40.0% reduction, versus the printed 36.9%.

## Which comparison was used?

The S4 age rows give 30,537 cases and 313,906 controls in the twenties reference group. For the forties the counts are 831 and 22,776. The ratio of case to control odds compared with the twenties is **0.375**, with an ordinary 95% interval of **0.350 to 0.402**. Reversing the contrast gives **2.666 (2.485 to 2.860)**, reproducing all three printed numbers. The thirties row also fits the reverse contrast. Six other S4 rows match the forward contrast including both endpoints. A single outcome reversal throughout the table cannot explain both patterns. Coding the categorical contrasts differently could. The paper's separate continuous-age estimate, adjusted models and age-34 cutoff are outside this reconstruction.

[All 39 calculations](comparisons.csv) include the printed triplet, both directions and the differences. For example, in S4 row 28, two to three annual rhinitis visits compared with fewer than one give 3.328 (3.257 to 3.400), while the printed values are 1.328 (1.257 to 1.400). One row later the point 2.108 lies outside 2.989 to 3.229. The same approach gives 6.108 (5.989 to 6.229). At the printed precision these preserve the fractional digits and differ by whole units. This observation motivated the check and has no independent probability attached to it. The comparison file also shows when the adjusted point and both limits differ from their unadjusted counterparts by the same amount. Marginal counts cannot reproduce adjusted estimates.

## Matching checks

The paper describes up to three controls per case. In [S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/aair-16-434-s002.xls), 102,799 cases permit at most 308,397 matched control positions. The table reports 309,392, a difference of 995. Its two parity rows add to 93,804 cases and 318,392 controls. In [S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/aair-16-434-s003.xls) the overall ratio is exactly three, but the three rhinitis-frequency rows account for 92,911 of the 231,711 controls. Their percentages fit the smaller denominator. The [matching checks](matched.csv) require exact matching on the displayed categories to apply within categories. Tolerances, missing data, exclusion timing or weights could change that interpretation.

No conditional odds ratios were inferred from matched-group totals. The [Pearson checks](pearson.csv) for S2 and S3 are descriptive comparisons only. The [balance file](balance.csv) distinguishes sums of group counts from displayed totals. The [percentage resolution check](grid.csv) compares each count to the nearest 0.1% step of its denominator, whether or not a percentage was printed. It is a diagnostic of precision.

## Verification and open questions

Checked 28 December 2026 UTC. [Related reports and publication notices](../birth-cohort-citations/README.md) are tracked separately. The decisive next evidence would be the aggregate contingency tables before rounding, the precise analysis population and reference categories for each column, the matching flow, and the statistical output for Table 2. No individual patient files are needed to clarify those questions.

Run `python -B source.py` here to reconstruct [the aggregate input](input.csv) from four public files after checking their SHA-256 hashes. It uses the repository's [static spreadsheet reader](../../supplements/content/static_cells.py). The 100 rows cover the two main tables, S2, S3 and S4. They omit the S1 subgroup study. The journal PDF used to check the main rows had SHA-256 `93863fb27164a51ee34e8144d74d4ad3d4951d58146ea0079e1dae0102ced54c`.

From this directory, `python -B audit.py`, `python -B rounding.py` `python -B figure.py` and `python -B test_audit.py` run offline. The odds ratio is the cross product of the two by two counts. The log standard error is the square root of the sum of their reciprocals. The interval is a normal approximation. Rounding bounds use the closest possible event proportions, the largest possible pooled binomial variance and a continuity correction, which gives a conservative test. The tests independently enumerate small examples.
