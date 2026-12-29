# Broad full-text review, records 210,001–215,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 288 flags in 59 articles, including 5 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 39 | 53 | 35 | 127 |
| Plausible rounding or denominator explanation | 0 | 0 | 0 | 23 | 23 |
| Screening mismatch | 0 | 6 | 106 | 26 | 138 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 45 | 159 | 84 | 288 |

The article counts in those four scope categories are 0, 22, 23, 14, respectively. At least one discrepancy appears in 49 articles. Multiple flags can refer to one row. Claim tags identify 31 flags bearing on primary claims and 19 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

Two retracted articles account for 24 of the discrepancy flags. Of the primary-claim flags, 23 are in one of those articles. Claim tags refer to the published claims, regardless of subsequent withdrawal. Excluding both retracted articles leaves 103 discrepancy flags.

## Asthma and respiratory findings

- [Table 5, row 61](https://pmc.ncbi.nlm.nih.gov/articles/PMC7708101/) (105) is the only flagged standalone clinical asthma row. The first group shows 1/17 as 7%. The fraction gives 5.88%, or 6% at whole precision, also how 1/17 appears in row 22. The second group has 0/12. Two-sided Fisher P = 1 agrees with the table. The allergy comparison in row 60 (104) is separate. Only aggregate Table 5 was examined for this article.
- The [prenatal vitamin D trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC3691177/) (152) studied preschool wheeze, including an outcome combining wheeze and a positive asthma predictive index. The flag concerns baseline male sex in Table 1, row 4. The two groups give (32 + 26)/(56 + 52) = 53.70% versus 55%. In [Table 1, row 15](https://pmc.ncbi.nlm.nih.gov/articles/PMC8398693/) (273), the flag concerns heart conditions. The combined asthma and chronic obstructive lung disease row follows it.
- In [Table 1, row 27](https://pmc.ncbi.nlm.nih.gov/articles/PMC4320492/) (141), the abstract describes cavitary disease in a majority. The printed 51/145 gives 35.2%, whereas the complement 94/145 gives the printed 64.8%. The summaries alone do not resolve which count represents disease.
- [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC4869633/) (283–288) explicitly labels six values above one as correlations. The Results repeat 4.18 for rural residence and depression and 2.06 for absence of comorbidities and illness acceptance. As absolute t statistics with 100 degrees of freedom (102 participants, two groups), these would give two-sided P ≈ 0.000063 and 0.042, respectively, versus 0.000 and 0.039. Mislabeling is plausible. This calculation cannot recover correlation magnitudes or test directions.

## Conditional checks

### Length of stay in COPD

[Table 3, rows 3, 4, 14 and 25](https://pmc.ncbi.nlm.nih.gov/articles/PMC8200153/) (127–130) pairs coefficients with limits that exclude them. The note defines B as the unstandardized slope. The abstract repeats the age, sex and hemoglobin entries. These are presentation discrepancies. Mixing standardized coefficients with raw intervals could explain part of the pattern.

For a binary predictor with count k in N = 1,116, let s = √[k(N−k)/(N(N−1))]. If the interval is symmetric around a raw slope b and the listed coefficient is standardized, b × s divided by that coefficient estimates the SD of the transformed outcome. Using counts from Tables 1–2 for rows 9–12, 20, 21, 24 and 25 (297, 304, 247, 113, 128, 120, 230, 582) gives SDs of 0.318, 0.312, 0.311, 0.314, 0.316, 0.319, 0.314 and 0.314. Group 3 in row 25 thus fits this interpretation despite the note. The calculation assumes common cases, scales and ordinary indicator coding. Row 4 still pairs an interval crossing zero with P < 0.001. Standardizing a coefficient cannot by itself resolve that conflict under a matched two-sided test. The original fit is unknown.

### Invasive ventilation

[Table 2, row 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC8961324/) (177) reports univariate OR 4.424 (1.871–10.465) with P = 0.659. The interval implies a two-sided log-Wald P near 0.00071. The Results list five associated variables without this one. The discrepancy could affect which variables passed the stated screening criterion.

Table 1, rows 43–44 and 47, lists 44 and 53 in two treatment categories and 45 ventilation events in the training cohort of 103. As an illustration, 27/44 versus 14/53 gives OR = 27 × 39/(17 × 14) = 4.4244, SE of log OR = 0.4392 and 95% limits 1.8706–10.4648. This hypothetical comparison covers 97 observations. The margins would allow four further events among the remaining six. The joint counts, actual analysis denominator and handling of other observations are unknown.

### Laryngospasm

In [Table 2, row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9391671/) (192), 13/42 gives 31.0% to tenths versus 30.1%, also reported in the abstract. The original groups of 942 and 895 came from sequential years. Among 47 and 42 cases, 15 and 13 responded to the initial protocol, leaving 32 and 29 for the subsequent comparison.

Rows 3–4 are additional checks outside the flag count. The successes (21/32 versus 24/29) and remaining cases (11/32 versus 5/29) are exact complements. Using the same symmetric two-sided test on binary outcomes must give identical P values, unlike the printed 0.041 and 0.033. The Methods mention Student t and Mann–Whitney tests without assigning a test to each row. A pooled binary t test gives |t| = 1.5232 on 59 degrees of freedom, P = 0.1330. The tie-adjusted Mann–Whitney normal approximation without continuity correction gives |z| = 1.5067, P = 0.1319. Uncorrected Pearson and two-sided Fisher tests give 0.1287 and 0.1547. These checks do not reproduce the significance claim in Results and Discussion. They do not estimate a treatment effect across the two periods.

### Reflux survey

In [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8233534/) (238–247), the unmarried row gives B = −0.61 but adjusted OR = 1.85, repeated in the abstract. Exponentiation gives 0.543. Reversing the sign gives 1.84. The crude OR from Table 1 is 2.41. Adjustment and coding could change comparisons, but the printed coefficient and OR disagree for the same contrast.

For a unit binary predictor in ordinary unweighted logistic regression with an intercept and independent observations, each information weight p(1−p) is at most 1/4. After fitting the intercept the information is at most n/16. Additional adjustment cannot increase it at fixed fitted probabilities. Thus the conventional SE is at least 4/√320 = 0.224. The unflagged fast-food row (Table 2, rows 8–9 and Table 5, row 8) gives SE = 0.11. Even expanding both endpoints of 1.01–1.71 by 0.005 yields a log-Wald SE below 0.137.

For smoking (244), Table 3 gives 27 cases and 10 noncases among smokers, 190 and 93 among nonsmokers. The printed percentages also disagree with these counts. If these are the fitted groups, ordinary maximum likelihood balances fitted totals with observed totals within each group. Concavity of p(1−p) then bounds each group’s weight sum by cases × noncases / group size. The resulting SE floor is √(1/27 + 1/10 + 1/190 + 1/93) = 0.391, above 0.36. These bounds assume finite unpenalized estimates, conventional inverse information, a unit main effect without interactions and the indicated coding. Different scales, estimation methods or group definitions could change the comparison. The checks do not resolve the underlying data.

## Other screening decisions

- The notes to [Tables 3 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6466351/) distinguish uppercase P for the Pearson coefficient from lowercase p for significance. The 92 negative coefficients (001–092) were screened as probabilities. In [Tables 2–13](https://pmc.ncbi.nlm.nih.gov/articles/PMC10296932/) (153–176), p is a dimension in a simulation.
- In [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9892477/) (248–270), all 23 flagged percentages match the full column sizes 481, 246, 126 and 109 rather than the denominators inside the fractions. The note explains incomplete totals by missing information. The percentages and fractions answer different questions.
- In [Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6981984/) (274–279), the lower triangle of the correlation matrix gives standardized slopes of about −0.2165, −0.1440, −0.1267 and 0.1934 for the two regressions in the first group. These closely match the displayed coefficients. For the two covariance rows, the normal-theory statistic r√[(n−1)/(1+r²)] gives 6.986 and 5.309 using (r, n) = (0.448, 293) and (0.551, 122), versus 6.982 and 5.309. Standardized entries beside raw SEs are plausible, though the scales remain implicit.

## Coverage and verification

Checked 29 December 2026, Eastern time. First-version XML hashes matched for all 59 articles. For PMC8379583, PMC8817945 and PMC8931574, version 2 had identical table text. PubMed returned all 59 records. [PMC8460656](https://pmc.ncbi.nlm.nih.gov/articles/PMC8460656/) (139) has a [retraction notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC8511064/), as does [PMC8635950](https://pmc.ncbi.nlm.nih.gov/articles/PMC8635950/) (211–233, [notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC10412134/)). These rows are retained for coverage only. Two records linked comments, listed in the review table. Their contents were outside this check. The search cannot exclude other journal updates.

From the repository root, verify the flag keys, locations and source references against the inventory.

```sh
python3 -B research/fulltext/verify_reviews.py broad 210000 215000 broad-review-210000
```
