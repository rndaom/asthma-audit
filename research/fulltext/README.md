# Numerical checks in open article tables

[Direct file inventory](direct/files.csv) · [Comparisons needing review](direct/candidates.csv) · [Coverage and limits](direct/summary.json) · [Additional PMC versions](listed.md)

An identifier in the inventory means a retrieval was attempted. A readable article can have no comparable table, even when it has tables. A candidate is an arithmetic or formatting question. It is not evidence of intent. The number of candidate lines counts tests, so several lines can refer to one cell. Reading the text and checking the table layout is essential before interpreting them.

## Inclusion and access

For each fixed index segment the initial pass takes unique valid PMC identifiers with a Europe PMC open-access flag of Y, in search order. Direct records take priority over broad ones. It requests version 1 from the [public PMC Cloud collection](https://pmc.ncbi.nlm.nih.gov/tools/cloud/) and verifies the article identifier in each response. The [version inventory](../discovery/pmc/README.md) identifies records for which another version needs consideration. A missing file does not establish a paywall. A later version number alone does not establish which version is current.

The files table preserves each response date, article hash for readable responses, status, retrieval attempts and per-method comparison counts. A blank method field means that method did not run or failed. A zero means the method ran and found no eligible comparison. The parser skips case reports identified by title or article type, files larger than 12 MB, documents with more than 50,000 table rows, mismatched identifiers, unsupported layouts and non-article responses. Per-method errors remain visible. The mention fields locate a text match for the start of the word asthma. A reference-list match alone says nothing about the measured outcomes. A body match can include tables, and matching a table does not establish that a flagged cell concerns asthma.

## Tests and interpretation

- [Repeated table numbers](repeated/README.md) compare normalized values across articles and distinguish corrections, co-publications and cited earlier tables.
- [Counts and percentages](counts-method.md) include explicit fractions and selected mutually exclusive groups.
- [Intervals](intervals-method.md) compare printed estimates, interval limits and selected probability statements.
- [Regression](regression-method.md) checks coefficients against ratios, test statistics and normal approximations.
- [Ranges and paired variation](scales-method.md) tests probability and correlation limits and unusually small variability in changes.
- The [two-sided t check](../../scripts/tables.py) gives the lowest possible normal-limit probability after rounding the statistic away from zero. A two-sided Student t probability at finite degrees of freedom cannot be lower. One-sided tests, other statistics, corrections and alignment errors need separate review. The values are t, p and the lower bound. Across or down indicates where p follows t.

Positions count from one in the XML. The individual methods describe merged cells and exclusions. Printed numbers are retained for interpreting the tests, without article text, patient records or identifying variables. Some rules use the displayed precision during comparison even though the numeric export drops trailing zeros. Retrieve the same XML version and verify its hash to inspect exact formatting. Overlapping results with the [first t screen](../../data/tables/checks.csv) must not be counted twice.

The [Nagasaki study follow-up](../replications/dust-visit-check/README.md) resolves the direct screen’s failed t-column check and examines 176 estimates under multirow headings. These additional checks are separate from the frozen screen totals.

### Rechecking interrupted table scans

Three version 1 XML files used `colspan="NaN"` in empty formatting cells. The original reader stopped the t and p check for the entire article when it encountered an invalid width. For example, the affected cells in [PMC4884898, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC4884898/) are the third and fourth cells in the second header row.

The [table reader](../../scripts/tables.py) now skips a possible heading with an invalid width and preserves other readable rows. It never assigns a width to the malformed cell. A fourth file, [PMC6679631](https://pmc.ncbi.nlm.nih.gov/articles/PMC6679631/), has an empty `colspan` in the first cell of the title row of Table 1. None of its three tables has a t or p heading. On 29 December 2026 we verified all four files against their original SHA-256 digests, inspected their tables and found no eligible t and p pairs. The original failure entries remain in the inventories.

| Version 1 article | Inventory and one-based position | Tables | Eligible pairs | Flags |
|---|---|---:|---:|---:|
| [PMC5083323](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/) | [Direct](direct/files.csv) 32,019 | 4 | 0 | 0 |
| [PMC6614076](https://pmc.ncbi.nlm.nih.gov/articles/PMC6614076/) | [Broad](broad/files.csv) 137,914 | 4 | 0 | 0 |
| [PMC4884898](https://pmc.ncbi.nlm.nih.gov/articles/PMC4884898/) | [Broad](broad/files.csv) 164,131 | 2 | 0 | 0 |
| [PMC6679631](https://pmc.ncbi.nlm.nih.gov/articles/PMC6679631/) | [Broad](broad/files.csv) 207,420 | 3 | 0 | 0 |

To repeat the follow-up, run `python3 -B scripts/tables.py PATH_TO_XML` on each saved version. The command prints the last three columns of this table.

## Reproduction

From the project root, run `python -B -m unittest discover -s research/fulltext`. Use `python -B research/fulltext/collect.py direct --limit 2500` for the first 2,500 documents on a fresh checkout. The limit counts new requests, so omit it to finish or resume. Then run `python -B research/fulltext/export.py direct --upto 2500` for the corresponding snapshot. Omit the export cutoff to include all completed entries. To extend to the broad index, substitute `broad --last 0725` for `direct` in both commands, using the final fully indexed segment available.

The local line-oriented files retain results and checksums only. A lock prevents two collectors appending together. An incomplete final line stops a restart for review. The export verifies identifier order, method coverage, t-test calculations and flag structure. Live versions and availability can change. No error rate for the wider literature can be inferred from these checks.

## Source reviews

[Reviewed batches](direct/reviewed.csv) lists the exact file ranges, articles with flags, adjudications and distinct articles with at least one discrepancy. Each folder links a group of checks to the corresponding XML location, values and source hash in its `adjudications.csv`. Run `python -B research/fulltext/review_summary.py direct` to verify those links and reproduce the ledger. Add `--through 22500` to rebuild the first nine batches from their folders.

The first direct search produced 41,432 eligible version 1 paths. Of these, 40,293 files were parsed, 1,023 case reports were skipped and 116 paths returned HTTP 404. Only 6,938 documents yielded one or more numerical comparisons. Of 1,093 flags in 399 articles, 554 were classified as numerical or table discrepancies, 231 had plausible explanations, 268 came from software misreading the tables and 40 remained unresolved in the initial review. The discrepancies occurred in 303 articles, of which 187 directly concerned asthma. The [paper index](../replications/direct-index/README.md) links follow-ups and separates possible changes to a conclusion from minor display defects. These counts describe screening results and cannot establish intent.

The [broad review ledger](broad/reviewed.csv) records completed ranges independently of [files retrieved](broad/files.csv). Many of those papers mention asthma in passing.

## Overlap with the earlier t screen

The [earlier file list](../../data/tables/checks.csv) covers the first two direct segments, 0000 and 0025. Its 23,720 identifiers are a subset of the 41,432 above. The two screens differ in their handling of case reports. The earlier pass read 762 of these that the main screen skipped. None yielded a t and p pair.

Every one of the [1,092 earlier pairs](../../data/tables/pairs.csv), including all 68 flags, recurs in the [complete direct list](direct/pairs.csv). The remaining 17,712 files contributed another 416 pairs and 21 flags. The combined figures are 1,508 pairs from 172 articles and 89 flags. All 89 are already in the 1,093 flags above. These lists include only pairs the software could read.

Three version 1 files had different SHA-256 values in the two retrievals (PMC13658142, PMC9813361, PMC9818172). Table counts agreed and none contributed a pair. The digests establish a difference in file bytes. They cannot establish what text changed or why.

Run `python -B research/fulltext/pair_overlap.py` offline to recalculate the bounds from both lists, compare the shared observations and match the flags to the candidate locations and values. Add `--rebuild` only with the complete local direct collection to regenerate the direct pair list.

The article type field records the XML tag when collected. The first 5,769 direct files predate this field. A blank means the tag is unknown. The checks for case reports ran throughout. Before resuming, the collector checks the saved sequence against the requested inventory.
