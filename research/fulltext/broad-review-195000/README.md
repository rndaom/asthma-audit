# Broad full-text review, records 195,001–200,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 154 flags in 51 articles, including eight pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 36 | 49 | 27 | 112 |
| Plausible rounding or denominator explanation | 0 | 14 | 8 | 0 | 22 |
| Screening mismatch | 0 | 3 | 10 | 7 | 20 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 53 | 67 | 34 | 154 |

The article counts in those four scope categories are 0, 21, 24, 6, respectively. At least one discrepancy appears in 40 articles. Multiple flags can refer to one row. Claim tags identify 7 flags bearing on primary claims and 9 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Asthma variables

- **[Sleep apnoea follow-up, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7487348/) (106).** In the CPAP group, the female asthma count is 10/81. Rounding 12.34568% to 12.35% and then to tenths gives the printed 12.4%. The same rule reproduces the other two borderline entries, 20/105 and 1/26. Comparing 10/81 with 35/650 among men gives uncorrected Pearson χ² = 6.041 and P = 0.014, consistent with 0.01 to two decimal places. Both P values exceed the table’s multiple-comparison threshold of 0.004.
- **[Table 1, row 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC10414638/) (151–152).** The two asthma cells display counts for men and women separated by a slash. Two women in groups of 60 and 30 account for 3.3% and 6.7% of the respective groups. The screen read each pair as a fraction. The same layout explains the hepatitis row (153).

## Checks on reported claims

**[Maternity care trial, Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC7537886/) (013–014, 017).** The abstract and Results call breastfeeding more frequent in the intervention group both immediately after birth and at discharge, with significant differences. The Methods section specifies χ² tests for categorical secondary outcomes. Using the printed fractions as independent observations gives the following uncorrected Pearson tests and conventional log risk-ratio intervals.

| Outcome | Intervention | Standard care | Reported RR (95% CI) | Recalculated RR (95% CI) | P |
|---|---:|---:|---:|---:|---:|
| Immediate initiation, row 24 | 133/161 | 118/158 | 1.12 (1.02–1.22) | 1.106 (0.986–1.241) | 0.0840 |
| At discharge, row 37 | 112/161 | 89/158 | 1.23 (1.03–1.46) | 1.235 (1.041–1.465) | 0.0144 |

Only the discharge comparison meets 0.05 in this calculation. The immediate percentages implied by the counts are 82.61% and 74.68%, versus 80.7% and 75.2% printed. Using 157 as the standard-care denominator would fit 75.2% at initiation and 56.7% at discharge. It would still give P near 0.103 and 0.017, respectively. This is a sensitivity check. The Methods section also mentions logistic adjustment and a separate analysis plan (S1 Text). Neither an adjusted result for this comparison nor the separate plan was verified here. The intended denominators, missing outcomes and any dependence among observations cannot be recovered from these cells.

**[Bypass surgery, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8904220/) (020).** The abstract and Results repeat the pump-conversion relative risk of 17.4 and interval of 1.63–4.41. The estimate exceeds the upper limit. **[Bowel obstruction, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8684130/) (116)** names COPD as a predictor in the abstract. The table reports OR 2.56 with limits 1.02–1.05. Neither interval can be repaired uniquely from the printed row.

**[Physical fitness and quality of life, Tables 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5930752/) (033–035).** The abstract highlights endurance. Its t statistic of 1.04 has a conventional two-sided P above 0.29 even at infinite degrees of freedom, versus 0.05 printed. The functional reach and age pairs in Table 4 also fall below two-sided probability bounds. These checks leave the original regression and variance attribution unresolved.

**[Air pollution and health spending, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7576550/) (077–078).** Dividing the coefficients by the SEs gives 1.314 for GDP and 1.196 for carbon dioxide, each about one below the printed t statistic. Normal two-sided P values for these quotients are 0.189 and 0.232. Significance at 0.05 depends on which entries are used. The conclusion specifically cites the carbon dioxide association from this regression. This check does not address the separate causality test.

Other reported comparisons include the signs of both the estimate and one interval endpoint in [the breathlessness analysis, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9978530/) (025), the repeated missing-score percentage in [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7648301/) (027), a chemotherapy subgroup interval in [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9972118/) (046), and the repeated screening proportion in [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9857639/) (076). The last proportion fits 5,177/8,460 (61.19%). The printed denominator of 8,640 conflicts with the other cohort description and the sum of eligible and ineligible counts.

## Scale and column checks

- [Geographical regression, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7781405/) (112–114) has vertically merged labels. The screen compared SE with t. Reading the next pair of columns gives the actual t and P.
- [Medication adherence, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5975380/) (125–129) reports five odds ratios reproduced by `exp(2B)`. The limits also track `exp(2B ± 3.92 × SE)`. A two-unit contrast such as −1 to +1 fits the comparison. For comparison, the age row gives exp(0.0170) ≈ 1.017 for a single year. Exact coding was not verified.
- [Depression scores, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC9196153/) (136–142) gives β, SE and t. The caption says logistic, while Methods and Results describe linear regression. Pairing standardized β with raw SE could explain why β/SE fails. For example, the risk-group row implies a raw slope of 4.103 × 0.150 = 0.61545. With predictor SD near 0.5, β = 0.052 implies a response SD near 5.92. The age row implies a raw slope of −0.01617 and a similar response SD for age SD near 15 years. This scale interpretation is conditional on the analysis subset.

## Notices and versions

**Retracted.** [The sepsis article](https://pmc.ncbi.nlm.nih.gov/articles/PMC8759882/) (047–068) is linked to [a publisher retraction](https://pmc.ncbi.nlm.nih.gov/articles/PMC10718804/) (PMID 38094839) concerning the publication and peer review process. Tables 3 and 4 contain inconsistencies among coefficients, odds ratios and significance entries. Table 4 concerns the abstract’s prognostic claims. In row 4, truncating a coefficient of 1.24703 and SE of 0.35909 could explain the odds ratio of 3.48 and Wald statistic of 12.06 (067). However, the sole entry under 95% CI is 1.68. If this is the lower Wald limit, it would require an SE near 0.372 using the reported odds ratio, incompatible with 0.35 even under truncation. The probability also disagrees with the Wald statistic (068). The numerical checks describe the printed material only.

The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC7734606/) for [PMC7691970](https://pmc.ncbi.nlm.nih.gov/articles/PMC7691970/) addresses the Figure 2 caption. Table 1 still shows 17/137 (7.17%). The overall denominator 318 less 81 deceased leaves 237, and 17/237 gives 7.17%. Both listed versions have the same table text. The two versions of [PMC9196153](https://pmc.ncbi.nlm.nih.gov/articles/PMC9196153/) also agree on table text. PubMed links [PMC8460570](https://pmc.ncbi.nlm.nih.gov/articles/PMC8460570/) to a [comment](https://pubmed.ncbi.nlm.nih.gov/33733373/) whose contents were not assessed.

## Verification

Checked 29 December 2026 Eastern time. All 51 version 1 XML hashes match the inventory. PubMed returned the 51 matching records. This notice check is limited to the available PubMed links and the two linked notices examined above. Europe PMC and Crossref were not queried in this slice. No individual data or original regression output were used.

From the repository root, verify locations, numbers and hashes against the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 195000 200000 broad-review-195000
```
