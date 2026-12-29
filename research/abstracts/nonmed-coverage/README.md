# Abstracts indexed outside the MED source

The Europe PMC search on 29 December 2026 returned **12,255 distinct records** with a nonempty abstract field. Of these, 9,874 added text to the original broad search. Some are preprints, patents or other indexed material. Neither a text field nor a separate identifier establishes a new study.

[Records and positions](records.csv) · [Page receipts](pages.csv) · [Totals by source](sources.csv) · [Snapshot summary](summary.json)

## Reconciliation

We matched source and identifier together. Of the 12,255 records, 12,251 occur in the original broad index and outside the direct index. The earlier selections already supplied text for 2,377 of those. The other four were preprints outside both original searches and the [date additions](../../discovery/date-check/differences.csv). PPR1388219 had already appeared on the [first 94 pages](../broad-coverage/other-keys.csv). PPR1362474, PPR1362536 and PPR1267679 were additional records. We kept all four outside the original denominator.

| First source of available text within the 509,346 broad-only records | Distinct records |
|---|---:|
| [First broad selection](../broad-number-overlap/streams.csv) and earlier Europe PMC pages [0–24](../broad-extra-overlap/coverage.csv), [25–89](../broad-extra-90000/added.csv) and [90–93](../broad-extra-94000/coverage.csv) | 94,723 |
| [PubMed article abstracts](../pubmed-overlap/README.md) | 323,863 |
| [Secondary prose and book abstracts](../pubmed-other/README.md) | 152 + 87 |
| This search | 9,874 |
| **Any text in these selections** | **428,699** |
| **No text in these selections** | **80,647** |

In this snapshot, 54,888 records without text were MED, 25,722 PMC and 37 from other sources. Of the MED records, 6,192 were already in earlier selections without text and so were outside the [subsequent PubMed queue](../pubmed-coverage/README.md). The other 48,696 include five absent responses. Other sources may supply missing abstracts. These counts include short descriptions, secondary summaries and placeholders. For example, the only field shorter than 20 characters in this search is a missing-abstract label in [PMC7163517](https://pmc.ncbi.nlm.nih.gov/articles/PMC7163517/). [PPR1388219](https://europepmc.org/article/PPR/PPR1388219) contains a withdrawal notice. Records with no numerical comparison still count toward text coverage.

## Search and verification

We requested the core result format from [Europe PMC](https://europepmc.org/RestfulWebService) with a page size of 1,000 using the following query.

```text
(asthma OR asthmatic OR asthmatics OR TITLE_ABS:asthma*) AND FIRST_IDATE:[1000-01-01 TO 2026-12-28] AND NOT TITLE_ABS:asthma* AND NOT SRC:MED AND HAS_ABSTRACT:y
```

Pages 0–11 each returned 1,000 records. Page 12 returned 255 and page 13 was empty with no next cursor. All 14 reported a total of 12,255. The date bound limits first indexing, while the contents and search matches can change. Other search terms or later updates may yield additional matches.

Run `python3 -B research/abstracts/nonmed-coverage/coverage.py` from the repository root. The public check reconstructs membership, earlier coverage, page order and totals. Rows are numbered from one within each zero-based page. The key digest covers one UTF-8 `source:id` per line, including the final newline, in page order. The summary digest uses sorted keys for the 9,874 additions. The projected JSON digest covers the decompressed array containing the [retained fields](../broad-coverage/snapshot.py). The empty array has its own digest.

With the original private pages, append `--pages DIRECTORY` to verify the query, cursor sequence, text presence and projected JSON digests. To obtain a separate snapshot, supply `--collect --pages NEW_DIRECTORY --out NEW_INVENTORY_DIRECTORY`. Use new directories for both. A count change during collection, duplicate key or failed request stops the check. Keep the retrieved abstracts private.
