# Broad full-text review, records 240,001–245,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 96 flags in 45 articles, including 1 flag for a test statistic paired with a P value. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 21 | 15 | 18 | 54 |
| Plausible rounding or denominator explanation | 0 | 6 | 3 | 0 | 9 |
| Screening mismatch | 0 | 28 | 5 | 0 | 33 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 55 | 23 | 18 | 96 |

The article counts in those four scope categories are 0, 18, 15, 12, respectively. At least one discrepancy appears in 39 articles. Multiple flags can refer to one row. Claim tags identify one flag bearing on a primary claim and 13 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

## Asthma and respiratory outcomes

The only three flags on diagnosed asthma (066–068) are screening mismatches in the [asphalt worker study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6035487/), Table 1, row 6, cells 2–4. In all 21 flags here (065–085), the slash separates two counts. The second count divided by their sum reproduces each percentage.

- For asthma, 106/8, 41/3 and 87/13 give 8/114 (7.02%), 3/44 (6.82%) and 13/100 (13%). The footnote accounts for two and seven missing histories in the two worker groups of 116 and 51.
- Across the three groups, Pearson χ² = 2.648 on 2 df gives P = 0.2661, consistent with 0.27. A two-sided exact comparison gives 0.3166 by summing fixed-margin probabilities no greater than the observed probability over triples with 24 cases. The footnote allows chi-square or Fisher tests.

The primary claim flag (058) concerns the odds of reporting **more than one cold** per $100 of e-cigarette expenditure in the preceding month. [Table 3, row 3, last column](https://pmc.ncbi.nlm.nih.gov/articles/PMC5675454/) gives 1.36 with limits 1.05–1.28. The abstract gives 1.05–1.78 around the same estimate. Wheezing has a separate column. In the [absenteeism study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3129311/) (047), Table 3, row 7 gives a COPD rate ratio of 1.44 above its interval of 0.96–1.35. Results ranks COPD among the higher ratios. The asthma row is separate.

## Checking the reported tests

**[ECG changes](https://pmc.ncbi.nlm.nih.gov/articles/PMC5003308/) (050–054).** Table 5 labels the statistic chi-square. The Methods section mentions bias reduction without identifying the exact test. Allowing half a last digit for each entry, only two of 15 statistics fit (B/SE)², while 14 of the 15 printed P fields fit their chi-square statistic on one df. The exception, unflagged row 29, gives 0.735 and P = 0.319 versus 0.3913 by that calculation.

- Comparing the P fields to an assumed Wald test (052, 054) fails to establish a discrepancy. In row 41, −2.307/1.661 would give Wald χ² = 1.929 and P = 0.165. The printed 3.874 gives P = 0.0490 as shown. Table 4, rows 40–42 include a zero cell for this factor. These checks do not identify the fitted test or establish a change in significance.
- Truncating B toward zero to three decimals and rounding exp(B) to the shown precision can explain 14 of 15 odds ratios, including rows 4 and 41 (possible coefficients 1.9759 and −2.3078). Row 32 (051) still conflicts. Its 0.397 implies 1.487 versus 1.04. A hypothetical 0.0403 gives 1.0411 and, at SE 0.354, Wald P = 0.9094. This illustrates scale sensitivity without recovering a coefficient.

**[ICU admission summaries](https://pmc.ncbi.nlm.nih.gov/articles/PMC7837249/) (022–024).** Treating each Table 2 block as exhaustive independent group counts gives the following Pearson checks.

| Rows | df | Computed χ² and P | Printed χ² and P |
|---|---:|---:|---:|
| 17–20 | 3 | 0.614, 0.8932 | 6.24, 0.10 |
| 27–33 | 6 | 4.038, 0.6715 | 4.85, 0.56 |
| 35–38 | 3 | 2.048, 0.5624 | 1.15, 0.77 |

In the last block the counts add to 89 and 79 against headings of 88 and 80. Although 73/89 gives 82.0%, 15/89 gives 16.85% against 17.0%, and 60/79 gives 75.95% against 75.0%. Sparse cells limit the chi-square approximation. The intended entries remain uncertain.

**[Weight comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC7982078/) (096).** Table 1, row 6 reports P = 1.983. For the DS and RR columns, assuming independent complete groups, 49.45 ± 11.01 (198) versus 47.47 ± 11.8 (176) gives pooled t = 1.678 on 372 df, two-sided P = 0.0941 (Welch P = 0.0955). The mean difference is close to the entry. For the MDR versus DS columns of rows 5 and 6, the corresponding pooled P values for age and weight are 0.00446 and 0.000615. Rounding to three decimals gives the two displayed values in reverse order.

## Other comparisons

- In [Table 3, row 30 and Results section 3.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7295468/) (029), 53/70 is 75.71% against 75.5% in both places. The subgroup counts 42/51 and 11/19 give Pearson P = 0.03383, consistent with 0.034.
- In [Table 3, rows 15 and 24](https://pmc.ncbi.nlm.nih.gov/articles/PMC8425170/) (041–042), both renal outcomes have P = 0.032 for the flagged predictors. Under symmetric log-Wald limits, OR 1.088 with that P gives 1.007–1.175, fitting only the first printed bound. Row 24 and the renal risk factors paragraph in Results give 0.922, outside 0.985–0.999. A hypothetical 0.992 with the same P fits both rounded limits. The calculation cannot determine the intended estimate.
- In [Table 5 of the cost analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC5712179/) (034–036), log transformation and reference entries of 1.00 support a ratio scale despite the beta heading. Using zero as the null produced these flags.

## Source limits

Checks on 29 December 2026 used version 1 XML with matching SHA-256 for all 45 articles. PubMed returned records for 44. [The abstract with displaced column headings](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075757/) lacks a PMID in the source XML. The [linked correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC8041619/) for [PMC7892365](https://pmc.ncbi.nlm.nih.gov/articles/PMC7892365/) concerns author name order. No linked retraction appeared in the returned records. Later or unlinked notices may exist.

Review of [PMC7705438](https://pmc.ncbi.nlm.nih.gov/articles/PMC7705438/) was confined to aggregate XML Table 2. This was the only article with a second version listed. The table text matches across both versions. Flags 043–045 overlap [LB-0709 through LB-0711](../listed-broad/adjudications.csv) and count once across versions. Impact here is limited to the table comparison. For [PMC7563559](https://pmc.ncbi.nlm.nih.gov/articles/PMC7563559/) only aggregate XML Tables 3 and 4 were assessed. Rounding half up first to tenths and then to whole percentages reproduces all four flags (037–040).

Verify the flag keys and source references from the repository root.

    python3 -B research/fulltext/verify_reviews.py broad 240000 245000 broad-review-240000
