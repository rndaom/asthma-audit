# Full-text checks for records without retained abstract text

The [abstract search](../pubmed-recheck-overlap/README.md) retained text for 429,125 of the 509,346 identifiers found only in the broader search. Among the remaining **80,221 identifiers**, 11,291 already have an XML file parsed in the separate full-text screen. This overlap matters when deciding which sources still need checking.

The 80,221 comprise 54,462 MED, 25,722 PMC, 32 PAT, three ETH, one CBA and one PPR records. The match below uses the archive identifier (PMCID). It does not infer an article match from a shared DOI.

| Stage reached | Distinct identifiers |
|---|---:|
| At least one XML request | 11,607 |
| At least one file parsed | 11,291 |
| At least one table detected | 3,459 |
| At least one numerical comparison | 583 |
| At least one flagged entry | 14 |

These are nested counts. The cutoffs are the first 200,000 [broader requests](../../fulltext/broad/files.csv) and 24,000 [additional file versions](../../fulltext/listed-broad/files.csv). Later retrievals can change the overlap. Missing text in the selected index fields says little about availability elsewhere. An XML file may contain a short notice or meeting abstract, and parsing a file does not establish that the entire paper has been reviewed.

## What the 14 flagged records represent

The [first-version reviews](../../fulltext/broad/reviewed.csv) and [additional reviews](../../fulltext/listed-broad/adjudications.csv) contain 59 flagged entries for these 14 PMCIDs. The archived decisions include 39 table discrepancies, 16 screening mismatches and four plausible explanations. None was classified as directly about asthma.

Compared with the earlier cutoffs of 175,000 and 15,600 files, another 1,370 identifiers have a parsed file. The four additional flags come from [three regression entries](../../fulltext/broad-review-185000/adjudications.csv) in PMC10426833 and [one percentage](../../fulltext/broad-review-195000/adjudications.csv) in PMC7502613. The 80,221 count concerns the abstract inventories and stays unchanged.

The 16 screening mismatches in [PMC10273095, version 1](../../fulltext/broad-review-95000/README.md) refer to the same cells as 16 of the discrepancies in [version 2](../../fulltext/listed-broad/README.md#files-4801-to-6000). Both reviews identify a conflict between column headings and values. The first classified the automatic reading as a mismatch. The second counted the printed heading problem. The two sets of entries describe one table.

Run `python3 -B research/abstracts/broad-text-gaps/check.py` from the repository root. The check reconstructs the missing set, verifies its digest, counts each PMCID once per stage and prints the review IDs and stored classifications for every flagged version.

## Shared identifiers in the two searches

Checked 29 December 2026. Among the 80,221 records without retained text, 28 have a nonempty DOI matching an indexed record with text. Twenty matched the direct search and eight matched records found only in the broader search. One matched two records, giving [29 pairs](doi.csv). These are matches in the search inventories. The same DOI need not appear on both PubMed records.

* Three pairs probably describe the same work. For [27447969](https://europepmc.org/article/MED/27447969) and [29435111](https://pubmed.ncbi.nlm.nih.gov/29435111/), the indexed title, author list and journal agree. Only the second record was returned in the retained PubMed responses. The other two pairs agree on title, journal, year and pagination, with a spelling difference in one pair and an issue-number difference in the other.
* [11332798](https://pubmed.ncbi.nlm.nih.gov/11332798/) and [10608374](https://pubmed.ncbi.nlm.nih.gov/10608374/) may be related. The later item is in a supplement. Identical text and republication status remain unverified.
* The remaining 24 records are poor candidates for reusing the matched text. They include [an erratum](https://pubmed.ncbi.nlm.nih.gov/12204882/) and three comments referring to their matches. Seven of the 11 pairs with matching titles after dropping case, punctuation and spacing are distinct records of this kind or have different publication details.

None of the matches supplies text under an additional identifier. The missing count stays at 80,221. Run `python3 -B research/abstracts/broad-text-gaps/doi.py` from the repository root to reproduce the full join using trimmed, lowercased DOIs. The assessments also use titles, bylines, issue details and PubMed links. The join alone cannot verify those judgments.
