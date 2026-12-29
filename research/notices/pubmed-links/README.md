# PubMed retraction and expression-of-concern links

The [ledger](links.csv) covers the first **720 batches** (pages 0–719) of the [PubMed link inventory](../../abstracts/pubmed-coverage/links.csv) on 29 December 2026, excluding errata. Its **36 directed links** concern **35 target articles**. Of these links, 34 identify both records, with 32 distinct notice PMIDs. The [rat COPD study](https://pubmed.ncbi.nlm.nih.gov/28963374/) has both an expression of concern and a retraction.

**Seventeen links to 16 expressions of concern** were absent from the earlier reviews. None shows a direct asthma outcome in the available metadata. One [notice](https://pubmed.ncbi.nlm.nih.gov/41204616/) links to both a [COPD taping protocol](https://pubmed.ncbi.nlm.nih.gov/33832089/) and a [COPD nursing protocol](https://pubmed.ncbi.nlm.nih.gov/33466137/). The latter lists bronchial asthma under exclusion criterion 2. All 12 retraction links concern previously recorded actions, including [one announcement](https://pubmed.ncbi.nlm.nih.gov/25780891/) for two nephrology papers.

| History | Links | Interpretation |
| --- | ---: | --- |
| `candidate_addition` | 17 | Previously unrecorded link to an expression of concern |
| `known_pair` | 16 | Both identifiers already linked, ten retractions and six expressions of concern |
| `known_notice_new_link` | 1 | BRD1-055 recorded [the notice](https://pubmed.ncbi.nlm.nih.gov/38745138/) under its “Correction” title as an expression of concern. PubMed supplies the target PMID. |
| `known_action_unkeyed` | 2 | [37362266](https://pubmed.ncbi.nlm.nih.gov/37362266/) and [31010753](https://pubmed.ncbi.nlm.nih.gov/31010753/) lack a partner PMID. Each reference repeats the source DOI. Neither identifies a separate notice. |

## Reading a row

`pmid` carries the PubMed `MedlineCitation/CommentsCorrectionsList/CommentsCorrections` entry. `RetractionIn` and `ExpressionOfConcernIn` point to notices. `RetractionOf` and `ExpressionOfConcernFor` point back to articles. The normalized `target` and `notice` columns preserve missing identifiers. Lowercase DOIs come from the carrying record’s `ELocationID` and the relation's `RefSource` respectively. All 34 links with a partner PMID point outside this prefix. The two nephrology links lack DOIs in both fields. We matched [B300-P1-008](../broad-0300/broad_0300_dispositions.csv) by PMID and left its earlier DOI unverified. A link alone cannot establish a cause or effect.

We compared endpoint PMIDs and available DOIs and PMCIDs with the [earlier notices](../REPORT.md), [relations](../../relations/), [discovery records](../../discovery/) and index entries at [5f63f5a](https://github.com/rndaom/asthma-audit/tree/5f63f5a07f99bb31b6b92a1850521b234ddac71b). `prior` gives notice row IDs and [withdrawal matches](../../discovery/withdrawn/complete/matches.csv) by `rw_id` prefixed with RW. Identifier matches can miss aliases.

Asthma scope uses the source title, abstract when present, subject headings, keywords and prior review. Eighteen links concern adjacent respiratory or allergy topics, one has an incidental mention and 15 are other broad matches. We count respiratory distress in the headings for [33675046](https://pubmed.ncbi.nlm.nih.gov/33675046/) as adjacent. The general COVID-19 title of [35360806](https://pubmed.ncbi.nlm.nih.gov/35360806/) alone provides no such detail. Both direct asthma records were [previously indexed](../master_notices_audit.csv). IDX-145 is a [preclinical study in mice](https://pubmed.ncbi.nlm.nih.gov/18802477/). EXT-045 concerns asthma control in Algeria. Its current title is unavailable and PubMed assigns both notice and retracted publication types. The earlier self-pair does not resolve the missing partner.

Run `python3 research/notices/pubmed-links/check.py` to compare the directed rows with the inventory through this cutoff and verify prior identifiers. Scope and interpretation require reading the records. The [inventory instructions](../../abstracts/pubmed-coverage/README.md) describe source replay.
