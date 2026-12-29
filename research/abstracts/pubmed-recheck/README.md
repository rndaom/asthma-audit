# PubMed recheck of 6,192 earlier records without text

PubMed supplied **322 additional article abstracts** on 29 December 2026. It returned 6,191 of the 6,192 requested records. Of these, 5,869 lacked a main abstract. The remaining [PMID 39757161](https://pubmed.ncbi.nlm.nih.gov/39757161/) was absent from the response. Its availability elsewhere is a separate question.

[Page receipts](pages.csv) · [Link inventory](links.csv) · [Missing response](not_returned.csv) · [Totals](summary.json)

## Why these records were missing

The [main PubMed search](../pubmed-coverage/README.md) excluded every identifier in the earlier selections. Some of those records had supplied no text. We took the MED identifiers from the three earlier sets of pages ([0–24](../broad-extra-overlap/coverage.csv), [25–89](../broad-extra-90000/added.csv), [90–93](../broad-extra-94000/coverage.csv)) and excluded any with text anywhere in those sets or in the [first broad selection](../broad-number-overlap/streams.csv). We kept only records from the original broad search outside the direct search, in broad index order. These 35 batches are disjoint from the 2,072 earlier PubMed batches.

The 322 main abstracts bring the [earlier count of records with text](../nonmed-coverage/README.md) from 428,699 to 429,021 of 509,346. This intermediate total excludes additional secondary fields in the 35 batches. The text flag records field availability. It does not indicate that a record provides numerical results, concerns asthma directly or represents an independent study.

## What one link can mean

The archive contains 217 ErratumFor, 41 ErratumIn, five RetractionOf and three ExpressionOfConcernFor entries. The link inventory uses the earlier definition of a distinct link, the combination of source PMID, relationship type and partner PMID when supplied. This gives 168 distinct combinations, including 119 ErratumFor. The difference of 98 arises in a single notice.

[PMID 42561158](https://pubmed.ncbi.nlm.nih.gov/42561158/) lists **99 different DOI targets** without partner PMIDs. They yield one row in the PMID inventory. The [target ledger](abstract_targets.csv) retains all 99 in PubMed order. The DOI set matches the [correction text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13446576/), including suffixes .071 and .100 where the PDFs were missing. The remaining 97 PDFs had displayed the next abstract. The notice says the publisher corrected the PDFs. This describes a display problem and does not establish a change to any numerical result.

## Reproduction

Run `python3 -B research/abstracts/pubmed-recheck/recheck.py` in the repository root to reconstruct the queue, verify page membership, count the link combinations and check the target ledger. Add `--cache DIRECTORY` with the original private response files to verify the compressed and decompressed hashes, replay the four inventory files byte for byte and compare the 99 targets with the XML. The replay uses the [same field rules and file format](../pubmed-coverage/inventory.py) as the main PubMed search.

For a separate snapshot, set the contact address in `NCBI_EMAIL` and add `--fetch --cache NEW_DIRECTORY --out NEW_INVENTORY_DIRECTORY`. The [NCBI usage guidelines](https://www.ncbi.nlm.nih.gov/books/NBK25497/) apply. Keep XML and abstracts private. Fresh retrieval writes the four standard inventory files. The separate target ledger documents the original notice and is not regenerated from a later search. Link and text fields can change.
