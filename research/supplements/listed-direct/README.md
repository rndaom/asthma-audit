# Additional direct-search file listings

The [listed-direct screen](../../fulltext/listed-direct/README.md) covers 7,050 XML versions from 7,019 distinct PMCIDs. The [original supplementary inventory](../README.md) already checked 47 of those IDs. The **6,972 additional PMCIDs** here account for 7,003 versions. All have a Europe PMC open-access flag of N and at least one version in the [PMC inventory](../../discovery/pmc/README.md). They are a subset of the direct search.

[All prefixes and their status](prefixes.csv) · [Counts for each observed version](versions.csv) · [Additional file keys](objects.csv)

## Snapshot on 29 December 2026

We verified **45 complete prefix listings**. One connection reset before a listing arrived for PMC8555971. Four more multiversion IDs and 6,922 single-version IDs remain unchecked. An empty count field means we lack a complete response.

| Selection | IDs with listings | Versions | Primary files | Images | Other files |
|---|---:|---:|---:|---:|---:|
| Pilot, one version | 19 | 19 | 57 | 0 | 0 |
| Pilot, two versions | 6 | 12 | 42 | 18 | 3 |
| Further two-version checks | 20 | 40 | 138 | 47 | 10 |
| Total | 45 | 71 | 237 | 65 | 13 |

Ten IDs accounted for all 13 additional files, comprising six PDFs, six DOCX files and one DOC file. None had a [table or archive filename extension](../inventory.py). We opened **zero attachments**. The metadata cannot establish which documents contain tables, whether other versions have additional data or whether any result is reliable. The pilot deliberately sampled different versions and supplement flags. Its proportions cannot be generalized to the queue.

* Ten of the 19 single-version pilot records have a positive Europe PMC supplement flag. Their listings show only the article XML, text and JSON files. The bucket can differ from the journal or other archives.
* The 26 multiversion listings match the suffixes in the earlier inventory. All 13 additional files are under the suffix marked current in [the earlier lookup](../../discovery/pmc/current.csv). For example, [PMC10691794](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC10691794.) lists suffixes 2 and 319. The DOCX is under 2. For [PMC7164500](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC7164500.) that lookup returned 3 while the listing includes only 1 and 2. A high suffix alone cannot identify the preferred version.
* Listings are public metadata. Availability and reuse permissions for the underlying material are separate questions.

## Verification and remaining scope

Each request used the PMC Cloud public bucket with ListObjectsV2 and the exact PMCID followed by a period as the prefix. Request starts were spaced at least one second apart. A name-resolution failure preceded the successful listing for PMC10314085. The later connection reset stopped the block. Dates are UTC cache dates for saved responses and the request date for the reset. Each response hash covers the original XML listing bytes. Counts require a complete single page with the expected prefix. Later listings can change.

[check.py](check.py) rebuilds the denominator from the [direct index](../../../data/direct/), [listed versions](../../fulltext/listed-direct/files.csv), [original statuses](../article-status.csv) and [PMC versions](../../discovery/pmc/versions.csv). It checks the key counts against the primary formats, images and other entries. It can also replay every saved listing with `--raw DIR` using files named like `PMC10691794.p1.xml`. The repository omits the response bodies. The default checks reconcile the public tables without making requests.

```sh
python -B research/supplements/listed-direct/check.py
python -B research/supplements/listed-direct/check.py --plan blocks.csv
```

The optional plan writes a new file with stable assignments for all 6,922 single-version IDs outside the pilot. Block A1 includes the 92 without a positive [manuscript filter match](../../discovery/pmc/filters.csv), with supplement flags Y first. Absence of a filter match leaves manuscript status uncertain. Among IDs with a match, blocks B1–B6 cover 2,699 with a supplement flag of Y and C1–C9 cover the other 4,131. Each block contains at most 500 IDs. The plan keeps status separate from assignment so later checks can exclude previously attempted IDs.
