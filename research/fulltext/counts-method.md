# Aggregate count consistency

Run `python -B -m unittest test_aggregate_counts` from this directory. The offline scanner accepts a parsed, unnamespaced JATS article. It returns a count of checked cells and flags. Each flag gives the table-wrap number, raw tr position including headers and raw cell position within the row, all one-based. The numbers are [count, denominator, printed percentage]. It emits no source labels or case records.

## Eligibility

- **fraction_percent** compares an explicit integer numerator and positive denominator printed together with a parenthesized percentage. It requires a percent sign in that cell or a count-percent marker in the row label, aligned column heading, caption or table footnote. A complex layout disables reliance on column headings. A locally stated denominator takes priority over group size.
- **partition_percent** uses group sizes only with one rectangular header row, no spanning cells anywhere and at least two columns headed by a single n = value greater than one. Each group must contain count-percent pairs in the same uninterrupted block of 2–30 rows, sum exactly to its own header and have at least one nonzero, non-total count with a compatible percentage. A row consistent with percentages across groups disqualifies the block. The test skips tables with detected eligibility, missingness, denominator changes or potentially ambiguous continuous measures in headings, captions, footnotes or first-column labels. It does not search for convenient subsets of rows.

Both rules omit nested or multiple tables, obvious case layouts and detected weighting, adjustment, imputation or row percentages. They require a textual first-column label and a single data value per tested cell. Only simple formatting markup, integer counts up to twelve digits and percentages with at most five decimal places are supported. Slashes in ratios, punctuation conventions, unmarked footnotes, or eligibility information elsewhere in an article can still confound recognition.

## Comparison

Integer arithmetic compares the exact percentage to the displayed precision. The test accepts rounding in either direction at a tie and truncation toward zero. For example, 2/3 is compatible with both 66.6% and 66.7%. It flags counts exceeding their denominators, percentages over 100 or discrepancies beyond the rounding allowance. Zero denominators, inequalities and unrecognized cells are skipped.

The checks cover only recognizable aggregate displays. An inferred partition can occur by coincidence, especially with overlapping categories. Review the rendered table, footnotes, methods, and any corrections before interpreting a signal. A skipped or internally consistent table gives no assurance about its underlying data.

The synthetic tests cover rounding, invalid cells, scoped percent markers, incomplete blocks, eligibility, spanned layouts, raw coordinates and exclusions. Three cached open articles (PMC3320558, PMC12927119, PMC10698450) supplied a parsing smoke check only. None yielded an eligible comparison in that check.
