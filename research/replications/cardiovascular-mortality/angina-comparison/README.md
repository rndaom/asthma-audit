# What did the vasospastic angina study compare?

[Hung et al. (2015)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4620748/) found that a prior asthma diagnosis was more common among patients with coronary vasospastic angina than among patients treated for obstructive coronary artery disease. **Both groups were selected for a coronary condition.** The comparison alone cannot tell us how often people with and without asthma in the general population develop angina.

[Table 2, last column](https://pmc-oa-opendata.s3.amazonaws.com/PMC4620748.1/medi-94-e1880-g003.jpg) reports an adjusted odds ratio of **1.85 (95% CI 1.47–2.32)**. The same numbers appear under a relative risk heading in [Jiang et al., Figures 1–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig3-17534666251333965). The distinction concerns the population and outcome being compared. An association with prior asthma within this selected sample remains a possible interpretation. The numbers alone do not establish a causal effect or show what calculations the review performed.

## Who entered the study?

Hung’s *Data Source* and *Patient Identification* sections describe Taiwan’s National Health Insurance Research Database from 2000 through 2011. The authors call the study a population-based cohort study. Their *Statistical Analysis* section also describes a retrospective case-control comparison using conditional logistic regression.

Patients with newly diagnosed vasospastic angina had no coronary intervention during the index admission. Controls had no vasospastic angina and underwent coronary intervention for obstructive disease. The investigators looked back for asthma diagnoses before that admission and matched four controls to each case using propensity scores. The resulting one-in-five proportion of cases follows from matching. It cannot supply a population incidence rate.

[Table 1, asthma row](https://pmc-oa-opendata.s3.amazonaws.com/PMC4620748.1/medi-94-e1880-g001.jpg) gives the counts directly. The other counts below follow by subtraction.

| Stage and group | Prior asthma | No recorded prior asthma | Total | Prior asthma (%) |
|---|---:|---:|---:|---:|
| Before matching, vasospastic angina | 133 | 3,447 | 3,580 | 3.7 |
| Before matching, controls | 3,939 | 215,576 | 219,515 | 1.8 |
| After matching, vasospastic angina | 116 | 2,971 | 3,087 | 3.8 |
| After matching, controls | 252 | 12,096 | 12,348 | 2.0 |

The matched total of 15,435 agrees with [Jiang’s Table 1, reference 24](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#table1-17534666251333965). The 12 calendar years span recruitment. Hung’s matched groups have mean follow-up times of 4.9 and 4.7 years respectively.

## Why the crude odds ratio can differ

Combining the matched rows into a single table gives `(116 × 12,096) / (2,971 × 252) = 1.874116`. Hung’s Table 2 reports a crude odds ratio of **1.90 (1.52–2.38)**, then 1.88 (1.50–2.36) after adjustment for age and sex, and 1.85 with additional adjustment. Conditional logistic regression uses the composition of each matched set, which the aggregate table does not give.

Here are two **hypothetical** ways of grouping the same totals into sets of one case and four controls. Each entry gives the number of sets, followed in parentheses by the number in which the case had prior asthma. No sets in these examples contain four or five people with asthma.

| Example | 0 with asthma | 1 with asthma | 2 with asthma | 3 with asthma | Conditional odds ratio (95% CI) |
|---|---:|---:|---:|---:|---:|
| A | 2,747 (0) | 315 (102) | 22 (12) | 3 (2) | 1.901129 (1.515592–2.384739) |
| B | 2,742 (0) | 332 (106) | 3 (2) | 10 (8) | 1.900144 (1.515633–2.382204) |

For example, A has 102 + 12 + 2 = 116 cases with asthma. Across both groups, 315 + 2 × 22 + 3 × 3 = 368 people have asthma, leaving 252 controls with asthma. With a Wald interval on the log scale, both examples reproduce the printed crude estimate and limits after rounding. This establishes compatibility. Neither example identifies the actual matched sets or verifies the adjusted analysis.

## Reproduce the examples

Run `python -B research/replications/cardiovascular-mortality/angina-comparison/check.py` offline. [The calculation](check.py) uses one binary predictor for prior asthma. In a set with `m` members with asthma and odds ratio `t`, the conditional probability that the case has asthma is `p = m × t / (5 − m + m × t)`. The script solves for the value of `t` at which these probabilities sum to 116 across all sets. It uses `1 / sqrt(sum(p × (1 − p)))` as the standard error of the log odds ratio and exponentiates the log estimate plus and minus 1.96 standard errors.

Checked 29 December 2026. The retrieved [PubMed record](https://pubmed.ncbi.nlm.nih.gov/26496346/) had no linked correction or retraction. Later changes may be missing.
