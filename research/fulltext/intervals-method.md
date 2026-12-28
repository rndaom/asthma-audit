# Full-text effect estimates and 95% confidence intervals

Call `intervals.scan(root)` on an already parsed, unnamespaced JATS article element. It returns the number of eligible estimate/interval triplets and the list of flags. This counts comparisons, including multiple models, not papers, participants or tests of significance. No table text is retained. The scanner uses only the Python standard library and makes no requests.

## Selection

A table must have one XML table in its wrapper, a leading label column and an explicit effect heading with a 95% CI label. Recognized estimates include odds, hazard and risk ratios, incidence rate ratios, beta coefficients and mean differences including SMD and WMD. Either the estimate contains parenthesized or bracketed limits in its cell or an adjacent 95% CI column contains both limits. The final header row, or the first row without a table head, must map directly to raw cells. A leading category can span rows. Short continuation rows, ambiguous merges, superscripted numbers, scientific notation, mixed values, negative ratio entries and unrecognized formats are skipped. Values use up to six integer and seven fractional digits. Dashes and minus signs are normalized. Explicit negatives can follow a range separator.

The screen omits individual-level indicators in headers, case-series or subject-level captions and numbered patient labels. A heading describing an aggregate effect is required. These are conservative format checks and cannot classify every unusual table. Use aggregate research publications only. No row labels, captions or identifiers are exported.

## Decisions

Numbers are checked as scaled integers. Expand each displayed value by half its last printed unit in each direction. Accept ranges that touch after rounding. At most one flag is emitted per comparison, in this priority order.

- `ci_reversed` means the lower limit still exceeds the upper limit. An author may simply list endpoints in descending order.
- `ci_outside` means the estimate falls entirely below or above the printed interval, allowing for rounding.
- `ci_includes_null` means the null falls well inside the interval despite a reported p of at most 0.02.
- `ci_excludes_null` means the null falls well outside the interval despite a reported p of at least 0.10.

The latter two require one label column, one estimate with interval, one adjacent final P column, a single header row and no competing test signals such as interaction, heterogeneity, multiplicity, trend or subgroup tests. Comparators are respected. For a printed equality the full rounding range must meet the p threshold. The null is 1 for ratios and 0 otherwise. Its minimum distance from the relevant boundary must exceed 10% of the maximum rounded interval width. These thresholds deliberately withhold close calls. The p comparison assumes a corresponding two-sided test from the same model. Differently constructed intervals, transformations, adjusted tests or mismatched columns may explain a flag. A flag is not a finding of misconduct.

## Reproduction

Run `python -B -m unittest test_intervals` in this directory. Eight synthetic tests cover signed values, reversed limits, rounding boundaries, comparator direction, competing tests, private or malformed rows, split columns and multiple regression headings. As a public aggregate check, [BMJ Open, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC12911690/) gives −3.28 (−0.37 to 6.94) on the asthma row. The XML check places this at table 5, row 11, column 4. The two model columns prevent testing the p-value automatically.

Indices are one-based in document order among table wrappers, raw table rows including headers, and cells within that row. The column points to the estimate. The numeric list gives estimate, first endpoint and second endpoint. For a significance flag, a fourth number gives the printed p boundary, with `equal`, `lt`, `le`, `gt` or `ge` recording the comparator.
