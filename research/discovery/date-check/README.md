# Europe PMC coverage by first indexing date

The date search added **53 source and identifier pairs** to the [fixed inventories](../../../COVERAGE.md). Their combined union rises from 733,044 to 733,097. This counts records, including versions and incidental mentions. The original indexes remain unchanged.

## Reconciling the searches

[The search](by_date.py) used the [Europe PMC REST service](https://www.ebi.ac.uk/europepmc/webservices/rest/search) with the same broad terms and first indexing dates from 1000-01-01 through 2026-12-28. Retrieval ran from 2026-12-28 21:28 to 2026-12-29 02:05 UTC. Indexing dates can differ from publication dates.

The [window log](windows.csv) includes 27 periods split into smaller ranges after totals or unique counts disagreed. The 111 final periods cover the date range without overlap. Of these, 110 matched reported totals without repeats. On **2008-01-29** the service reported 95,441 hits. Its 96 pages yielded 95,444 rows with four repeats and 95,440 distinct keys. A single day could not be split further.

The final windows yielded 733,096 distinct keys. The [59 differences](differences.csv) from the fixed broad inventory consist of these groups.

| Membership | Keys |
|---|---:|
| In final windows and the direct index only among the two fixed indexes | 5 |
| In final windows and absent from both fixed indexes | 53 |
| In both fixed indexes and earlier windows but absent from final windows | 1 |

[MED 12765312](https://europepmc.org/article/MED/12765312) is the last case. Eight superseded periods returned it. A separate identifier lookup gives 2008-01-29 as its first indexing date. Retaining it accounts for the one-key gap. Paging order or live index changes could affect membership. Equality with a reported total cannot establish completeness.

## Following the additional records

The [identifier lookup](lookup.csv) returned all 59 keys on 2026-12-29 at 02:09 UTC. It used the same endpoint with resultType=lite, pageSize=100 and the MED identifiers joined by OR as EXT_ID terms under SRC:MED, plus the two PMCID terms under SRC:PMC. None of the 53 additions shared a nonempty PMCID or lowercased DOI with a fixed record.

- **42** additions had a PMCID and open-access flag Y. The [separate archive screen](archive.csv) retrieved version 1 of all 42 from [PMC Cloud](https://pmc.ncbi.nlm.nih.gov/tools/cloud/). There were 115 table wrappers in 35 articles. Just six articles contributed comparisons, with nine interval and 155 scale checks. None triggered the [specified rules](../../fulltext/README.md). The other 36 had no eligible comparison. These files are outside the fixed broad export.
- **Seven** had a PMCID with flag N. **Four** lacked a PMCID. The archive screen did not request these 11. The lookup gives the record identifiers for checking other deposits and publisher copies. The access flags alone cannot establish availability elsewhere.

## Reproduction

Run `python -B research/discovery/date-check/reconcile.py` from the root to compare [counts](counts.json), differences, archive coverage and fixed-index membership offline. Add `--online` to compare source hashes, table counts and numerical checks with freshly retrieved XML. Blank method fields indicate no table was screened.

The offline check reconstructs membership outside the difference list from the fixed broad inventory. It cannot independently recover the original pages. For a new search run `python -B research/discovery/date-check/by_date.py --out scratch/date-run` in a fresh checkout. Each window digest covers sorted distinct source and identifier pairs separated by a tab, with a newline after each pair. Compare those digests before comparing counts. A later search may differ.
