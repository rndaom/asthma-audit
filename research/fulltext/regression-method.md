# Regression table arithmetic

Run `python -B test_regression.py` in this directory. The standard-library tests use synthetic JATS and, when present, the cached [PMC11937007](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937007/) article. The scanner makes no network requests.

`scan(root)` accepts an unnamespaced article element. The count is the number of table row and heading combinations with at least one evaluable comparison. A row with three named outcomes can contribute three checks. One combination can produce multiple flags. Tables use the document order of `.//table-wrap`. Rows count all descendant `tr` elements of the single table, including headings. Columns count raw cells in the body row. All positions start at one. The flagged column contains the comparison target.

## Comparisons

All decimal displays imply independent nearest-rounding intervals extending half a unit in the last reported place. An SE interval must remain positive. The following rules return only numeric evidence and locators.

| Rule | Numeric fields | Check |
|---|---|---|
| `beta_exp` | coefficient, SE, ratio | The log of the displayed OR, HR or Exp(B) interval must overlap the coefficient interval for the same contrast. Confidence limits accompanying the point estimate do not enter this calculation. |
| `beta_stat` | coefficient, SE, statistic | A signed z or t statistic for a zero null should overlap the possible coefficient divided by SE. |
| `beta_wald_p` | coefficient, SE, printed p, smallest possible p, largest possible p | Under a two-sided normal Wald test, use erfc of the absolute statistic divided by √2. Require more than a twofold separation between the closest bounds of the p intervals and a numerical margin of 10⁻¹². |

A normal Wald comparison requires a logistic or Cox cue, a matched ratio, a Wald column or an explicit z statistic. An explicit t column disables the normal calculation. A linear regression without a z or Wald cue only permits a signed statistic comparison. A printed p of zero can represent rounding. Thresholds, scientific notation and annotated cells are skipped where the strict numeric grammar rejects them.

## Scope and interpretation

The scanner matches identical heading prefixes with separate coefficient and SE columns or a combined coefficient (SE) or coefficient ± SE cell. It expands up to three header rows with at most 100 columns. It skips ambiguous duplicate fields, nested or multiple tables, spanned body rows and many alternative methods signaled in captions, headers or footnotes. Examples include standardized effects, likelihood-ratio tests, trend tests and adjusted probabilities. Plain β can still denote a standardized quantity. Text outside the table may document alternative tests, differing covariate sets, scaling or reference groups. Unsupported layouts and missing values reduce coverage. A flag prompts review of these assumptions and cannot establish misconduct.

In [Table 2 of the example](https://pmc.ncbi.nlm.nih.gov/articles/PMC11937007/#tab2), six combinations yield four conditional flags in raw row 3. The printed asthma coefficient 0.62 and SE 0.14 imply a two-sided normal p between about 0.00000366 and 0.00002222 after rounding, compared with 0.002 printed. The other two p flags are for COPD and chronic bronchitis. The latter also pairs 0.65 with OR 1.75, which falls outside the possible exponentiated interval. These four flags originate in one row of a single paper.
