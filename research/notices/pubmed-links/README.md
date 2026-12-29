# PubMed retraction and expression-of-concern links

The [ledger](links.csv) covers all **2,072 batches** (pages 0–2,071) of the [PubMed link inventory](../../abstracts/pubmed-coverage/links.csv) on 29 December 2026, excluding errata. The [coverage report](../../abstracts/pubmed-coverage/README.md) records 372,793 returns from 372,798 requests. There are **81 directed links**, **75 identified targets** and **72 identified notices**. The 78 rows with both PMIDs describe 75 distinct pairs. Three other rows lack a partner PMID. The 81 rows include 56 expression-of-concern links, 24 retraction links and one retraction with replacement.

## Counting links

Three pairs appear in both directions. The [contact dermatitis retraction](https://pubmed.ncbi.nlm.nih.gov/23937888/) links back to its target, and [one announcement](https://pubmed.ncbi.nlm.nih.gov/25780891/) links back to two nephrology papers. We retain both directions. Conversely the [rat COPD study](https://pubmed.ncbi.nlm.nih.gov/28963374/) has two different actions, an expression of concern and a retraction. The two COPD papers linked by [25398118](https://pubmed.ncbi.nlm.nih.gov/25398118/) also have a [separate retraction](https://pubmed.ncbi.nlm.nih.gov/26829430/) in the earlier withdrawal records (RW267 and RW1902).

**Thirty-five links from 34 articles to 33 expression-of-concern notices** were absent from the earlier reviews. None shows a direct asthma outcome in the available metadata. One [notice](https://pubmed.ncbi.nlm.nih.gov/41204616/) links to both a [COPD taping protocol](https://pubmed.ncbi.nlm.nih.gov/33832089/) and a [COPD nursing protocol](https://pubmed.ncbi.nlm.nih.gov/33466137/). The latter lists bronchial asthma under exclusion criterion 2. A [second shared notice](https://pubmed.ncbi.nlm.nih.gov/24499430/) links to both a tonsillar tumor report and an oral dysplasia study. The [morphine tolerance study](https://pubmed.ncbi.nlm.nih.gov/19033555/) points to notices [41935933](https://pubmed.ncbi.nlm.nih.gov/41935933/) and [42067258](https://pubmed.ncbi.nlm.nih.gov/42067258/) with distinct DOIs. The metadata do not establish whether they address different issues. All 24 retraction links and the retraction with replacement concern previously recorded actions.

| History | Links | Interpretation |
| --- | ---: | --- |
| `candidate_addition` | 35 | Previously unrecorded link to an expression of concern |
| `known_pair` | 41 | Both identifiers already linked, including three reverse directions |
| `known_notice_new_link` | 2 | BRD1-055 and BRD1-133 already identified the [rat](https://pubmed.ncbi.nlm.nih.gov/38745138/) and [guinea pig](https://pubmed.ncbi.nlm.nih.gov/40668782/) COPD notices. The PubMed relations supply the target PMIDs. |
| `known_action_unkeyed` | 3 | [37362266](https://pubmed.ncbi.nlm.nih.gov/37362266/) and [31010753](https://pubmed.ncbi.nlm.nih.gov/31010753/) lack a partner PMID. Each reference repeats the source DOI. [24804334](https://pubmed.ncbi.nlm.nih.gov/24804334/) gives a different DOI but no target PMID. The separate CommentOn link cannot fill this gap. |

## Reading a row

`pmid` carries the PubMed `MedlineCitation/CommentsCorrectionsList/CommentsCorrections` entry. `RetractionIn` and `ExpressionOfConcernIn` point to notices. `RetractionOf` and `ExpressionOfConcernFor` point back to articles. The normalized `target` and `notice` columns preserve missing identifiers. Lowercase DOIs come from the carrying record’s `ELocationID` and the relation's `RefSource` respectively. The nephrology records lack DOIs in both fields. We matched [B300-P1-008](../broad-0300/broad_0300_dispositions.csv) by PMID and left its earlier DOI unverified. A link alone cannot establish a cause or effect.

The `RetractedandRepublishedFrom` entry on [29075781](https://pubmed.ncbi.nlm.nih.gov/29075781/) points to [30352119](https://pubmed.ncbi.nlm.nih.gov/30352119/). The [earlier follow-up](../../discovery/withdrawn/followup/followup.csv) on RW19101 identifies the former as the cataract article replaced in place and the latter as its notice. We preserve the direction and use those roles for this pair.

We compared endpoint PMIDs and available DOIs and PMCIDs with the [earlier notices](../REPORT.md), [relations](../../relations/), [discovery records](../../discovery/) and index entries at [5f63f5a](https://github.com/rndaom/asthma-audit/tree/5f63f5a07f99bb31b6b92a1850521b234ddac71b). `prior` gives notice row IDs and [withdrawal matches](../../discovery/withdrawn/complete/matches.csv) by `rw_id` prefixed with RW. Identifier matches can miss aliases.

## Asthma relevance

Asthma scope uses the source title, abstract when present, subject headings, keywords and prior review. Thirty-three links concern adjacent respiratory or allergy topics, two have an incidental mention and 43 are other broad matches. We classify explicit respiratory or allergy outcomes as adjacent. The [rat study](https://pubmed.ncbi.nlm.nih.gov/9298529/) is borderline. We included its lung measurement here, although the wider study concerns multiple organs. Air pollution with only cardiovascular outcomes and general COVID-19 disparities remain broad matches. We count respiratory distress in the headings for [33675046](https://pubmed.ncbi.nlm.nih.gov/33675046/) as adjacent. The general COVID-19 title of [35360806](https://pubmed.ncbi.nlm.nih.gov/35360806/) alone provides no such detail.

All three direct asthma records were [previously indexed](../master_notices_audit.csv). IDX-145 is a [preclinical study in mice](https://pubmed.ncbi.nlm.nih.gov/18802477/). EXT-045 concerns asthma control in Algeria. Its current title is unavailable and PubMed assigns both notice and retracted publication types. The earlier self-pair does not resolve the missing partner. For IDX-134 the [meeting record](https://pubmed.ncbi.nlm.nih.gov/24674104/) limits the retraction to **AB67 only** in the relation note. The [notice title](../../relations/markers.csv) identifies airway hyperreactivity in patients with asthma.

Run `python3 research/notices/pubmed-links/check.py` to compare the directed rows with the inventory through this cutoff and verify prior identifiers. Scope and interpretation require reading the records. The [inventory instructions](../../abstracts/pubmed-coverage/README.md) describe source replay.

## Separate recheck of records previously missing text

The [35 recheck batches](../../abstracts/pubmed-recheck/links.csv) requested 6,192 PMIDs from an earlier search and returned 6,191 on 29 December 2026. Their request list is disjoint from the 2,072 batches above. The [separate ledger](recheck.csv) records eight non-erratum links, all from notices to articles. Its page numbers start again at zero. The earlier totals stay fixed.

- All five retractions were already paired in the public reviews. The two COPD trials have different targets and different notices.
- Three expressions of concern had notice records without linked target identifiers at the same [5f63f5a baseline](https://github.com/rndaom/asthma-audit/tree/5f63f5a07f99bb31b6b92a1850521b234ddac71b). Two now supply the reverse directions of the COPD links on pages 284 and 1229 above. The third, [BRD1-074](../reconciliation/broad_only_part1_audit.csv), explicitly links [notice 39367923](https://pubmed.ncbi.nlm.nih.gov/39367923/) to [article 24718781](https://pubmed.ncbi.nlm.nih.gov/24718781/). This adds an identifier to a known notice.

In this ledger `history` compares with the frozen reviews and `reverse_page` refers only to the earlier PubMed ledger. Seven titles indicate respiratory or allergy topics, including allergic rhinitis and loss of smell in chronic rhinosinusitis. The remaining title concerns insulin-producing cells. None identifies a direct asthma outcome. All eight notice records lack abstracts. We checked the PubMed relationships and prior identifiers without reassessing notice reasons or the full articles.

Run `python3 research/notices/pubmed-links/check_recheck.py` from the repository root to verify the recheck inventory, prior references and reverse links.

Errata are excluded here. In particular, [PMID 42561158](https://pubmed.ncbi.nlm.nih.gov/42561158/) has one entry with no partner PMID in the link inventory. The [separate correction ledger](../../abstracts/pubmed-recheck/abstract_targets.csv) preserves all 99 DOI targets.
