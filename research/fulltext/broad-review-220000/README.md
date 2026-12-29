# Broad full-text review, records 220,001–225,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 164 flags in 75 articles, including 4 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 62 | 34 | 23 | 119 |
| Plausible rounding or denominator explanation | 0 | 15 | 7 | 1 | 23 |
| Screening mismatch | 0 | 9 | 13 | 0 | 22 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 86 | 54 | 24 | 164 |

The article counts in those four scope categories are 0, 39, 29, 7, respectively. At least one discrepancy appears in 64 articles. Multiple flags can refer to one row. Claim tags identify 8 flags bearing on primary claims and 31 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Asthma and wheeze

No flag in this slice concerns a standalone asthma variable. [Infant wheeze at six months](https://pmc.ncbi.nlm.nih.gov/articles/PMC5681433/) (147) is a separate outcome. Table 4, rows 6–9 give 19 and 37 infants with caregiver-reported wheeze at the two sites, totaling 56. The treatment cell gives 37/56 as 67%, compared with 66.07% from the fraction. The other five treatment cells round as printed. The cumulative cell counts infants across visits and need not equal the sum of visit counts.

## Comparisons affecting reported associations

These checks use aggregate summaries. They do not identify corrected estimates or support causal or clinical conclusions.

**[Medication errors](https://pmc.ncbi.nlm.nih.gov/articles/PMC7710866/) (111–115).** Table 3, rows 7–9 report significant associations despite 95% intervals spanning one. Rows 10 and 13 have the opposite conflict. For multiple prescribers the abstract and table give OR 1.12 (0.64–1.76), P = 0.001. The trainee practitioner row gives 1.03 (0.61–1.65), P = 0.003.

For an ordinary unweighted logistic regression with an intercept, each information weight p(1−p) is at most 1/4. The information for a main effect after allowing for the intercept and other covariates is therefore at most one quarter of the predictor’s centered sum of squares. With at most one observation per patient in the stated cohort of 803, a unit binary contrast has SE at least 4/√803 = 0.1412 approximately. If the prescriber variable is a raw count, Table 1, row 7 reports SD 0.73. Allowing up to 0.735 gives the more permissive SE bound 2/(0.735√803) ≈ 0.0960. This also covers a subset of those observations because deleting observations and recentering cannot increase the centered sum of squares.

Even allowing the odds ratio to reach 1.125 gives an absolute Wald statistic |z| at most 0.835 for a binary contrast or 1.227 for the count. For a binary trainee indicator, allowing OR 1.035 gives |z| at most 0.244. Neither result supports the printed P value under these assumptions. These bounds require conventional inverse-information SEs, finite unpenalized estimates, the indicated coding and no additional observations. Alternative scales, repeated records, weights, estimators or tests could change the calculation.

**[Maternal outcomes](https://pmc.ncbi.nlm.nih.gov/articles/PMC8384487/) (153).** Table 3, rows 13–15 give four deaths among 133 pregnancies with COVID-19 and none among 165 without it. Pearson P ≈ 0.0249 without continuity correction and two-sided Fisher P ≈ 0.0387. Table 4, row 5 gives 1.10 for both crude OR and P, and adjusted OR 0.09 (0.01–1.35), P = 0.15. The Results distinguish the crude and adjusted significance claims.

On these same records an ordinary unpenalized logistic fit with intercept and COVID-19 indicator has no finite maximum-likelihood estimate. Decreasing the intercept and increasing the indicator coefficient by the same amount leaves the exposed group unchanged and improves the likelihood for the group with no events. This remains true with the stated ethnicity and trimester terms. Different records, endpoint definitions, penalization, other estimation methods or nonconvergence would require separate evidence.

**[Survival after gastrectomy](https://pmc.ncbi.nlm.nih.gov/articles/PMC8085450/) (109–110).** Table 3, row 3 gives B = 0.799 and SE = 0.483 for splenectomy. Exponentiation gives 2.223 and Wald limits about 0.863–5.730, close to 0.863–5.726. The squared ratio is 2.737, giving two-sided Wald P = 0.0981 versus 0.006. This affects the reported independent association. The table labels hazard ratios while the text describes logistic regression. Neither label resolves the Wald discrepancy. Table 1’s univariate survival comparison (P = 0.002) is a separate test.

**[In-hospital mortality prediction](https://pmc.ncbi.nlm.nih.gov/articles/PMC5756740/) (149–150).** In Table 2, row 4, the pH coefficient −6.028 and SE 4.737 imply Wald χ² = 1.619, P = 0.2032, OR = 0.00241 and an upper 95% log-Wald limit near 25.96. The table gives 11.450, 0.001, 0.001 and 0.002. The equation repeats −6.028. A hypothetical −16.028 and SE 4.736708 fit the displayed SE and Wald statistic but imply an OR near 0.00000011 and upper limit near 0.00118. Ordinary rounding still fails to reproduce both entries.

If age is complete for the 90 deaths and 1,612 survivors, pooling the means and sample SDs in Table 1, row 2, including between-group variation, gives 72.43 ± 7.80 years for 1,702 observations. Table 5, row 2 gives 73.52 ± 6.57 for that derivation cohort. The male counts in row 3 reconcile (47 + 813 = 860). Using the displayed summaries and the stated unpaired Student t test gives |t| = 3.661 on 1,700 df, P ≈ 0.000259 versus 0.168 in Table 1. Comparing the derivation and validation groups as printed in Table 5 gives |t| = 4.393 on 2,429 df, P ≈ 0.0000117 versus 0.842. Missing observations or different samples could change these checks.

## Rounding and table structure

- [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9901837/) (028–029) has the same text in both versions. The [version 2 review](../listed-broad/adjudications.csv) counts LB-0567 as a discrepancy. Independent rounding of the three severity shares gives 21.3%, 25.6% and 53.1%, already totaling 100%. Here we retain a plausible alternative for 028. Truncating the smaller shares to 21.2% and 25.6% and allocating the remainder to the largest gives the printed 53.2%. The same approach gives 59.2% after 38.3% and 2.5% in the intensive care block (029, LB-0568). In that block independent rounding leaves 0.1 percentage point unallocated. The convention is unverified and need not apply across the table.
- In [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5432784/) (059), 4/11 gives 36.4%, as stated in the Results, versus 50% in the table. Comparing 28/34 with 4/11 gives two-sided Fisher P = 0.00674, consistent with the reported 0.007. The discrepancy affects the displayed size of the main comparison but leaves its direction unchanged.
- In [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC6795432/) (034), rounding percentages half up to hundredths and then tenths matches all 16 simple count fractions. Thus 74/89 gives 83.15% and then 83.2%. In [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7571604/) (107), the same rule matches all seven first percentages. Subtracting each from 100% gives all seven complements. These are plausible reporting conventions.
- In [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5045356/) (086–096) the screen paired standardized β with the SE of the separate raw coefficient B. For all 11 flags the raw B and SE allow the printed t after accounting for rounding. The review table gives numerical examples.
- The checks for [flag 042](https://pmc.ncbi.nlm.nih.gov/articles/PMC5047415/) and [flags 131–132](https://pmc.ncbi.nlm.nih.gov/articles/PMC8433214/) were limited to the flagged aggregate tables. The latter two values fall under ANOVA F after accounting for merged cells.

## Coverage and verification

Checked 29 December 2026, Eastern time. All 75 first-version XML hashes matched. The eight second versions listed in the review table have identical table text. PubMed returned all 75 records. The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC7552518/) to the [pneumonia study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6299604/) concerns a name. The Table 4 discrepancies (118–119) remain separate. Two records link comments whose content was outside the review. No linked retraction appeared in the returned records. Other updates may exist.

From the repository root, verify the flag keys, locations and source references against the inventory.

```sh
python3 -B research/fulltext/verify_reviews.py broad 220000 225000 broad-review-220000
```
