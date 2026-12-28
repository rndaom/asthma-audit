# Finding editorial notices from the article side

An asthma article can carry a link to a journal warning even when its own title and publication types give no warning. The journal notice can also lack any searchable mention of asthma. [The original flag analysis](../notices/reconciliation/screen_flag_analysis.md) identified four such missed target records and a separate indexing gap. This supplement tests those predictions on the direct Europe PMC core feed, including records with `isOpenAccess=N`.

## Snapshot

The direct search reached the end of its cursor on 28 December 2026 at 19:40:12 UTC. Its 225 pages, including the empty final page, returned all 223,698 distinct records in the search count. Europe PMC marked 181,594 records N for open access and 42,104 Y. Of these, 19,370 contained some type of link, including ordinary commentary.

- Fourteen expression-of-concern pairs were identified. Ten target articles scored zero. Six of those had no endpoint in the structured crosswalk, including three marked N. Eight notices were found solely from the article side of this snapshot.
- All 146 identified retraction pairs had a match on at least one endpoint. One retraction and republication pair was counted separately. Five update links ended in versions headed WITHDRAWN.
- There were 1,186 erratum pairs. Another 1,039 references lacked a partner ID, including 1,029 erratum references, nine retraction references and one republication reference. Eight of those nine had a known carrying record. The ninth is the hyaluronic acid notice discussed below.

## Five controls

All four predicted relationships are present **on the target itself**. Each target still scores zero under the original classifier. See [the five checks](watch.csv) and [the endpoint pairs](actions.csv).

| Target PMID | Linked PMID | Result |
| --- | --- | --- |
| [30688986](https://pubmed.ncbi.nlm.nih.gov/30688986/) | [33464281](https://pubmed.ncbi.nlm.nih.gov/33464281/) | Retraction and republication, separate from an ordinary retraction |
| [32065213](https://pubmed.ncbi.nlm.nih.gov/32065213/) | [39501750](https://pubmed.ncbi.nlm.nih.gov/39501750/) | Expression of concern |
| [24988374](https://pubmed.ncbi.nlm.nih.gov/24988374/) | [33258681](https://pubmed.ncbi.nlm.nih.gov/33258681/) | Expression of concern |
| [23251336](https://pubmed.ncbi.nlm.nih.gov/23251336/) | [39423182](https://pubmed.ncbi.nlm.nih.gov/39423182/) | Expression of concern |
| [33550651](https://pubmed.ncbi.nlm.nih.gov/33550651/) | None in this feed | Inhaler counselling meta-analysis. The [publisher deposit at Crossref](https://api.crossref.org/works/10.1155/ijcp/9893825) identifies a [retraction](https://doi.org/10.1155/ijcp/9893825) of DOI 10.1111/ijcp.14077 dated 15 December 2026. The Europe PMC core record still has no corresponding relationship. |

These are deliberately selected controls. Four recoveries out of five cannot estimate sensitivity across the literature.

## Additional expressions of concern

These six pairs have no endpoint match in the four structured history tables listed in [snapshot.json](snapshot.json). Each target scores zero and carries the link. Each notice was also checked separately against the original. A journal concern documents uncertainty. It cannot by itself establish who was responsible, whether there was intent or whether every result failed. “Additional” refers only to this crosswalk. All notices were public.

| Original | Notice | What the public evidence supports |
| --- | --- | --- |
| [Areca pollen and emergency asthma hospitalization in eastern India, 19295234](https://doi.org/10.1159/000205576) | [Karger, 41231741](https://karger.com/iaa/article/187/1/101/938924/Expression-of-concern-Clinico-Immunochemical) | Direct asthma study. The publisher and editor identified partial duplication of immunoblot lanes in Figure 3. The authors reported that the original data were unavailable for review. The notice does not establish fabrication of the hospitalization counts. Use the journal's online date of 13 November 2025, as the [Crossref article record](https://api.crossref.org/works/10.1159/000205576) assigns the concern the original 2009 date. |
| [Infant feeding and allergic disease, 9144119](https://pubmed.ncbi.nlm.nih.gov/9144119/) | [JPGN, 27457779](https://pubmed.ncbi.nlm.nih.gov/27457779/) | The five-year report includes asthma. The journal issued an expression of serious concern in 2016. The [earlier case review](../enforcement/canada.md) already discusses this study and distinguishes the earlier committee investigation. No retraction is implied. Both Europe PMC endpoints identify each other even though the [Crossref article record](https://api.crossref.org/works/10.1097/00005176-199704000-00005) lacked an update link. The index verifies the notice and target only. |
| [Airway smooth muscle and caveolin-1, 21199324](https://pmc.ncbi.nlm.nih.gov/articles/PMC3822954/) | [J Cell Mol Med, 42152602](https://pmc.ncbi.nlm.nih.gov/articles/PMC13184379/) | Preclinical airway mechanism. The journal reported bands duplicated from a prior paper and evidence of splicing in Figure 1A. Authors cooperated and supplied some supporting data that did not correspond to the published images. |
| [Smoke residues, 24489722](https://pmc.ncbi.nlm.nih.gov/articles/PMC3906039/) | [PLOS ONE, 37535599](https://pmc.ncbi.nlm.nih.gov/articles/PMC10399728/) | Experimental exposure study. The editors could not fully resolve questions about smoking machine operation, maintenance, records and particle measurements. The authors described available protocols, repair records and some underlying data. |
| [miR-302e and allergic inflammation, 29748238](https://pmc.ncbi.nlm.nih.gov/articles/PMC6435536/) | [Bioscience Reports, 38606536](https://pmc.ncbi.nlm.nih.gov/articles/PMC11016530/) | Cell study. The journal flagged possible overlap of GAPDH and RelA images in Figures 4D and 4E with Figure 3A of [another article](https://doi.org/10.3727/096504018X15201099883047). The notice raises a question about image reuse without identifying intent. |
| [Tranilast in rat brain ischemia, 30548101](https://pmc.ncbi.nlm.nih.gov/articles/PMC6440572/) | [Clin Transl Sci, 34322998](https://pmc.ncbi.nlm.nih.gov/articles/PMC8504838/) | Incidental asthma reference. The journal reported inappropriate Western blot manipulation, questioned qPCR results and did not receive the raw data by its deadline. This was a stroke experiment. |

The remaining pairs include four targets with separate retraction links. Two of these, [35004022](https://pubmed.ncbi.nlm.nih.gov/35004022/) and [35155021](https://pubmed.ncbi.nlm.nih.gov/35155021/), are non-asthma case reports already in the master as IDX-081 and IDX-080. Count editorial events separately from unique studies and avoid treating historical concerns as a count of outstanding concerns.

## Withdrawal and retraction checks

[PMID 19553283](https://pubmed.ncbi.nlm.nih.gov/19553283/) is a retraction concerning hyaluronic acid and bronchoconstriction in asthmatics. Its Europe PMC “Retraction of” entry has no target identifier and cites its own DOI. [Crossref](https://api.crossref.org/works/10.1177/1753465809339327) gives that same DOI on both sides of Retraction Watch record 2658. This supports a retraction record without a separately identified target. The reason remains unverified. It already scored one, so it is outside the four missed controls.

No dedicated withdrawal relationship appears in [the observed types](types.csv). [Withdrawn versions](withdrawn_updates.csv) select update links where the later title starts with WITHDRAWN. Two later versions without their own matches in the four structured history tables are [childhood wheeze and cow's milk avoidance](https://pmc.ncbi.nlm.nih.gov/articles/PMC10680424/), withdrawn as outdated, and [epilepsy education](https://pubmed.ncbi.nlm.nih.gov/20927739/), outside the asthma focus. An update to a withdrawn version does not classify every earlier version as retracted. The wider [marker list](markers.csv) is for review only. It includes withdrawal of medication and [withdrawn behavior](https://pubmed.ncbi.nlm.nih.gov/8952183/).

## Method and limits

[relations.py](relations.py) reads the cached [Europe PMC REST](https://europepmc.org/RestfulWebService) core pages in cursor order, checks page continuity and retains the first record for each source and ID. It uses the original classifier unchanged. Each typed relationship is oriented from the affected work to the notice or later version. Identical event, target and linked record triples collapse across directions. `cached_link_from` records which endpoints actually supplied the link. Blank access and classifier fields mean the endpoint was outside this snapshot. N is an index flag and does not establish that the article cannot be read free of charge.

[Actions](actions.csv) and [summary](summary.csv) cover identified editorial links. [Versions](versions.csv) keeps updates, republications and reprints separate. [Unresolved references](unresolved.csv) retain the carrying record and role where no partner could be keyed. They count references, never inferred pairs. Ordinary comments, preprint links and other excluded types remain in the type counts. The lexical screen adds candidates beyond formal relationship types. Neither an erratum nor a title keyword implies misconduct. Errata have not all been adjudicated.

History columns crosswalk both endpoints to the [notice master](../notices/master_notices_audit.csv), [unmatched review](../notices/reconciliation/reconciliation_master.csv), [flag-zero review](../notices/reconciliation/notice_zero_master_audit.csv) and [registry publication notices](../registries/publication-notices.csv). An asterisk marks an identifier in a related-record field. Registry labels identify the source PMID. Matching uses namespaced identifiers plus exact lowercase DOI and PMCID when available on cached records. Absent endpoints have only their source and ID for lookup. A hit on either endpoint need not mean the exact relationship was reviewed. A blank can reflect coverage, a different identifier or a different snapshot. Narrative reports are checked separately.

Pair counts can overstate scope even when the link is genuine. The [2014 meeting notice](https://pubmed.ncbi.nlm.nih.gov/24892183/) points to an entire [meeting collection](https://pubmed.ncbi.nlm.nih.gov/24674104/). As documented at IDX-134, only abstract AB67 is affected.

## Reproduction

From the project root with the original direct core cache and history files available, run the commands below. The digest in [snapshot.json](snapshot.json) covers concatenated uncompressed page bytes in cursor order. Fresh queries can produce different pages even with the same first-indexing cutoff. The published CSV tables alone suffice for the second command.

```sh
python -B research/relations/relations.py --pages 225
python -B research/relations/verify.py
```
