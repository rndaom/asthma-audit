# Numerical checks in open article tables

[Direct file inventory](direct/files.csv) · [Comparisons needing review](direct/candidates.csv) · [Coverage and limits](direct/summary.json)

An identifier in the inventory means a retrieval was attempted. A readable article can have no comparable table, even when it has tables. A candidate is an arithmetic or formatting question. It is not evidence of intent. The number of candidate lines counts tests, so several lines can refer to one cell. Reading the text and checking the table layout is essential before interpreting them.

## Inclusion and access

For each fixed index segment the initial pass takes unique valid PMC identifiers with a Europe PMC open-access flag of Y, in search order. Direct records take priority over broad ones. It requests version 1 from the [public PMC Cloud collection](https://pmc.ncbi.nlm.nih.gov/tools/cloud/) and verifies the article identifier in each response. The [version inventory](../discovery/pmc/README.md) identifies records for which another version needs consideration. A missing file does not establish a paywall. A later version number alone does not establish which version is current.

The files table preserves each response date, article hash for readable responses, status, retrieval attempts and per-method comparison counts. A blank method field means that method did not run or failed. A zero means the method ran and found no eligible comparison. The parser skips case reports identified by title or article type, files larger than 12 MB, documents with more than 50,000 table rows, mismatched identifiers, unsupported layouts and non-article responses. Per-method errors remain visible. The mention fields locate a text match for the start of the word asthma. A reference-list match alone says nothing about the measured outcomes. A body match can include tables, and matching a table does not establish that a flagged cell concerns asthma.

## Tests and interpretation

- [Counts and percentages](counts-method.md) include explicit fractions and selected mutually exclusive groups.
- [Intervals](intervals-method.md) compare printed estimates, interval limits and selected probability statements.
- [Regression](regression-method.md) checks coefficients against ratios, test statistics and normal approximations.
- [Ranges and paired variation](scales-method.md) tests probability and correlation limits and unusually small variability in changes.
- The [two-sided t check](../../scripts/tables.py) gives the lowest possible normal-limit probability after rounding the statistic away from zero. A two-sided Student t probability at finite degrees of freedom cannot be lower. One-sided tests, other statistics, corrections and alignment errors need separate review. The values are t, p and the lower bound. Across or down indicates where p follows t.

Positions count from one in the XML. The individual methods describe merged cells and exclusions. Printed numbers are retained for interpreting the tests, without article text, patient records or identifying variables. Some rules use the displayed precision during comparison even though the numeric export drops trailing zeros. Retrieve the same XML version and verify its hash to inspect exact formatting. Overlapping results with the [first t screen](../../data/tables/checks.csv) must not be counted twice.

## Reproduction

From the project root, run `python -B -m unittest discover -s research/fulltext`. Use `python -B research/fulltext/collect.py direct --limit 2500` for the first 2,500 documents on a fresh checkout. The limit counts new requests, so omit it to finish or resume. Then run `python -B research/fulltext/export.py direct --upto 2500` for the corresponding snapshot. Omit the export cutoff to include all completed entries. To extend to the broad index, substitute `broad --last 0375` for `direct` in both commands, using the final fully indexed segment available.

The local line-oriented files retain results and checksums only. A lock prevents two collectors appending together. An incomplete final line stops a restart for review. The export verifies identifier order, method coverage, t-test calculations and flag structure. Live versions and availability can change. No error rate for the wider literature can be inferred from these checks.
