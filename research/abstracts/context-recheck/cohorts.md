# Study rows and pooled results in two reviews

Checked 29 December 2026. The distinction between an individual study, a subgroup and the full set of studies matters when comparing text with a forest plot.

## Asthma, atopy and food allergy

The [review of filaggrin variants](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105850/) reports an asthma odds ratio of 1.90 (95% CI 1.33–2.71). Section 3.4 says five of seven studies found a statistically significant association. In Figure 2, **four** individual intervals exclude one, those for references 39, 78, 84 and 85. The other three intervals are 0.32–3.82, 0.81–2.67 and 0.71–1.61. The count uses the plotted 95% intervals. Other tests in the original studies could differ.

| Cohorts | Figure | Printed pooled odds ratio (95% CI) | Replay from displayed rows |
|---|---|---|---|
| Asthma or wheeze | 2 | 1.90 (1.33–2.71) | 1.899 (1.329–2.714) |
| Atopy | 3 | 3.01 (1.24–7.35) | 3.015 (1.236–7.355) |
| Food allergy | 4 | 1.79 (1.11–2.88) | 1.787 (1.109–2.879) |

Two discrepancies concern other outcomes in the same review.

* Section 3.5 reports an atopy odds ratio of 2.15 with limits 215 and 29.8 for reference 48. Figure 3 gives 8.00 (2.15–29.80). The first limit in the figure matches the estimate in the prose.
* Section 3.6 gives 2.50 (1.19–2.88) for reference 81. Figure 4 gives 2.50 (1.19–5.25). The upper limit of 2.88 belongs to the pooled row.

Run `python3 -B research/abstracts/context-recheck/cohorts.py` to repeat the [calculation](cohorts.py). The script estimates each log odds ratio’s standard error as the log interval width divided by 3.92. It fits a random-effects model by restricted maximum likelihood and uses normal limits. All 14 weights agree within 0.04 percentage points. The inputs are rounded and these checks do not independently validate study selection or the original estimates.

## Asthma and intensive care admission

In the [COVID-19 review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9211747/), the abstract prints 1.21 with a 95% interval of 0.99 to `1.1.48`. The Results give 1.21 (0.99–1.48) for the 15 studies the review rated high quality. Figure 2B gives 1.207 (0.989–1.475) for that subgroup. Its all-study row gives 1.149 (1.012–1.305). Only the latter interval excludes one. The plot gives P = 0.54 for the subgroup comparison. The difference in whether an interval includes one does not demonstrate that the quality groups differ. This is a check of printed labels, without a new pooled analysis.
