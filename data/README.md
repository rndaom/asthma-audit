# Search inventory

Run from the repository root using Python 3.10 or newer on Linux. The [Europe PMC REST service](https://europepmc.org/RestfulWebService) provides these searches. The first index date cutoff is inclusive. Publication year alone would miss advance publication records. Each page is cached locally with its exact query, cursor, retrieval time, next cursor, count and reported total. Repeating an interrupted search resumes at the next unprocessed cursor. Start in a fresh checkout to take a new snapshot.

| Command | Scope | Initial count |
|---|---|---:|
| `python scripts/inventory.py broad` | asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma* | 733,096 |
| `python scripts/inventory.py direct` | TITLE_ABS:asthma* | 223,698 |
| `python scripts/inventory.py links` | broad search with ABSTRACT:NCT* OR TITLE:NCT* | 10,547 |

These sets overlap. A record can be a preprint, article, correction, conference item, review or incidental mention. Even the direct search can find incidental mentions. The broad query can match terms outside titles and abstracts. Publication counts and independent study counts require additional reconciliation. Search indexes are live and can change during retrieval.

## Trial identifiers

The links search returned 10,547 distinct source and ID combinations through the final empty page. Run `python scripts/link_trials.py` after it finishes. [nct-links.csv](nct-links.csv) contains 11,607 unique record, field and identifier mentions in 10,321 records, comprising 8,468 codes. The parser requires NCT and eight digits, allowing separators. Other strings matching the prefix and split or malformed IDs can account for unmatched records. There is no full-text search in this check.

Of the codes, 1,103 matched the initial 5,347 ClinicalTrials.gov asthma condition records. These appeared in 1,569 distinct literature records across 1,845 field mentions. A match alone cannot establish that a paper reports the trial results. Protocols, reviews, multiple publications and other conditions all need separate checks. A missing match cannot establish nonpublication.

## Screening and checks

Run `python scripts/test_screen.py`, `python scripts/screen.py direct broad` and `python scripts/check_inventory.py` in order. The screen groups up to 25 pages per CSV. Its summary reports actual unique source and identifier pairs. Repeats retain the first occurrence and carry a separate page reference. A completed cursor still needs a count comparison and a reconciliation against independent searches. Rebuild in a clean work area when changing extraction rules. Files for an unfinished group can change as more records arrive.

- [Broad coverage](broad/summary.json) tracks title, notice and access metadata only. The broad feed lacks abstracts. Its other category includes unclassified mentions.
- [Direct coverage](direct/summary.json) includes abstract availability and a narrow numerical screen. Each entry is linkable at `https://europepmc.org/article/SOURCE/ID`. Match indicates where the string asthma occurred, including the beginning of asthmatic. A flag in the notice column means a potential correction or withdrawal term in title or publication type. It needs review.
- The ratio files record the order of estimates extracted from each abstract. Selected positive ratio measures followed by a 95% confidence interval are tested for reversed limits or point estimates outside their intervals. Each printed number is allowed half a unit in its final decimal place. Commas or spaces can group thousands in the upper limit. The parser misses other layouts, negative values, non-English labels and tables. A flag can reflect formatting, interval methodology, indexing, a different population or a reporting error. It also may concern a different disease. Compare with the source and corrections before drawing conclusions.
- Access fields reflect metadata supplied by the index. A blank or negative access field does not establish a paywall. No flag does not indicate validity. Manual adjudications appear separately in [intervals](../research/intervals).

## Full-text tables

The [earlier table screen](tables/checks.csv) covers the first two direct segments only. The [complete direct screen](../research/fulltext/README.md) covers all nine segments, including those two. Its [pair list](../research/fulltext/direct/pairs.csv) includes all pairs from the earlier screen. Run `python -B research/fulltext/pair_overlap.py` offline to check this overlap without a second download.

Both screens request version 1 XML for direct records with a positive open-access flag and a PMC identifier, using [PMC cloud data](https://pmc.ncbi.nlm.nih.gov/tools/cloud/). The [additional version inventory](../research/fulltext/listed.md) also covers listed manuscripts without this flag. The earlier screen retains counts, hashes and numeric pairs. The legacy commands `python scripts/tables.py work` and `python scripts/tables.py export` process all index segments available locally. Running them on the full index would expand the historical snapshot.

The archive URL is `https://pmc-oa-opendata.s3.amazonaws.com/PMCID.1/PMCID.1.xml`. The checks file contains availability, file hash, table count, extracted pairs and flags by PMCID. Requests stop after repeated failures. A failure or size limit applies only to this source. The [recovery ledger](../research/recovery/README.md) checks alternate PMC versions separately. The pairs file identifies a table, row and cell with one-based XML positions and locates the p-value across or down from the t statistic. Only adjacent labels and explicit decimals qualify. Merged cells, unusual labels, threshold notation, separately defined tests and rendered images require separate review.

A conventional two-sided Student t-test with finite positive degrees of freedom cannot have a smaller tail probability than a standard normal evaluated at the same absolute statistic. The screen allows half a unit of rounding at each printed decimal precision. It flags pairs only when the largest plausible p is below that normal bound even at the largest plausible absolute t. One-sided tests, separate column definitions, transcription or extraction errors can explain flags. This conservative check can miss substantial discrepancies. For example, it recovered 46 pairs and 10 lower-bound flags from PMC10698450. Using the study's sample sizes allowed a much stronger 45-pair result in the separate replication.
