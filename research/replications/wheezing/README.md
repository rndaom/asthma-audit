# The education result in a study of 385 children

The [paper on hospitalized children with recurrent wheezing](https://pubmed.ncbi.nlm.nih.gov/40842803/) reports a strong association between parental education and the primary caregiver. The printed counts contradict this conclusion. A separate, weak correlation between environmental scores and asthma control reproduces. The adjusted analysis needs clarification before its coefficients can be interpreted.

Checked against the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12367234/) and [journal PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12367234.1/PMC12367234.1.pdf) on December 28, 2026. The archived XML and PDF agree on the central entries. Neither the [PubMed record](https://pubmed.ncbi.nlm.nih.gov/40842803/) nor the [Crossref record](https://api.crossref.org/works/10.7759/cureus.88453) showed a linked update. These checks cannot rule out an unindexed change.

## What the counts say

Table 10 uses a chi-square test. Its caregiver by education table has 3 rows and 4 columns, so there are 6 degrees of freedom.

| Primary caregiver | No formal education | Primary | Secondary | Higher | Total |
|---|---:|---:|---:|---:|---:|
| Mother | 27 | 43 | 27 | 10 | 107 |
| Father | 47 | 63 | 48 | 18 | 176 |
| Grandparents | 17 | 36 | 35 | 14 | 102 |
| Total | 91 | 142 | 110 | 42 | 385 |

The counts give Pearson χ² = 6.1103, matching the printed 6.11. **The corresponding p-value is 0.41095.** Both Table 10 and the accompanying paragraph give p < 0.001. The smallest expected count exceeds 11. A sparse table does not explain the mismatch. Education is a secondary demographic comparison. Its non-significance says nothing about whether a specific exposure worsens symptoms.

The adjacent fuel comparison is a useful check. The “other” cells are blank. If the categories cover all 385 children once, the row totals imply 7, 1 and 3 there, matching the 11 people in Table 2. With that assumption the fuel counts give χ² = 12.891, p = 0.0448, consistent with 12.9 and 0.04. Some expected cells in this second table are small, limiting the approximation.

## What triggered the check

Table 5 reports t = 1.422, p = 0.078. With 383 degrees of freedom this agrees with a one-sided calculation. A two-sided test gives 0.15584. The adjacent t = 1.924 gives a two-sided 0.05510, close to 0.056. Neither row establishes a sex difference at the 5% level under a two-sided test. If the intervals are ordinary symmetric confidence intervals for the printed male minus female differences, their centers must equal those differences. The centers are 0.35975 and −0.45, compared with 0.49 and −0.84 from the means. Rounding to two decimals cannot account for either gap.

Table 4 reports Pearson r = 0.131. With 385 observations the two-sided p-value is 0.01008, agreeing with the number printed. This is a weak association and does not meet the much stricter p < 0.001 in the table footnote. Table 8 reports F statistics of 0.626 and 0.860 with 3 and 381 degrees of freedom. For ordinary one-way analysis of variance the implied η² values are 0.00490 and 0.00673, compared with 0.034 and 0.051 in the paper.

## Can the adjusted results come from one ordinary regression?

A positive correlation can become negative after adjustment. The sign change alone would not be a reporting error. Two checks compare the numbers in Tables 4, 5 and 9, assuming the same children and scores, one unweighted multiple linear regression with an intercept, and the usual meaning of standardized slopes.

1. **Units.** Combining the sex groups in Table 5 gives standard deviations of 3.333–3.343 for environmental scores and 4.309–4.320 for asthma control, allowing for rounding. A raw slope of −0.165 should then have standardized magnitude 0.1269–0.1285, from the raw slope times the predictor SD divided by the outcome SD. The printed value is −0.120.
2. **Explained variation.** With ordinary least-squares standard errors, the age row requires the regression to explain at least 43.6% of outcome variation. The six standardized coefficients and the unadjusted environmental correlation together allow at most 41.4%. This second check does not require the sex-group means. Including the sex comparison tightens the upper bound to 30.1%, or 36.2% even if the environmental correlation has the opposite sign.

### Derivation

For standardized variables let R be the correlation between observed and fitted scores. Ordinary least squares gives R² = Σ βⱼ rⱼ where rⱼ is the correlation between predictor j and the outcome. Each predictor has absolute correlation at most R because the residual is orthogonal to it. After allowing for printing precision, the environmental term is at most −0.1195 × 0.1305. The remaining five slope magnitudes sum to at most 0.6675. Thus R² ≤ 0.6675 R − 0.1195 × 0.1305. The larger root gives the stated upper bound. The optional tighter bound replaces the gender term by its maximum using the binary group counts and mean difference.

For the age row the standard error of the standardized coefficient is at most 0.1155 × 0.2105 / 0.6295, scaling the printed raw standard error by the ratio of standardized to raw coefficient magnitudes. For an ordinary full-rank fit with six slopes its variance equals (1 − R²) / 378 times the variance inflation factor, which is at least one. Rearranging gives the lower bound.

Different samples, transformed scores, unreported coding, robust errors or a table assembly error could invalidate parts of this reconstruction. The model output, variable codebook, analysis counts and stated test directions would resolve these questions. These comparisons do not establish fabrication.

Run `python -B research/replications/wheezing/check.py` from the project root. The [arithmetic](check.py) uses the [distribution functions](../../abstracts/probabilities/distributions.py) and the published aggregates only.
