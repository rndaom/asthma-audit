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
