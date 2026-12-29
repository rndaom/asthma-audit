# Broad full-text review, records 205,001–210,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 213 flags in 69 articles, including 15 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 50 | 75 | 23 | 148 |
| Plausible rounding or denominator explanation | 0 | 6 | 13 | 0 | 19 |
| Screening mismatch | 0 | 3 | 25 | 15 | 43 |
| Unresolved | 0 | 0 | 3 | 0 | 3 |
| Total | 0 | 59 | 116 | 38 | 213 |

The article counts in those four scope categories are 0, 22, 33, 14, respectively. At least one discrepancy appears in 57 articles. Multiple flags can refer to one row. Claim tags identify 16 flags bearing on primary claims and 27 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Asthma scope

No flagged cell was a standalone clinical asthma estimate. In [Table 2 of the breast cancer cost study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3519543/) (161–168), rows 27–28 introduce smooth terms. The age-by-asthma interaction in row 33 (165) reports estimated degrees of freedom 8.9, rank 9, F = 12 and P < 0.001. The screen continued using the coefficient and standard error headings from above. In [Table 3 of the insurance study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4318200/) (108), row 44 concerns pharmaceutical insurance. The asthma medication block ends at row 43.

## Comparisons that affect interpretation

- [Table 4, row 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC8997598/) (009) and the abstract give a neutrophil hazard ratio of 13.44 with limits 1.05–3.68. The direction agrees, but the magnitude lies outside those limits.
- [Table 5, row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8424972/) (014) reports t = 1.756 and P = 0.041 for autumn. A conventional two-sided t test gives at least 0.079 after rounding. A one-sided test might explain P, but 1.368/0.762 gives 1.795 in the linear regression table. The abstract labels 5.956 an odds ratio and uses the same limits (2.719–7.921) that exclude the tabulated coefficient.
- [Table 4, rows 6–8](https://pmc.ncbi.nlm.nih.gov/articles/PMC5574202/) (028–030) gives P = 0.002, 0.038 and 0.000 for WHO grade, Ki-67 and molecular classification. Dividing each coefficient by its SE and using a two-sided normal reference gives 0.612, 0.149 and 0.986. The Results describe significant associations. A different test would need documentation.
- [Table 4 and the equation in Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC5713113/) (112–117) give 0.102 for the age coefficient in the table and 102 times the age variable in the equation. With the printed positive linear predictor in the exponential in the denominator, increasing the predictor lowers the calculated probability. Interpretation depends on which outcome was coded as the event. The hexane row gives (0.011/0.0001)² = 12,100 versus Wald 6.276 and OR 1.002 above the upper limit 1.001. The intended equation cannot be reconstructed from these entries.
- [Table 7, row 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6434261/) (135) calls for particular caution about the independent risk claim. For left ventricular ejection fraction, 1.041/0.576 gives two-sided Wald P ≈ 0.071, consistent with the interval 0.935–11.442 including 1 but at odds with P = 0.001.
- [Table 5, row 15](https://pmc.ncbi.nlm.nih.gov/articles/PMC9146893/) (149) prints 0.490 for vitamin D. The exponential of −0.010 is 0.990, inside 0.955–1.027. The reported P = 0.396 and the description of a nonsignificant result still agree.
- In [Table 1, rows 52–55](https://pmc.ncbi.nlm.nih.gov/articles/PMC8582831/) (172–176), counts 45, 185, 70 and 40 reproduce 9.26%, 38.07%, 14.40% and 8.23% with 486 as denominator. The cells specify 483. The subgroup mortality counts sum to 183 against 185 overall and 123/330 gives 37.27% versus 37.5274%. No replacement denominator is established.

### Ventilation duration

[Table III, row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7212209/) (181) gives P = 2.25 and Results gives 2.259. Neither is a probability. With the stated 90 per group, 6.77 ± 5.11 versus 5.17 ± 5.75 days gives a pooled independent t of 1.9732 on 178 degrees of freedom, two-sided P ≈ 0.05002. Varying each mean and SD by half the last displayed unit gives approximately 0.0484–0.0517. The rounded summaries cannot settle significance at 0.05.

As a sensitivity check only, keeping the summaries fixed and using a hypothetical 30 per group gives P ≈ 0.2593. For sepsis duration one row above (7.33 ± 5.11 versus 4.50 ± 4.59 days), the same calculation gives P ≈ 0.000132 at 90 per group and 0.02781 at 30, against 0.028 printed. This comparison does not establish the analysis sample size or the cause of the differences.

### Test direction unresolved

[Table 7, rows 2–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7720631/) (201–204) compares four distinct groups. In rows 2, 4 and 5 the upper normal tail at the absolute printed statistic gives 0.20611, 0.04746 and 0.04093. Allowing for rounding of the statistics can reproduce 0.206, 0.048 and 0.041. No one-sided specification was located in the article. The abstract and Results describe both the lower and the higher estimates as significant (t = −1.67 and +1.74). Even allowing for rounding, conventional two-sided t probabilities are at least 0.09393 and 0.08098. Neither meets 0.05. Separate prespecified directions are possible. Choosing a tail by observed sign would double the nominal per-comparison error rate under a symmetric continuous null. Three flags remain unresolved pending the test specification. Row 3 (202) has a separate conflict because −0.383/0.240 gives −1.596 versus −1.47.

## Reading the tables

- [Table 3, rows 2–7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8495079/) (015–020) pairs false-positive counts out of 60 with specificity percentages calculated from their complements. For example, 5/60 accompanies 92%, which fits 55/60. Table 2 uses true-negative counts under the same heading.
- [Tables 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7270845/) (047–053) likely pair standardized coefficients with raw intervals. Using pooled SDs from Table 2, the age coefficient 0.28 × 20.05/8.85 gives 0.63, close to the midpoint 0.64. For diastolic pressure 0.48 × 20.05/10.68 gives 0.90, matching the midpoint. In [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5511022/) (082–084), the TNFR2 interval midpoint divided by the coefficient is 98.93 in row 7 and 98.76 in row 28. Both articles leave the scales unclear. These are screening mismatches because the rule assumes common units.
- [Table 5, footnote b](https://pmc.ncbi.nlm.nih.gov/articles/PMC10092121/) (078–081) specifies linear differences for length of stay. The null is zero. In [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8172276/) (122–127), removing superscript footnote numbers resolves 123, 124 and 127. The remaining three still disagree with the exponentiated coefficients.
- For [the teleconsultation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7720768/) (205–213), truncating probabilities to three decimals is compatible with all nine flags. The original bootstrap output was unavailable.

## Coverage and verification

Checked 29 December 2026, Eastern time. All 69 first-version XML files matched the inventory hashes. For seven articles with later versions the latest listed table text matched the first. PubMed returned all 69 records. The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC8238561/) to [PMC8118742](https://pmc.ncbi.nlm.nih.gov/articles/PMC8118742/) concerns author spelling. Four records link comments (PMIDs 34281352, 33904949, 35405386 and 36372081), whose contents were outside this check. No linked retraction appeared. These checks do not cover all journal updates or underlying analyses.

Record 207,420 ([PMC6679631](https://pmc.ncbi.nlm.nih.gov/articles/PMC6679631/)) retains the original paired-test extraction failure. The review covers emitted flags only. From the repository root, verify the flags and source references against the inventory.

```sh
python3 -B research/fulltext/verify_reviews.py broad 205000 210000 broad-review-205000
```
