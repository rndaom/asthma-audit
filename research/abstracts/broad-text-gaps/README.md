# Full-text checks for records without retained abstract text

The [abstract search](../pubmed-recheck-overlap/README.md) retained text for 429,125 of the 509,346 identifiers found only in the broader search. Among the remaining **80,221 identifiers**, 9,921 already have an XML file parsed in the separate full-text screen. This overlap matters when deciding which sources still need checking.

The 80,221 comprise 54,462 MED, 25,722 PMC, 32 PAT, three ETH, one CBA and one PPR records. The match below uses the archive identifier (PMCID). It does not infer an article match from a shared DOI.

| Stage reached | Distinct identifiers |
|---|---:|
| At least one XML request | 10,213 |
| At least one file parsed | 9,921 |
| At least one table detected | 3,002 |
| At least one numerical comparison | 524 |
| At least one flagged entry | 12 |

These are nested counts. The cutoffs are the first 175,000 [broader requests](../../fulltext/broad/files.csv) and 15,600 [additional file versions](../../fulltext/listed-broad/files.csv). Later retrievals can change the overlap. Missing text in the selected index fields says little about availability elsewhere. An XML file may contain a short notice or meeting abstract, and parsing a file does not establish that the entire paper has been reviewed.

## What the 12 flagged records represent

The [first-version reviews](../../fulltext/broad/reviewed.csv) and [additional reviews](../../fulltext/listed-broad/adjudications.csv) contain 55 flagged entries for these 12 PMCIDs. The archived decisions include 35 table discrepancies, 16 screening mismatches and four plausible explanations. None was classified as directly about asthma.

The 16 screening mismatches in [PMC10273095, version 1](../../fulltext/broad-review-95000/README.md) refer to the same cells as 16 of the discrepancies in [version 2](../../fulltext/listed-broad/README.md#files-4801-to-6000). Both reviews identify a conflict between column headings and values. The first classified the automatic reading as a mismatch. The second counted the printed heading problem. The two sets of entries describe one table.

Run `python3 -B research/abstracts/broad-text-gaps/check.py` from the repository root. The check reconstructs the missing set, verifies its digest, counts each PMCID once per stage and prints the review IDs and stored classifications for every flagged version.
