# Full-text checks for records without retained abstract text

The [abstract search](../pubmed-recheck-overlap/README.md) retained text for 429,125 of the 509,346 identifiers found only in the broader search. Among the remaining **80,221 identifiers**, 12,595 already have an XML file parsed in the separate full-text screen. This overlap matters when deciding which sources still need checking.

The 80,221 comprise 54,462 MED, 25,722 PMC, 32 PAT, three ETH, one CBA and one PPR records. The match below uses the archive identifier (PMCID). It does not infer an article match from a shared DOI.

| Stage reached | Distinct identifiers |
|---|---:|
| At least one XML request | 12,938 |
| At least one file parsed | 12,595 |
| At least one table detected | 3,825 |
| At least one numerical comparison | 627 |
| At least one flagged entry | 17 |

These are nested counts. Table counts exclude files skipped as case reports. The cutoffs are the first 225,000 [broader requests](../../fulltext/broad/files.csv) and 30,000 [additional file versions](../../fulltext/listed-broad/files.csv). Later retrievals can change the overlap. Missing text in the selected index fields says little about availability elsewhere. An XML file may contain a short notice or meeting abstract, and parsing a file does not establish that the entire paper has been reviewed.

## Which records have no request yet?

Of the 67,283 identifiers outside these two request lists at the cutoffs, 20,128 have no PMCID in the index. A further 35,755 have a PMCID but no listed file version in the [28 December inventory](../../discovery/pmc/README.md). The remaining **11,400** have at least one listed version. The inventory is a snapshot. A listed file can fail to download, and a file absent from the list may still be available. These categories describe the two full-text screens only. The original 80,221 count stays unchanged.

## What the 17 flagged records represent

The [first-version reviews](../../fulltext/broad/reviewed.csv) and [additional reviews](../../fulltext/listed-broad/adjudications.csv) contain 71 flagged entries for these 17 PMCIDs. The archived decisions include 43 table discrepancies, 16 screening mismatches, four plausible explanations and eight unresolved entries. None was classified as directly about asthma.

Since the 200,000 and 24,000 cutoffs, another 1,304 identifiers have a parsed file and 44 more have a numerical comparison. The 12 additional review entries comprise [eight unresolved regression checks involving coefficient and standard error scales](../../fulltext/broad-review-200000/README.md) in PMC9444892, [one discrepancy](../../fulltext/broad-review-215000/adjudications.csv#L175) in PMC11664321 and [three discrepancies in one aggregate table](../../fulltext/listed-broad/adjudications.csv#L710) in PMC7705438 (LB-0709 through LB-0711).

The 16 screening mismatches in [PMC10273095, version 1](../../fulltext/broad-review-95000/README.md) refer to the same cells as 16 of the discrepancies in [version 2](../../fulltext/listed-broad/README.md#files-4801-to-6000). Both reviews identify a conflict between column headings and values. The first classified the automatic reading as a mismatch. The second counted the printed heading problem. The [version comparison](../../fulltext/version-overlap/README.md) explains why the two sets of entries describe one table.

Run `python3 -B research/abstracts/broad-text-gaps/check.py` from the repository root. The check reconstructs the missing set, verifies its digest, counts each PMCID once per stage and prints the review IDs and stored classifications for every flagged version.

## Shared identifiers in the two searches

Checked 29 December 2026. Among the 80,221 records without retained text, 28 have a nonempty DOI matching an indexed record with text. Twenty matched the direct search and eight matched records found only in the broader search. One matched two records, giving [29 pairs](doi.csv). These are matches in the search inventories. The same DOI need not appear on both PubMed records.

* Three pairs probably describe the same work. For [27447969](https://europepmc.org/article/MED/27447969) and [29435111](https://pubmed.ncbi.nlm.nih.gov/29435111/), the indexed title, author list and journal agree. Only the second record was returned in the retained PubMed responses. The other two pairs agree on title, journal, year and pagination, with a spelling difference in one pair and an issue-number difference in the other.
* [11332798](https://pubmed.ncbi.nlm.nih.gov/11332798/) and [10608374](https://pubmed.ncbi.nlm.nih.gov/10608374/) may be related. The later item is in a supplement. Identical text and republication status remain unverified.
* The remaining 24 records are poor candidates for reusing the matched text. They include [an erratum](https://pubmed.ncbi.nlm.nih.gov/12204882/) and three comments referring to their matches. Seven of the 11 pairs with matching titles after dropping case, punctuation and spacing are distinct records of this kind or have different publication details.

None of the matches supplies text under an additional identifier. The missing count stays at 80,221. Run `python3 -B research/abstracts/broad-text-gaps/doi.py` from the repository root to reproduce the full join using trimmed, lowercased DOIs. The assessments also use titles, bylines, issue details and PubMed links. The join alone cannot verify those judgments.
