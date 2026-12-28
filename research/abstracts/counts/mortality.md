# What does 107 out of 160 measure?

The [review of COVID-19 outcomes and inhaled corticosteroids, PMID 38075428](https://pmc.ncbi.nlm.nih.gov/articles/PMC10705848/) describes 60.88% as mortality among asthma patients taking inhaled corticosteroids (ICS). Its own [Figure 2](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d26e/10705848/19b14d915180/1124-9390_31_4_2023_440-448f2.jpg) shows **160 is the combined number of deaths** across the two asthma groups. Of those who died, 107 were in the ICS group and 53 were in the comparison group. Thus 66.875% of those who died were in the ICS group. This does not tell us what caused their deaths. The percentage printed in the abstract and Results thus has an arithmetic problem in addition to the wrong denominator for a mortality claim.

The same denominator pattern occurs in all three rows. Only the first triggered the arithmetic screen. The other two illustrate why the meaning of each denominator matters even when the division checks out.

| Figure 2 subgroup | Printed percentage | Share of deaths in ICS group | Deaths / people in ICS group | Deaths / people in comparison group |
|---|---:|---:|---:|---:|
| Asthma | 60.88% | 107 / (107 + 53) = 66.88% | 107 / 101,132 = 0.106% | 53 / 108,493 = 0.049% |
| COPD | 68.46% | 382 / (382 + 176) = 68.46% | 382 / 105,862 = 0.361% | 176 / 44,568 = 0.395% |
| All patients subgroup | 7.49% | 107 / (107 + 1,321) = 7.49% | 107 / 848 = 12.618% | 1,321 / 13,156 = 10.041% |

These are checks of totals, **not estimates of an individual patient's risk or the effect of treatment**. The abstract labels the third percentage overall, while Results describes other patients. The corresponding figure row covers only a subset of included comparisons. Denominators mix incompatible populations. The [Schultze cohort, Results and Table 2](https://research-information.bris.ac.uk/ws/portalfiles/portal/280791376/1_s2.0_S221326002030415X_main.pdf#page=6) used primary-care records and compared high-dose prescriptions in 101,077 people with 108,441 prescribed a short-acting bronchodilator alone in the contrast selected for this review. The additional 608,972 prescribed low or medium doses are outside that contrast. By contrast, the [Choi study](https://www.mdpi.com/2077-0383/9/11/3406) used hospitalized patients for its mortality comparison. Neither the death shares nor a simple division of totals can replace a properly specified analysis across studies.

## Overlap in the overall mortality analysis

[Choi supplementary Table S7](https://mdpi-res.com/d_attachment/jcm/jcm-09-03406/article_deploy/jcm-09-03406-s001.pdf) shows the hospitalized cohort and its two subgroups. The primary paper's Methods assigns those meeting both disease definitions to COPD. Figure 2 of the review gives all three Choi rows positive weight in the overall result.

| Choi population | ICS deaths / people | Comparison deaths / people | Figure 2 weight |
|---|---:|---:|---:|
| All hospitalized | 9 / 101 | 209 / 5,809 | 9.2% |
| COPD subset | 7 / 45 | 51 / 540 | 7.1% |
| Asthma subset | 2 / 55 | 4 / 52 | 2.3% |

Counting all rows as independent repeats 585 + 107 = 692 participants and 58 + 6 = 64 deaths in the overall totals. The two disease-specific rows are distinct from each other. This overlap alone does not invalidate the asthma-only result. Figure 2 reports a wide asthma odds ratio interval of 0.28 to 5.93 around 1.29. The descriptive error does not by itself establish that the odds ratios were calculated incorrectly.

## Other reporting checks

- [Figure 3.2](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d26e/10705848/2b1e9e5e95a0/1124-9390_31_4_2023_440-448f3.jpg) gives p = 0.006 for the overall ICU sensitivity effect. The Results gives p = 0.05, which the figure assigns to heterogeneity. Both appear in the same plot. A label mix-up is plausible.
- [Figure 4](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d26e/10705848/b4e7d3e2e2e2/1124-9390_31_4_2023_440-448f4.jpg) shows three hospitalization comparisons, Chiba, Sen and Wang. The Results mentions five studies. The plot's three rows account for all 449 and 448 events displayed.

The [six-study reconstruction](../../clinical/ics-mortality/README.md) reproduces the seven printed analyses and tests how the results change under different assumptions.

These checks establish discrepancies in the public report and overlap in the plotted analysis. They establish neither intent nor a basis for changing prescribed treatment.
