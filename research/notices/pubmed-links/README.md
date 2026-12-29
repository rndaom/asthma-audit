# PubMed retraction and expression-of-concern links

The [ledger](links.csv) covers the first **360 batches** (pages 0–359) of the [PubMed link inventory](../../abstracts/pubmed-coverage/links.csv) on 29 December 2026, excluding errata. Its **15 directed links** concern **14 target articles**. The same [rat COPD study](https://pubmed.ncbi.nlm.nih.gov/28963374/) has both an expression of concern and a retraction.

**Six expressions of concern** add links absent from the earlier notice reviews. None shows a direct asthma outcome in the available metadata. Two concern COPD. The [nursing trial protocol](https://pubmed.ncbi.nlm.nih.gov/33466137/) lists bronchial asthma under exclusion criterion 2, and the [mortality study](https://pubmed.ncbi.nlm.nih.gov/39903793/) concerns COPD with cardiovascular disease. All seven retraction links concern previously recorded actions.

| History | Links | Interpretation |
| --- | ---: | --- |
| `candidate_addition` | 6 | Previously unrecorded link to an expression of concern |
| `known_pair` | 6 | Both identifiers already linked, five retractions and one expression of concern |
| `known_notice_new_link` | 1 | BRD1-055 recorded [the notice](https://pubmed.ncbi.nlm.nih.gov/38745138/) under its “Correction” title as an expression of concern. PubMed supplies the target PMID. |
| `known_action_unkeyed` | 2 | [37362266](https://pubmed.ncbi.nlm.nih.gov/37362266/) and [31010753](https://pubmed.ncbi.nlm.nih.gov/31010753/) lack a partner PMID. Each reference repeats the source DOI. Neither identifies a separate notice. |

## Reading a row

`pmid` carries the PubMed `MedlineCitation/CommentsCorrectionsList/CommentsCorrections` entry. `RetractionIn` and `ExpressionOfConcernIn` point to notices. `RetractionOf` and `ExpressionOfConcernFor` point back to articles. The normalized `target` and `notice` columns preserve missing identifiers. Lowercase DOIs come from the carrying record’s `ELocationID` and the relation's `RefSource` respectively. All 13 links with a partner PMID point outside this prefix. We did not use notice text to infer causes or effects.

We compared endpoint PMIDs and available DOIs and PMCIDs with the [earlier notices](../REPORT.md), [relations](../../relations/), [discovery records](../../discovery/) and index entries at [5f63f5a](https://github.com/rndaom/asthma-audit/tree/5f63f5a07f99bb31b6b92a1850521b234ddac71b). `prior` gives notice row IDs and [withdrawal matches](../../discovery/withdrawn/complete/matches.csv) by `rw_id` prefixed with RW. Identifier matches can miss aliases.

Asthma scope uses the source title, abstract when present, subject headings, keywords and prior review. Seven links concern adjacent respiratory or allergy topics, one has an incidental mention and six have no evident asthma focus. The only direct asthma record is the prior [EXT-045](../master_notices_audit.csv) on asthma control in Algeria. Its current title is unavailable and PubMed assigns both notice and retracted publication types. The earlier self-pair does not resolve the missing partner.

Run `python3 research/notices/pubmed-links/check.py` to compare the directed rows with the inventory through this cutoff and verify prior identifiers. Scope and interpretation require reading the records. The [inventory instructions](../../abstracts/pubmed-coverage/README.md) describe source replay.
