# Broad full-text review, records 235,001–240,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 110 flags in 41 articles, including 2 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 62 | 17 | 3 | 82 |
| Plausible rounding or denominator explanation | 0 | 7 | 4 | 4 | 15 |
| Screening mismatch | 0 | 11 | 2 | 0 | 13 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 80 | 23 | 7 | 110 |

The article counts in those four scope categories are 0, 26, 12, 3, respectively. At least one discrepancy appears in 33 articles. Multiple flags can refer to one row. Claim tags identify 13 flags bearing on primary claims and 18 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

No flag in this slice concerns a standalone clinical asthma variable. In [the peanut allergy study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3081065/) (095), the Canadian replication sample has a discrepancy for coexisting atopic dermatitis. Table III lists 286/383 (69.5%). The footnote gives 266 parental reports among 383 with data, or 69.45%, and separately mentions 257 physician diagnoses or confirmations. The percentage agrees with the footnote.

## Checks on respiratory studies

**[Ventilator-associated pneumonia](https://pmc.ncbi.nlm.nih.gov/articles/PMC5748108/) (006–013).** Table 1 has 82 patients with pneumonia and 115 without. For coronary heart disease, diabetes and COPD the counts are 58 versus 78, 23 versus 22 and 9 versus 10. Uncorrected Pearson χ² values are 0.189, 2.160 and 0.286 (P = 0.664, 0.142 and 0.593), versus 7.94, 20.93 and 14.43 printed. Two-sided Fisher tests also give P above 0.05 for all three. These crude comparisons cannot determine adjusted effects.

The abstract repeats all five flagged Table 2 odds ratios as independent risk estimates. None matches exp(B) at the reported precision for a one-unit contrast. Under ordinary unweighted logistic regression with an intercept and independent observations, a unit binary predictor has model-based SE at least 4/√197 ≈ 0.285. Each observation has information weight at most 1/4 and the centered predictor sum of squares is at most 197/4. Adjustment cannot increase that information.

- Diabetes and COPD have printed SEs of 0.181 and 0.021. Even expanding each interval outward by half the last digit and dividing its log width by 2 × 1.959964 gives SEs below 0.188 and 0.209.
- The same conditional check also reaches the unflagged age indicator and smoking rows (printed SEs 0.280 and 0.265, expanded widths implying SEs below 0.280 and 0.265). These observations do not add flags. The width check assumes 95% log-Wald limits. Different scales, samples, weighting or variance estimators could change these comparisons.

**[Anti-inflammatory treatment and survival](https://pmc.ncbi.nlm.nih.gov/articles/PMC8462025/) (020–027).** The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9693905/) replaces original Tables 1 and 4. In original Table 3 the glucocorticoid-only HR of 0.47 sits above 0.18–0.41, while the combination HR of 0.27 sits below 0.4–1.15. The first interval fits the combination coefficient and SE, exp(−1.3 ± 1.96 × 0.21). A shifted interval is possible. Table 7 gives 2.5 for the time-adjusted coefficient and 12.9 for its HR. Under nearest rounding even exp(2.55) ≈ 12.81 falls below 12.85. The interval 1.06–87.5 has geometric midpoint 9.63. The numerical conflicts leave the fitted estimates uncertain.

**[Disease progression](https://pmc.ncbi.nlm.nih.gov/articles/PMC7909135/) (019).** Table 3 prints an unadjusted CRP odds ratio of 1.103 outside 1.005–1.021. Separately, the adjusted CRP and BNP limits in the abstract and Results are 1.004–1.306 and 1.004–1.035. Table 3 gives 1.004–1.035 and 1.005–1.031. The prose CRP upper limit also appears in the NLR result. The adjusted point estimates remain inside both sets of limits.

**[Antibiotics and pneumonia](https://pmc.ncbi.nlm.nih.gov/articles/PMC6647917/) (028–038).** Two Table 2 percentages would reverse the direction of the comparison between the failure and no-failure groups. For positive blood culture, 16/67 versus 14/135 gives 23.9% versus 10.4% (second percentage printed as 66.8%). For antibiotics beyond 48 hours, 61/67 versus 136/140 gives 91.0% versus 97.1% (second printed as 67.3%). The totals agree with Table 1. Two-sided Fisher tests reproduce P = 0.0193 and 0.0803, respectively. Both checks favor the counts, without resolving the other discrepancies in Table 2.

**[Pediatric sleep](https://pmc.ncbi.nlm.nih.gov/articles/PMC5461280/) (045–048).** In Table 7, coefficients and SEs of (1.5582, 0.3031) and (1.421, 0.281) for the two snoring rows yield odds ratios and 95% limits of 4.7503 (2.6225–8.6044) and 4.1413 (2.3875–7.1833). With 1.96 as multiplier, truncation to two decimals reproduces all five numerical entries per row, ignoring the trailing letter in the second SE. The corresponding two-sided Wald P values are below 0.001, consistent with an omitted inequality. For age, −0.1799 and exp(−0.1799) ≈ 0.83535 likewise truncate to −0.17 and 0.83. A hypothetical SE of 0.0439 could reproduce the interval by truncation but differs from the printed 0.43. The age test remains discrepant.

## Other interpretations

- In [the emergency department study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9525338/) (093–094), Table 4 prints 100/420 as 24.0% versus 86/356 as 24.1%. The counts round to 23.8% and 24.2%. Whole-percent rounding with zero padding could explain 24.0% in isolation. An uncorrected two-sided pooled proportion test gives P = 0.9100 using counts, versus 0.9741 using displayed percentages as exact proportions and keeping group sizes fixed. The latter matches the printed P. This diagnostic does not establish how the test was performed. Both P values exceed 0.05.

- In [the metformin study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5510922/) (002–005), effect coding explains all three A1C ratios in Table 3. The reference coefficient implied by a zero sum is 0.7635. Exponentiating each difference from it gives 0.504, 0.305 and 0.307. All eight binary rows agree with exp(2B) to three decimals. The coding remains inferred.
- The [sleep and activity study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6611579/) (014–016) labels Table 3 as B (SE). In the age row, taking the entries as SE and Wald χ² instead and setting B = −SE × √χ² reproduces all three odds ratios and intervals to three decimals with SEs of 0.01040, 0.01176 and 0.01231. The heading still conflicts with this interpretation.
- In [the childhood immunoglobulin study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3361046/) (042), the abstract repeats the Table III odds ratio of 23.0. The coefficient −3.151 gives 0.043, or 23.36 on reversing the contrast. The Wald statistic of 10.903 would imply SE 0.954, versus 0.095 printed. For a binary indicator in the 48 children, the same conditional logistic bound above is 0.577. A decimal shift and contrast reversal could account for part of the disagreement.
- In [Table 1 of a respiratory study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7095298/) (052–065), all 14 entries headed P value exceed 1. Each equals 100 times its row count divided by 289 to nine decimals. This suggests percentages under a probability heading. The tests cannot be recovered from those entries.
- In [the association study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5854600/) (080–083), the logarithms of four entries in the Table 1 SE column reproduce the coefficients to displayed precision. Exchanging the OR and SE fields is plausible. It does not establish exact agreement with the reported P values.

## Coverage and verification

Checked 29 December 2026, Eastern time. All 41 first-version hashes matched. Five articles have a second listed version, all with matching table text. Six flags match [listed-version decisions](../listed-broad/adjudications.csv) LB-0685, LB-0686, LB-0688, LB-0698, LB-0699 and LB-0702. Count these cells once across versions.

PubMed returned all 41 records. In addition to the table correction above, linked corrections address [acknowledgments](https://pmc.ncbi.nlm.nih.gov/articles/PMC6199295/), [a figure](https://pmc.ncbi.nlm.nih.gov/articles/PMC7338670/) and [study design and ethics text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8532397/). Two records link comments outside this review. No linked retraction appeared in these records. Later or unlinked changes may exist.

Verify the flag keys and source references from the repository root.

```sh
python3 -B research/fulltext/verify_reviews.py broad 235000 240000 broad-review-235000
```
