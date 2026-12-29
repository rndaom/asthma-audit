# Supplementary file inventory

This is a metadata screen of open-access records in the [direct asthma inventory](../../data/README.md). It lists object names, file sizes and dates without retrieving article text, opening supplements, reading worksheet cells or collecting patient records. It does not evaluate research integrity or imply that a file contains usable data.

## Which spreadsheets were tested?

The [inventory snapshot](https://github.com/rndaom/asthma-audit/blob/77304bd5ab83c8b80b76f99683bf02d768dec841/research/supplements/article-status.csv) covers 41,432 prefix checks, including 73 empty responses. All 41,432 distinct valid PMCIDs have a recorded response. The remaining 672 records lack a valid PMCID. The latest 6,869 checks added no table keys after [batch 34,000](batch34000/README.md). Reviewers assigned **4,397 table keys** from 1,668 articles. They opened 306, recorded at least one numerical or structural comparison for 303 and left 4,091 unopened. Three opened files had only a general screen or no applicable comparison.

Each row below includes later checks of the same keys. Tested files are a subset of opened files. A test may cover just one structural property. These purposive checks cannot estimate how often discrepancies occur or establish that a file is reliable.

| Original ledger | Listed | Opened | Tested | Unopened |
|---|---:|---:|---:|---:|
| [Pilot](content/triage.csv) | 100 | 4 | 3 | 96 |
| [Second review](content-next/status.csv) | 490 | 84 | 84 | 406 |
| [4,000](batch4000/status.csv) | 642 | 47 | 46 | 595 |
| [6,000](batch6000/status.csv) | 560 | 60 | 59 | 500 |
| [8,000](batch8000/status.csv) | 543 | 41 | 41 | 502 |
| [10,000](batch10000/status.csv) | 675 | 13 | 13 | 662 |
| [12,000](batch12000/status.csv) | 601 | 22 | 22 | 579 |
| [14,000](batch14000/status.csv) | 539 | 27 | 27 | 512 |
| [16,000](batch16000/status.csv) | 186 | 7 | 7 | 179 |
| [18,000](batch18000/status.csv) | 12 | 0 | 0 | 12 |
| [20,000](batch20000/status.csv) | 42 | 0 | 0 | 42 |
| [26,000](batch26000/status.csv) | 1 | 1 | 1 | 0 |
| [32,000](batch32000/status.csv) | 3 | 0 | 0 | 3 |
| [34,000](batch34000/status.csv) | 3 | 0 | 0 | 3 |
| Total | 4,397 | 306 | 303 | 4,091 |

### How the counts fit together

- The [first 100 candidates](content/README.md) included four opened workbooks. The pilot tested subgroup counts and pollen frequencies. The [event-count follow-up](content/event-counts/README.md) adds comparisons to the same subgroup workbook (item 23). The [regression follow-up](content/regression/README.md) adds one tested workbook (item 24). The study quality workbook (item 45) received a general screen only.
- The [second review](content-next/README.md) tested 44 files. The [remaining 446 decisions](remainder/decisions.csv) revisit that same selection and add [40 tested files](remainder/counts.csv). The [size review](size-review/README.md) revisits 426 previously skipped keys from batches 4,000 through 8,000 and adds [seven tested files](size-review/checks.csv).
- The historical 6,000 checkpoint followed a pilot of 563 identifiers. It had 6,562 listings and one empty response covering 1,792 table keys. In batches 4,000 and 6,000 together, 103 files were opened initially. Of these, 69 had comparisons, 32 had none and two hit reader limits. The [32-file follow-up](null-checks/inventory_32.csv) tested 30 and a [second reader](../replications/korean-supplements/biff8_continued_note.md) recovered both limited files. These 32 additional tests at the file level add no new keys or openings.
- Run `python -B research/supplements/batch_coverage.py` from the project root to reconcile initial assignments and the numbered batches. The first passes total 259 opened and 223 tested. To reach the table above, add 47 newly opened and tested files and 33 previously opened files that later received comparisons (32 from the numbered batches and pilot item 24). This gives 259 + 47 = 306 opened and 223 + 47 + 33 = 303 tested. Join by versioned object key or by original batch and item. Repeat calculations on the same file count once. Several files can cover one study.

See the [pregnancy cohort comparison](../replications/pregnancy/README.md) and [mortality and allergy comparison](../replications/korean-supplements/README.md) for examples of checks against the main articles.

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
