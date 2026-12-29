# Additional PMC versions

[Direct coverage and reviews](listed-direct/README.md)

[Broader search coverage and reviews](listed-broad/README.md)

[PMC Cloud](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/) can list files for articles without a positive open-access flag in Europe PMC. It can also list several different versions or skip version 1. Access, publication status and the right to redistribute an article are separate questions. This screen retains aggregate comparisons, locations and file fingerprints. It does not redistribute articles.

## Scope

The [December 28 inventory](../discovery/pmc/README.md) contains 398,421 distinct PMCID and version pairs. The original direct and broad queues reserve 345,537 of those paths for version 1. This includes pending retrievals. The [previous direct comparison](direct-versions/files.csv) covers 830 additional paths. The remaining 52,054 paths refer to 51,590 distinct PMCIDs. They belong to these disjoint groups.

| Inventory membership | Version 1, no Y flag | Other versions, no Y flag | Other versions, Y flag | Total paths | Distinct PMCIDs |
|---|---:|---:|---:|---:|---:|
| Direct, including matches in both searches | 6,677 | 326 | 47 | 7,050 | 7,019 |
| Broad only | 33,635 | 1,838 | 9,531 | 45,004 | 44,571 |

Some earlier checks looked up individual versions outside the main queues. The table counts gaps in those queues, not newly discovered studies. A PMCID can appear in multiple rows of the file export. Separate PMCIDs can describe the same study. The inventory records candidate paths, not successful reads. A missing file in one snapshot does not establish a paywall.

The numeric suffix is a file identifier. For example, the [archive entry for PMC10481638.3046](https://pmc-oa-opendata.s3.amazonaws.com/PMC10481638.3046/PMC10481638.3046.xml) returned a readable manuscript. It would be misleading to infer thousands of revisions from this number. See the [PMC version guidance](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/) and the [inventory of suffixes](../discovery/pmc/versions.csv).

## Reproduction

Run from the root. Use `direct` for records in the direct search or `broad` for the remaining records. The plan and verification steps work offline. The collection step downloads public XML at one request per second by default. Use a clean checkout for a new snapshot. Re-running the collector resumes after checking the saved file keys against the plan.

```sh
python -B research/fulltext/listed.py direct plan
python -B research/fulltext/listed.py direct collect --limit 250
python -B research/fulltext/listed.py direct export --upto 250
python -B research/fulltext/listed.py direct verify
```

The limit applies to new requests. The export cutoff counts rows from the beginning. To process a complete list omit both limits. The order is the search shard, row within that shard and numeric version within a PMCID. Every listed positive suffix is eligible, including suffixes above 99. File hashes refer to exact XML responses. New snapshots can differ. To inspect a specific source, substitute the PMCID and version into `https://pmc-oa-opendata.s3.amazonaws.com/PMCID.V/PMCID.V.xml`. Compare the digest with the corresponding row and check the version against the [current-version lookup](../discovery/pmc/current.csv) where available. Processing order alone does not indicate the preferred version.

The [table methods](README.md) are shared with the original screen. In each summary, document fields count **file versions**, including duplicates by PMCID. The verifier also prints the distinct PMCID counts for attempted, compared and flagged files. It checks sequence, file and candidate fields, counts and output digests. It cannot establish that a source is correct or that an arithmetic question is clinically relevant. Interpret flags only after source review.
