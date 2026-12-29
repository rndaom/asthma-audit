# Notice links outside the two PubMed queues

Of 471,310 MED records unique to the broad search, **92,320** were outside both the [372,798-record queue](../pubmed-coverage/README.md) and the [6,192-record recheck](../pubmed-recheck/README.md). We checked their earlier retained metadata on 29 December 2026. We found **2,705 directed links from 2,516 records**. The counts describe indexed relationships. They do not establish what changed in an article or whether a notice concerns asthma.

[Coverage by PMID](coverage.csv) · [Directed links](links.csv) · [References without a partner PMID](unkeyed.csv)

## Coverage

| Retained source | Records |
|---|---:|
| Europe PMC core only | 89,056 |
| Both Europe PMC core and PubMed XML | 1,230 |
| PubMed XML only | 1,602 |
| Neither | 432 |

The last 432 had [article XML](../broad-number-overlap/README.md) in the earlier text selection. We did not substitute article-level links for index metadata. The original reduced Europe PMC search lacks the relationship lists. Even with fuller metadata, an empty list cannot rule out a notice.

In both CSV inventories, a 1 marks presence in the indicated source. The Europe PMC columns cover [94 additional pages](../broad-coverage/README.md) (`extra`), the [trial identifier search](../../../data/README.md) (`trial`) and 61 earlier core files (`core`). The `pubmed` column covers all 390 earlier PubMed XML files. We used each file even when another source supplied the same abstract. These overlapping sources cover 90,286 records in Europe PMC and 2,832 in PubMed.

## Directed relationships

| Relation | Europe PMC | PubMed | In both | Distinct |
|---|---:|---:|---:|---:|
| ErratumIn | 1,324 | 404 | 134 | 1,594 |
| ErratumFor | 85 | 367 | 85 | 367 |
| RetractionIn | 69 | 688 | 69 | 688 |
| RetractionOf | 16 | 18 | 16 | 18 |
| ExpressionOfConcernIn | 10 | 28 | 2 | 36 |
| RetractedandRepublishedFrom | 2 | 0 | 0 | 2 |
| **Total** | **1,506** | **1,505** | **306** | **2,705** |

The key is the source PMID, relation and partner PMID, including blanks. We retained both directions when present and normalized spacing and case in labels. A row starts at the record carrying the link. For example, an article can point to a correction with `ErratumIn` and the notice can point back with `ErratumFor`. These would be two rows even for one correction.

**Republication needs separate interpretation.** Europe PMC labels two links `Retractedand republished from`. We preserved the recorded order without inferring which version was withdrawn. [31593271](https://pubmed.ncbi.nlm.nih.gov/31593271/) points to [31593257](https://pubmed.ncbi.nlm.nih.gov/31593257/). The [earlier comparison](../broad-number-overlap/README.md) identifies 31593271 as the later trial report and compares it with 30419103. [42084873](https://pubmed.ncbi.nlm.nih.gov/42084873/) points to [42848399](https://pubmed.ncbi.nlm.nih.gov/42848399/). The label alone does not resolve the article and notice roles.

**Missing partner IDs.** The 56 blank-partner rows retain 59 distinct references. PubMed supplies 1,197 links for records without Europe PMC core metadata. Among records in both sources, all 306 Europe PMC links recur in PubMed. PubMed adds two blank `ErratumFor` rows. [40861015](https://pubmed.ncbi.nlm.nih.gov/40861015/) gives one DOI and [42703602](https://pubmed.ncbi.nlm.nih.gov/42703602/) gives four. See [EXB3-042](../../notices/extension/extension_dispositions.csv) and [RECON-B2-111](../../notices/reconciliation/reconciliation_master.csv). Some references repeat the source DOI, including [36468362](https://pubmed.ncbi.nlm.nih.gov/36468362/) and [42019625](https://pubmed.ncbi.nlm.nih.gov/42019625/). We did not assign partner PMIDs by inference.

## Reproduction

Run `python3 -B research/abstracts/med-links/check.py` from the repository root. This rebuilds the denominator from the original indexes and both request lists, including requests without responses. It checks source coverage, overlaps and link counts. The check covers the same relation types as the [PubMed inventory](../pubmed-coverage/inventory.py). We excluded ordinary comments, preprint links, updates and republications without a retraction label.

To replay from retained files, append `--extra "$EXTRA" --trial "$TRIAL" --manifest "$MANIFEST"`. The directories contain the 94 and 12 original numbered compressed JSON files respectively. The local CSV needs `kind,file,sha256` columns for the core and PubMed entries in the [earlier source list](../broad-number-overlap/sources.csv). Article XML entries are skipped. No network access is required.
