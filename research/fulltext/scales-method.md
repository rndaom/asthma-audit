# Table checks for probabilities, correlations and paired variability

`scales.scan(root)` accepts a parsed JATS article. It makes no network or file requests. The count is the number of eligible numeric probability or correlation cells plus eligible paired-change triples, including those with no flag. Counts are checks, not studies or patients. Table numbers count all `table-wrap` elements in document order. Row numbers include headings and empty rows. Columns count raw `th` and `td` cells in the row without expanding spans. All coordinates start at one. Outputs contain coordinates, a rule name and numeric values only.

## Range checks

- `p_range` identifies a reported probability below zero or above one. Zero and one are allowed at printed precision.
- `correlation_range` identifies a reported correlation outside [−1, 1]. A short symbol such as r requires a nearby correlation or relationship cue. A labeled correlation coefficient can stand alone.

The screen recognizes a single equality per cell or decimal values in explicitly labeled rows or simple first-row columns. A bare P header requires nearby statistical context. It ignores inequalities, percentages, scientific notation, embedded uncertainty, superscript or stacked entries, and integers without an inline equality. It skips nested or multiple tables within one wrapper and some headings suggesting individual records. It assumes unnamespaced JATS. Complex headers, missing cells and merged rows may shift a label. Check the rendered page, units, and methods for scaled statistics, test statistics labeled as coefficients, probability thresholds, and typographical signs. These are review candidates only.

## Paired-change pattern

`paired_sd_pattern` requires a mean ± SD heading and an ordered baseline, follow-up and change header near the top. The second through fourth body cells must contain three mean ± SD summaries, with positive SDs printed to at least two decimal places. The mean change must agree with follow-up minus baseline within the sum of half the last printed units. Output numbers are baseline SD, follow-up SD and change SD, in that order.

For the same observations at both visits, the variance of follow-up minus baseline is (x − y)² + 2xy(1 − r), where x and y are the marginal SDs and r is the within-person correlation between visits. The printed change SD z must match |x − y| within the three rounding tolerances. Taking x and y at their lower rounding limits for the product, the smallest possible absolute difference and the largest possible z yields a conservative lower bound on r. The screen requires that bound to reach 0.995 and at least three distinct matching SD triples in the table. This threshold is a screening choice. A match can occur with genuine near-perfect correlation. The code does not establish paired denominators, weighting, transformations, imputation or the computation used. Confirm those conditions and check independent arithmetic before drawing conclusions.

## Validation

Run `python -B test_scales.py` from this directory. Two public aggregate XML spot checks also recovered the expected locations.

- [PMC11589639](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589639/) produced 12 range checks and six correlation flags across Tables 1–3.
- [PMC12296371](https://pmc.ncbi.nlm.nih.gov/articles/PMC12296371/) produced five change checks in Table 1 and three matches at raw rows 4, 5 and 7. [The case review](../abstracts/probabilities/40726673.md) documents additional checks on denominators and possible scores.

These targeted checks do not estimate accuracy in a wider collection.
