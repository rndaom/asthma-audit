# Recovering table sources after an unavailable version

The original [table ledger](../../data/tables/checks.csv) records what happened at the version 1 URL. The follow-up below preserves those results. Each row in the linked files is an access attempt. Two copies of an article count as one article.

| PMC record | First two versions tried | Current version at retrieval | Europe PMC | Tables in current XML |
|---|---|---|---|---:|
| [PMC11216075](PMC11216075-2026-12-28.csv) | 404 for both | .319 | Parsed | 0 |
| [PMC11008557](PMC11008557-2026-12-28.csv) | 404 for both | .319 | HTTP 500 | 1 |
| [PMC11086750](PMC11086750-2026-12-28.csv) | 404 for both | .319 | Parsed | 0 |

All three current XML files matched their DOI. None yielded an eligible adjacent test statistic and p-value. This outcome says nothing about the integrity of the remaining content.

Run `python research/recovery/recover.py PMC11216075` from the project root to repeat a lookup. The [PMC ID converter](https://pmc.ncbi.nlm.nih.gov/tools/id-converter-api/) identifies the current version. The script checks the article identity and the public access and retraction fields, then attempts the listed XML sources. Each CSV records the URL, status and digest for successful reads. The version number is an identifier and does not measure the number of editorial revisions.
