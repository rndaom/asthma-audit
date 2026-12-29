# Literature search progress

Latest direct search page received 2026-12-28 19:40:12 UTC. The inventory records screening coverage. It does not count fully reviewed studies.

| Search | Distinct identifiers | Initial hits | Repeated rows | Cursor exhausted |
|---|---:|---:|---:|---|
| Direct | 223,698 | 223,698 | 0 | yes |
| Broad | 733,039 | 733,096 | 63 | yes |

The two searches overlap on 223,693 source and identifier pairs. There are **733,044 unique records** across these two inventories. Preprints and journal versions can still describe the same study.

## What the direct search covered

Of 223,698 direct records, 185,293 had abstract text and 10,340 yielded a ratio and interval in the original screen. The inventory includes 12,408 patent records. An indexed record is not necessarily a medical paper.

The archive screen attempted 41,432 records marked open access with a valid PMC identifier. A record can share an archive identifier with another entry. See [version 1 retrieval attempts](research/fulltext/direct/files.csv), [numerical checks](research/fulltext/README.md), [alternate versions](research/recovery/README.md) and [supplement checks](research/supplements/README.md).

Of 27,967 original ratio estimates, 97 in 80 records triggered the numerical check. Notes mention 80 of those record IDs. The [checklist](research/intervals/queue.csv) links each candidate by identifier. A linked note can still describe a false match, a different disease or an unresolved result.

The [second extraction](research/abstracts/markup-recovery/README.md) recovered 4,625 estimates lost during text cleanup. It retained every original comparison and added 21 flags. The revised total is **118 flags in 99 records** across 32,592 estimates. The [additional checks](research/abstracts/markup-recovery/review.csv) are separate from the original checklist.

## Records found only in the broader search

The [abstract and secondary text checks](research/abstracts/pubmed-recheck-overlap/README.md) retained text for **429,125 of 509,346 identifiers**. For 80,221 identifiers these sources supplied no retained text. A full article can still be available. The [PubMed request counts](research/abstracts/pubmed-coverage/README.md) and [earlier records rechecked](research/abstracts/pubmed-recheck/README.md) distinguish missing responses from records without a main abstract.

The [broader full-text screen](research/fulltext/broad/summary.json) counts file requests. The [review ledger](research/fulltext/broad/reviewed.csv) covers batches whose flagged entries were checked against the sources. [Additional file versions](research/fulltext/listed.md) can repeat those entries.

The [search protocol](data/README.md) describes eligibility, rounding and known gaps. Registrations, datasets and notice records have separate denominators. They cannot be added to this count.
