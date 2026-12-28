# Supplementary file inventory

This is a metadata screen of open-access records in the [direct asthma inventory](../../data/README.md). It lists object names, file sizes and dates without retrieving article text, opening supplements, reading worksheet cells or collecting patient records. It does not evaluate research integrity or imply that a file contains usable data.

## Method and audit trail

Each record with `open_access=Y` gets a row in [article-status.csv](article-status.csv). The key is the source and ID from the input index, for example `MED:41557720`. Each distinct valid PMCID gets one [PMC Cloud Service](https://pmc.ncbi.nlm.nih.gov/tools/cloud/) prefix listing, including all returned versions and continuation pages. The query is [ListObjectsV2 with a version-delimited PMCID prefix](https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC12818737.). Replace the numeric identifier and retain the period. Listings are live. Each check date is UTC.

The queue prioritizes records with journal links or matches in the [notice audit](../notices/master_notices_audit.csv), then the indexed supplement flag, original articles over potential notice titles, and title matches over incidental mentions. The supplement flag is not a requirement. A missing flag may reflect indexing differences.

- The article table gives indexed supplement and potential notice flags, distinct linked IDs, matching notice audit row IDs, listing status, check date and four object counts. A notice reference may identify either side of a pair matched by DOI, PMID or PMCID.
- [Journal links](journal-links.csv) record correction, retraction, withdrawal and concern relationships from the existing Europe PMC metadata cache. For `direct`, read the relationship from record to other. For `reverse`, read from other to record. Both directions can describe one pair. These are relationships, not independent incidents. Absent links cannot establish a clean publication history.
- [Objects](objects.csv) records candidate attachments by PMCID and versioned cloud key. `table` covers spreadsheet and delimited extensions, `archive` covers compressed files whose contents are unknown, and `other` includes documents and unclassified objects. Images count separately and have no individual rows. Primary article files named after the versioned PMCID are excluded. Modified dates are object timestamps, not evidence of article revision. Counts include versions and are not deduplicated datasets.

As a check, [PMID 41557720](https://pubmed.ncbi.nlm.nih.gov/41557720/) has a listed spreadsheet and a [linked correction](https://pubmed.ncbi.nlm.nih.gov/42391214/) that addresses an affiliation (notice audit IDX-229). The link gives no reason to treat the spreadsheet as compromised.

## Coverage and recovery

`listed` means a nonempty prefix response. A zero count means no objects of that class in this listing. Blank counts mean no usable listing yet. `queued` awaits a request, `no_valid_pmcid` needs identifier reconciliation, and `empty_prefix` means no keys returned. An `error_` prefix records the transport or response issue. Empty results can reflect distribution rights, timing or repository coverage. They do not demonstrate withdrawal, access obstruction or absence of supplements at the journal. Check the publication DOI and journal attachment index for unresolved cases.

Run these commands from this directory with Python 3.10 or newer. The single writer commits each PMCID to a local SQLite checkpoint under `scratch/`. Resume on the same machine with the same command. The service rereads the direct index and updates CSV snapshots after initial batches of 60 and 500, then every 2,000 checks and on completion. If another index arrives after the queue empties, run again. On a fresh checkout, existing CSVs are a snapshot. Use a separate checkout to start a new scan without the checkpoint.

```sh
python test_inventory.py
python inventory.py --limit 100
python inventory.py --limit 250000
python inventory.py --retry --limit 100
```

The collector issues at most 1.25 listing requests per second with one worker and stops after four consecutive failed identifiers. It does not start a second collector while the lock is held. Use `--limit 0` on the checkpoint machine while stopped to export only. The input files are `../../data/direct/index-*.csv`, the notice audit and optional existing local Europe PMC metadata pages. Without the latter only previously exported direct links are retained.

For a longer run, the following transient user service exits when the queue drains. Check progress with `journalctl --user -u asthma-supplements -n 5`. Stop with `systemctl --user stop asthma-supplements`. An interrupted request can be repeated safely. The project stop file and a local `scratch/stop` marker also stop collection between checks.

```sh
systemd-run --user --unit=asthma-supplements --collect --working-directory="$PWD" -p Nice=10 -p MemoryMax=400M /usr/bin/python -u inventory.py --limit 250000
```
