# Public PMC version inventory

[PMC Cloud Service](https://pmc.ncbi.nlm.nih.gov/tools/cloud/) publishes a [daily AWS inventory](https://pmc-oa-opendata.s3.amazonaws.com/README.txt). The [December 28, 2026 01:00 UTC manifest](https://pmc-oa-opendata.s3.amazonaws.com/inventory-reports/pmc-oa-opendata/metadata/2026-12-28T01-00Z/manifest.json) listed 11 compressed CSVs totaling 262,103,154 bytes. All 11 checksums matched. The scan streamed 9,632,098 metadata keys, retaining matches to direct through 0200 and broad through 0375. The broad inventory was incomplete. This checked public metadata listings only. It did not download article text, XML, PDF, supplements or individual article metadata.

## Reading the results

[Versions](versions.csv) carries one row per PMCID. Direct and broad columns preserve the Europe PMC open-access field, with blank for an absent ID. Versions lists every NLM metadata key suffix separated by a vertical bar. Blank means no matching key at the snapshot. Each listed version V corresponds to the documented XML path `https://pmc-oa-opendata.s3.amazonaws.com/PMCID.V/PMCID.V.xml`. The file paths were inferred from the inventory and were not individually tested. An unlisted ID can reflect timing, eligibility or a different collection.

Of 296,980 distinct PMCIDs, 263,256 had at least one listed version, yielding 270,360 candidate paths. Of 53,049 PMCIDs marked N throughout Europe PMC, 19,663 appeared in the NLM inventory. NLM includes public manuscripts under funder policies as well as open-access and historical materials. Listing alone does not grant a reuse license. Check rights for the exact version before reusing any material.

[PMC's version guidance](https://pmc.ncbi.nlm.nih.gov/tools/pmcaws/) explains that version numbers can reflect processing order. A manuscript may arrive after the published article. A higher number or later metadata timestamp alone cannot determine the preferred version. [PMC11216075](https://pmc.ncbi.nlm.nih.gov/articles/PMC11216075/) has only version 319 in this snapshot. For records with multiple versions or only a non-v1 suffix, [PMC ID Converter](https://pmc.ncbi.nlm.nih.gov/tools/id-converter-api/) supports up to 200 IDs per request with `versions=yes` to identify the current PMCID suffix separately. That current version may itself be unavailable in the public inventory.

[Flags](filters.csv) records positive PMCID-level matches using [PMC filters](https://pmc.ncbi.nlm.nih.gov/about/userguide/) via ESearch. The retraction-link query covers PMC with no topic filter. To bound retrieval the author manuscript and overlapping open-access searches add `asthma*`. They give lower bounds within these inventories. A missing flag is inconclusive. A PMCID matching both filters can represent separate versions. No version-specific manuscript, retraction or license classification follows. [Query history](queries.csv) includes the retrieval dates, expressions and counts for each partition. The range totals and unique IDs must reconcile with the unrestricted query before export.

[Counts](counts.csv) uses overlapping subsets. Listed and unlisted counts are unique PMCID counts. Paths counts versions. The last three columns count distinct listed PMCIDs with the corresponding search flags. The requires_non_v1 column counts listed IDs lacking version 1.

[Current versions](current.csv) resolves all 9,085 listed IDs whose inventory entry differed from a sole version 1. For 8,915 the current suffix was listed. For 170 it was unavailable in the snapshot. Even among listed current versions, 1,132 differed from the highest available suffix. The remaining sole-v1 entries have no separate current-version check.

A total of 2,088 listed IDs lacked version 1. Of those, 1,452 matched the manuscript search. Of the 19,663 listed IDs marked N throughout Europe PMC, 18,010 matched this manuscript search and five had retraction links. Across all listed IDs 527 had retraction links. The [counts](counts.csv) are at record level. No clinical or misconduct finding follows from a listing or link alone.

## Reproduction

In this directory run `nice -n 15 python -B join.py 0375`. Substitute a later final broad shard such as 0475 to extend the comparison in 25-page steps. The command reads direct through 0200 and all broad shards through the cutoff. All new outputs go under the ignored `.local/0375/` or corresponding cutoff directory. The public CSV snapshot stays unchanged. Local inventory shards, query caches and previously resolved PMCID suffixes are reused. Only newly encountered nonstandard IDs require additional converter queries. If taking a new snapshot use a clean directory and update SNAP in inventory.py. NLM retains inventory reports for 30 days. Converter calls pause on rate limits. If a request stops a run, respect any Retry-After before resuming.

Use versions.csv as the base. Left join filters.csv and current.csv on pmcid. For current matches with listed_current equal to 1, join paths.csv by pmcid and version equal to current. Retain unresolved current versions separately. For a sole listed version 1, paths.csv provides a candidate path directly. No article file is retrieved.

NIH NLM NCBI PubMed Central (PMC) Article Datasets on AWS, [accessed December 28, 2026](https://registry.opendata.aws/ncbi-pmc).
