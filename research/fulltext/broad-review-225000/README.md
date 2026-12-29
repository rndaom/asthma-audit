# Broad full-text review, records 225,001–230,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 170 flags in 67 articles, including 9 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 44 | 60 | 20 | 124 |
| Plausible rounding or denominator explanation | 0 | 12 | 7 | 1 | 20 |
| Screening mismatch | 0 | 17 | 7 | 0 | 24 |
| Unresolved | 0 | 0 | 0 | 2 | 2 |
| Total | 0 | 73 | 74 | 23 | 170 |

The article counts in those four scope categories are 0, 34, 22, 11, respectively. At least one discrepancy appears in 56 articles. Multiple flags can refer to one row. Claim tags identify 10 flags bearing on primary claims and 36 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Scope and reported effects

No flag concerns a standalone asthma variable. For example, [the anesthesia study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8741138/) includes asthma at baseline, but 009–016 concern anesthesia subgroups and postoperative nausea or vomiting. In Table 2, rows 6–10, 12 and 16, the percentages fit subgroups of 24 or 80 even though each printed fraction uses 104. Table 3 and the text give 11/106 as 11% rather than 10.38%. Against 3/104 the uncorrected Pearson test gives P = 0.0295, consistent with the reported 0.03.

**[Stroke risk factors](https://pmc.ncbi.nlm.nih.gov/articles/PMC6909527/) (019–025).** The abstract and Results call hyperlipidemia and hypertension independent risk factors. Table IV gives crude stroke odds ratios of 3.004 and 3.388 for presence versus absence. Table V codes presence as zero and absence as one. In Table VI, the adjusted coefficients and standard errors give two-sided Wald P values of 0.896 and 0.989, consistent with the intervals spanning one but in conflict with the printed 0.006 and 0.014. For C3, SOD and TAC the conflict runs the other way. All three intervals exclude one while the significance column gives values above 0.05.

A separate precision check assumes conventional unweighted logistic regression with an intercept, independent observations, ordinary information-based standard errors and raw C3 in g/L as in Table V. Table IV gives means and SDs of 1.63 ± 0.27 and 1.10 ± 0.12 for 122 and 53 observations. Allowing half a final digit and even using group sizes in place of sizes minus one, the centered sum of squares S is at most 122 × 0.275² + 53 × 0.125² + (122 × 53 / 175) × 0.54² ≈ 20.829. A subset cannot increase S. With each logistic variance at most 1/4, information after fitting the intercept and other coefficients is at most S/4. The resulting SE floor of about 0.438 exceeds 0.428 in Table VI. Other units, data or estimation methods could change the comparison.

**[Cirrhosis and mortality](https://pmc.ncbi.nlm.nih.gov/articles/PMC8611210/) (160–161).** The abstract reports 40 deaths and also gives subgroup counts of 33 and 9, totaling 42 as in Table 5. Those counts give a crude OR of 6.151. Adjustment can change this estimate. Within Table 6 itself, B = 2.274 and SE = 0.515 give an OR of 9.718 (95% log-Wald interval 3.542–26.666) and two-sided P ≈ 0.0000101. The abstract uses P < 0.0001, while the table gives 0.0001. Both report OR 1.103 (1.037–1.282).

Under the same conventional assumptions, a binary indicator in at most 125 observations has S ≤ 125/4 and SE ≥ 4/√125 ≈ 0.358. Even expanding the printed limits for rounding gives log(1.2825/1.0365)/(2 × 1.959964) ≈ 0.05433 as the largest compatible SE for a symmetric 95% log-Wald interval. These checks leave the intended effect size and event total uncertain.

## Alternative readings

- **Stepwise tests (031–034).** In [Table 4 on dementia progression](https://pmc.ncbi.nlm.nih.gov/articles/PMC8249246/), truncating the hazard ratio and both limits to two decimals reproduces rows 2 and 4 from exp(B) and exp(B ± 1.96 SE). Row 3 gives exp(0.827) ≈ 2.286 versus 2.35. Individual Wald tests in rows 3 and 4 give P ≈ 0.00203 and 0.00664. The final column repeats 0.0001 at every step after two columns labeled R squared and Total R squared. It could refer to a cumulative test. Without a test label or underlying output, 032 and 034 remain unresolved.
- **Paired language versions (065–084).** All 20 flagged entries in [the cardiovascular registry](https://pmc.ncbi.nlm.nih.gov/articles/PMC10263458/) recur in the Portuguese tables with decimal commas. In XML table 11, rows 1–7, using 256 instead of 264 reproduces the percentages. The eight etiology counts including “Others” sum to 264, and the prose repeats several percentages. The intended denominators remain unclear. In XML table 12, both blocks ending at rows 30 and 41 round independently to 99.9%. Assigning the residual to the last category explains 082–083.
- **Test headings (085–087, 106–115).** In [the hemodynamics study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4901461/), Table 2 labels a t statistic. Reading the entries as F(1,47) instead reproduces the P fields in ten of 14 rows, including 086 and 087, but fails in rows 12–15. This does not identify the actual test. In [the quality-of-life comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC5026674/), the last three cells of all ten Table 2 rows repeat the corresponding SD, mean and SD in Table 1 under headings for degrees of freedom and P. The Results cite Table 2 for a variance check. These flags do not test the later outcome comparisons.
- **Truncation (169–170).** In [the endothelial function study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8141349/), all six Table 4 rows are compatible with truncating hazard ratios to two decimals and rounding coefficients, standard errors and two-sided Wald P values to nearest at printed precision, respecting the inequality. Illustrative (B, SE) pairs in row order are (-1.84, 0.68), (0.52, 0.464), (-0.70, 0.43), (1.034, 0.46), (0.3649, 0.409) and (-0.5449, 0.497). This establishes compatibility only.

## Coverage and corrections

Checked 29 December 2026, Eastern time. All 67 version 1 XML hashes matched. For 153 only the aggregate Table 1 comparison was examined. Both available second versions have matching table text. Ten flags recur with the same verdicts in the [listed-version review](../listed-broad/adjudications.csv), LB-0609–0615 and LB-0617–0619. These are repeated observations of the same cells.

PubMed returned all 66 available identifiers. PMC8053744 had no PMID in the source. Five flags in [a retracted article](https://pmc.ncbi.nlm.nih.gov/articles/PMC6291082/) (094–098) refer to a variable labeled P and are retained solely for coverage. See the [retraction notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC11996073/). Six records link comments whose contents are outside this review.

The [registry erratum](https://pmc.ncbi.nlm.nih.gov/articles/PMC10263390/) concerns an author name and reference 18. The [correction to the arthritis study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8044154/) concerns the abstract. For 009–016, [one anesthesia correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9486149/) concerns the display of negative numbers. Only a [preview of the other correction](https://link.springer.com/article/10.1007/s12630-022-02293-2) was accessible here. Its effect on the flagged entries remains unknown. Other updates may exist.

From the repository root, verify the flag keys, locations and source references against the inventory.

```sh
python3 -B research/fulltext/verify_reviews.py broad 225000 230000 broad-review-225000
```
