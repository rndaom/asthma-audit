# Adding abstracts to the broader search

The original broad index contains 733,039 unique source and identifier pairs. Of those, 509,346 did not appear in the direct search. The original broad query used a reduced record format. Here we request the fuller record for a query excluding title and abstract matches. [Europe PMC documents its search service here](https://europepmc.org/RestfulWebService).

## Snapshot on 29 December 2026

The first 94 pages returned 94,000 rows. Seven repeated keys had identical retained fields on both appearances. The first occurrence of each key is counted below.

| Membership | Distinct keys | With abstract | Without abstract |
|---|---:|---:|---:|
| Original broad search only | 93,981 | 85,758 | 8,223 |
| Found separately in the earlier date check | 8 | 7 | 1 |
| Outside both original indexes and that date check | 4 | 4 | 0 |
| Total | 93,993 | 85,769 | 8,224 |

These are search records. Several versions can describe one study. None of the 93,993 keys is in the direct search. Of the 509,346 original broad-only keys, **415,365 are outside this snapshot**. Absence here does not mean the article lacks an abstract. Some [earlier checks](../broad-number-overlap/README.md) already had text from separate searches.

Each page reported 509,403 hits, but this search was incomplete. Page numbers in the files start at zero. After 94 successful pages, the service returned HTTP 503 on page 94. Two later attempts also failed, so collection stopped. The [comparison through 90,000 rows](../broad-extra-90000/README.md) uses pages 0–89. The four additional pages contain 3,998 new keys, of which 3,721 have abstract text.

- [Page receipts](pages.csv) record the reported total, number of rows and abstracts, cumulative unique keys, retrieval time and three SHA-256 digests. The abstract count here includes repeated rows. The first two digests refer to local compressed data and the response receipt. The third covers the ordered retained records serialized as compact UTF-8 JSON with sorted keys. Compression timestamps can differ on a fresh retrieval.
- [Repeated keys](repeats.csv) list both page locations and one-based row positions. [Other keys](other-keys.csv) distinguish [date additions](../../discovery/date-check/differences.csv) from four other matches. The four have no exact case-insensitive DOI or nonempty PMCID match in the original broad and direct indexes. Different identifiers do not prove independent studies.
- [Counts](summary.json) use first occurrences. [The first 25,000 records](../broad-extra-overlap/README.md) form a subset. Do not add the two counts. An available abstract can still contain no eligible numerical comparison.

## Reproduce the search

Run from the repository root. A fresh search can differ because index contents and order change. The script preserves only the fields listed in [snapshot.py](snapshot.py), including bibliographic links and any abstract, in a local cache. The public files do not contain the abstracts. A failed request stops retrieval. Running the same command again resumes from the last complete response. An optional `--stop PATH` stops before the next page when that path exists.

```sh
python3 -B research/abstracts/broad-coverage/snapshot.py --fetch --pages 94 --cache .local/abstract-recheck --out .local/abstract-results
```

For a local replay omit `--fetch`. With the original pages this reproduces all four output files. To compare a new download, check the content digests first, then look at the key and membership differences. A changed digest may reflect something as small as an updated citation count. The script writes a missing-key list only when the query reaches its end.
