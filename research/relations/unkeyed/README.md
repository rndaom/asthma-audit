# Erratum citations without a linked identifier

The [row ledger](references.csv) covers all 1,029 “Erratum in” references in the [source file](../unresolved.csv). These belong to 994 original publications. The 998 different citation strings include repeated journal pages. The filing order is preserved. Each source row number counts CSV data records starting at one, excluding the header but including other relationship types.

**32 references have a printed DOI or an explicit metadata link. Another 17 have strong title and citation matches.** The 49 rows cover 46 original publications. Six are already in [actions.csv](../actions.csv) and must not be counted twice. The 980 other references have no assigned PMID or DOI. No correction body or patient outcome was evaluated in this screen.

| Disposition | Rows | Basis |
|---|---:|---|
| keyed_duplicate | 6 | Another link from the same target has the same bibliographic location, a PMID and DOI, and an existing action pair. |
| doi_in_reference | 19 | The citation itself includes a DOI. Transcribed in lowercase, without testing whether it resolves. |
| linked_metadata | 7 | A notice at the cited location explicitly references the target's PMCID in the earlier notice inventories. |
| title_and_citation | 17 | The correction record includes the complete normalized target title and matches the cited location. These are bibliographic leads pending independent confirmation. |
| pmcid_lead_only | 12 | A title or target link supports a matching record, but no correction PMID or DOI was recovered. |
| citation_only_candidate | 12 | The location matched but the link to this target was insufficient. |
| no_local_match | 940 | The parsed location did not match the available correction index. |
| nonstandard_locator | 16 | The reference lacked a standard parseable location, for example a page described relative to an index. |

Eight rows have a PMID as well as a DOI, six duplicates and two title matches. To use only the explicit tier, filter by the **first three statuses**. Identifier columns also hold the exact identifiers of the 17 title matches. [Candidates](candidates.csv) lists the evidence and alternative records separately for each source. Duplicate feeds are not independent confirmations. For example, MED:24332263 and MED:24892183 have a location match but refer to different studies. The latter was not assigned as a correction.

## Trial priority

The highest priority is an asthma word stem in the title together with a clinical trial publication type or a [registry result link](../../registries/links.csv). There are 130 such citations from 127 publications. Two have an explicit metadata link and four have title and citation matches. Four have only a PMCID lead, one has only a location candidate, one has a nonstandard locator and 118 have no local match. Another 36 rows have a trial signal without that title stem. Priority is for triage. Registry associations and trial publication types do not establish that the paper is a primary trial report or that a correction affects its results. A registry background reference alone does not qualify.

## Scope and checks

The direct scan used all 225 pages and 223,698 records identified in [the relationship snapshot](../snapshot.json). It additionally indexed the first 275 cached broad-search pages, 99 locally available PubMed XML files across the notice, registry and clinical collections, and previously reconciled notice metadata. The XML count of 3,742 article occurrences includes duplicates. The [snapshot and counts](summary.json) include digests. The auxiliary files can change as the collections expand.

The matcher compares journal abbreviation, year, volume, first page and issue when both issues are available. It normalizes case and removes punctuation and spacing. Titles must contain the full normalized original title, at least 32 letters or digits, with at most 80 additional characters and a correction heading or publication type. A conflicting recorded target prevents a title-only assignment. No PMID is constructed from a DOI or a page. The screen can miss alternative journal names, article numbers, multiple page locators, short or altered titles and notices outside the indexed feeds. A missing local candidate says nothing about whether a correction exists.

Run `python3 verify.py` here to check source-row coverage, identifiers, classifications and counts against the saved CSV files. With the local archives present, run `python3 extract.py` then `python3 reconcile.py` to rebuild. The first script reads the cached records once, checks the direct-page digest and prepares temporary metadata under scratch. The second joins those records to the bibliographic and registry inventories. Neither script requests external data.
