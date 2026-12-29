# Additional direct-search file listings

The [listed-direct screen](../../fulltext/listed-direct/README.md) covers 7,050 XML versions from 7,019 distinct PMCIDs. The [original supplementary inventory](../README.md) already checked 47 of those IDs. The **6,972 additional PMCIDs** here account for 7,003 versions. All have a Europe PMC open-access flag of N and at least one version in the [PMC inventory](../../discovery/pmc/README.md). They are a subset of the direct search.

[All prefixes and their status](prefixes.csv) · [Counts for each observed version](versions.csv) · [Additional file keys](objects.csv)

## Snapshot on 29 December 2026

We verified **143 complete prefix listings**, including all 31 multiversion IDs. Two connections reset before any listing arrived, for PMC4900169 and PMC10018700. Another 6,827 IDs remain unchecked. An empty count field means we lack a complete response.

| Selection | IDs with listings | Versions | Primary files | Images | Tables | Archives | Other files |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pilot, one version | 19 | 19 | 57 | 0 | 0 | 0 | 0 |
| Pilot, two versions | 6 | 12 | 42 | 18 | 0 | 0 | 3 |
| Further two-version checks | 25 | 50 | 173 | 68 | 0 | 1 | 15 |
| Single-version block A1 | 91 | 91 | 278 | 15 | 4 | 0 | 3 |
| First three attempts in B1 | 2 | 2 | 6 | 0 | 0 | 0 | 0 |
| Total | 143 | 174 | 556 | 101 | 4 | 1 | 21 |

Sixteen IDs accounted for all 26 additional files. [PMC6472965](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC6472965.) lists four XLSX keys under suffix 1. [PMC9712226](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC9712226.) lists a ZIP under suffix 2. The remaining files are ten PDFs, ten DOCX files and one DOC file. The [classification](../inventory.py) uses filenames. We opened **zero attachments**. The metadata cannot establish which documents contain tables, whether other versions have additional data or whether any result is reliable. The pilot deliberately sampled different versions and supplement flags. Its proportions cannot be generalized to the queue.

* Ten of the 19 single-version pilot records have a positive Europe PMC supplement flag. Their listings show only the article XML, text and JSON files. The bucket can differ from the journal or other archives.
* The 31 multiversion listings match the suffixes in the earlier inventory. All 19 additional files in this subset are under the suffix marked current in [the earlier lookup](../../discovery/pmc/current.csv). For example, [PMC10691794](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC10691794.) lists suffixes 2 and 319. The DOCX is under 2. For [PMC7164500](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC7164500.) that lookup returned 3 while the listing includes only 1 and 2. A high suffix alone cannot identify the preferred version.
* Listings are public metadata. Availability and reuse permissions for the underlying material are separate questions.

## Verification and remaining scope

Each request used the PMC Cloud public bucket with ListObjectsV2 and the exact PMCID followed by a period as the prefix. Request starts were spaced at least one second apart. A name-resolution failure preceded the successful listing for PMC10314085. The [first snapshot](https://github.com/rndaom/asthma-audit/tree/8ef3cf4677870a1d544cfedea30d9a64c56dc73f/research/supplements/listed-direct) included 45 complete listings and a connection reset at PMC8555971. A subsequent check of that ID succeeded. The next 100 requests, including that check, returned 98 complete listings. The two new resets occurred in A1 and B1. Collection stopped on the second. Dates are UTC cache dates for the original 45 listings and UTC request dates for the later checks. Each response hash covers the original XML listing bytes. Counts require a complete single page with the expected prefix. Later listings can change.

[check.py](check.py) rebuilds the denominator from the [direct index](../../../data/direct/), [listed versions](../../fulltext/listed-direct/files.csv), [original statuses](../article-status.csv) and [PMC versions](../../discovery/pmc/versions.csv). It checks the key counts against the primary formats, images and other entries. It can also replay every saved listing with `--raw DIR [DIR ...]` using files named like `PMC10691794.p1.xml`. The repository omits the response bodies. The default checks reconcile the public tables without making requests.

```sh
python -B research/supplements/listed-direct/check.py
python -B research/supplements/listed-direct/check.py --plan blocks.csv
```

The optional plan writes a new file with stable assignments for all 6,922 single-version IDs outside the pilot. Block A1 includes the 92 without a positive [manuscript filter match](../../discovery/pmc/filters.csv), with supplement flags Y first. Absence of a filter match leaves manuscript status uncertain. Among IDs with a match, blocks B1–B6 cover 2,699 with a supplement flag of Y and C1–C9 cover the other 4,131. Each block contains at most 500 IDs. The plan keeps status separate from assignment so later checks can exclude previously attempted IDs.
