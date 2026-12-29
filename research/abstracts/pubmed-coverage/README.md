# PubMed records beyond the earlier abstract searches

Of 509,346 records found only by the original broad search, 471,310 had a MED identifier. The [first numerical comparison](../broad-number-overlap/README.md) covered 11,720 of those. The [94 Europe PMC pages](../broad-coverage/README.md) accounted for another 86,792 distinct identifiers beyond that selection. We queued the remaining **372,798 PMIDs** in index order. This selection excludes earlier identifiers even if the earlier record had no abstract.

## Coverage on 29 December 2026

All **2,072 batches** together requested 372,798 PMIDs. PubMed returned 372,793 records. Of those, 323,863 contained an article abstract, 87 contained a book abstract and 48,843 had no text in those fields. The [numerical comparison](../pubmed-overlap/README.md) uses article abstracts only and records its own cutoff. For example, the first 120 batches contained one [book abstract](https://pubmed.ncbi.nlm.nih.gov/35901227/).

PubMed omitted [5 requested identifiers](not_returned.csv) from these batches. These are missing responses, with no cause assigned. The queue is exhausted. Across the three selections, every original broad-only MED identifier was included in at least one request. Records without a MED identifier need a separate source.

The [links](links.csv) cover 5,452 returned records with a selected PubMed relation. They include 5,512 correction links, 56 expression-of-concern links and 25 retraction or replacement links. These counts include both directions. The same event can occur in multiple records and some records are also in earlier notice reviews. They do not count new findings or establish the current status of a paper.

## Reading the files

- [Page receipts](pages.csv) use zero-based batch numbers and offsets. Each row covers up to 180 consecutive PMIDs. The identifier digest uses ASCII digits and a newline after each PMID. The XML digest covers the decompressed response bytes. The text digest includes each returned identifier in request order, one tab, its normalized abstract and one newline, in UTF-8. An empty abstract still contributes a line.
- The article field is `MedlineCitation/Article/Abstract/AbstractText`. The book field is `BookDocument/Abstract/AbstractText`. We retain descendant text, join sections with spaces and collapse whitespace. Section labels in attributes, alternative abstracts and full articles are outside this count.
- Missing positions are one-based across the queue. Links use the ordered triple of source PMID, `CommentsCorrections` relation type and related PMID. For example, `ErratumIn` points from the paper to the correction, and `ErratumFor` points back. Where no target PMID is supplied (1,171 distinct triples), multiple citations of the same type in one record can collapse into one row. The [expanded ledger](../pubmed-unkeyed/README.md) preserves all 1,200 references behind these 1,171 rows.
- [Summary counts](summary.json) include a digest of the complete queue and separate link types. The input sets use the original search keys. A MED identifier can represent another version of material catalogued elsewhere.

## Reproduction

From the repository root, run `python3 -B research/abstracts/pubmed-coverage/inventory.py` to reconstruct the queue and check the public receipts, gaps, links and totals. This checks internal consistency. Rechecking the content hashes requires the original responses.

For a private replay, set `PUBMED` to a local folder for requests and `OUT` to a separate directory for derived files. Keep both outside the published report. Each batch uses a five-digit file name with suffixes `.xml.gz` and `.xml.meta`. The command reads only existing files.

```sh
python3 -B research/abstracts/pubmed-coverage/inventory.py --pages 2072 --cache "$PUBMED/xml" --out "$OUT"
```

To obtain missing responses from [NCBI EFetch](https://www.ncbi.nlm.nih.gov/books/NBK25499/#chapter4.EFetch), supply a contact address in `NCBI_EMAIL` and add `--fetch`. Observe [NCBI usage and copyright policies](https://www.ncbi.nlm.nih.gov/home/about/policies/). The optional download uses one process, a pause of at least 1.9 seconds between requests and the off-peak window. It saves the full request order as `requested.txt` in the parent of the cache directory and stops on a failed request. A fresh response can differ as records and indexing change. The repository contains no retrieved abstract text from this step.
