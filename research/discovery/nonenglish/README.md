# Additional language searches

The [Europe PMC search](https://www.ebi.ac.uk/europepmc/webservices/rest/search) on 28 December 2026 covered 32 quoted title terms, including Spanish, Portuguese, French, German, Chinese, Japanese and Russian forms. [Exact queries](queries.csv) restrict the first index date through 28 December 2026. This is a title search across all recorded languages. It misses variants and studies whose disease terms appear only in the abstract or body.

| Partition | Records |
|---|---:|
| Direct title or abstract search overlap | 6,676 |
| Additional overlap with the broader search | 16 |
| Outside the broader search | 120 |
| Total | 6,812 |

The broad intersection was 6,692, including all direct hits. The 120 unique source and ID pairs in [records.csv](records.csv) came from explicitly excluding the broad terms. The first request screened for publication notices. The only result, [PMID 42549135](https://pubmed.ncbi.nlm.nih.gov/42549135/), matches the given name Asma in an erratum's author list. The title search gives no evidence that the correction concerns asthma. No new retracted publication, retraction notice or expression of concern was identified.

## What the title review found

- **12 asthma records** include four Portuguese conference reports, a Spanish fact sheet and two papers where the original titles supplied the disease term. These records are not twelve independent studies.
- **Nine uncertain records** include seven wheezing reports without a clear asthma diagnosis in the displayed titles and two conflicting title pairs. The [1989 Swedish skin record](https://pubmed.ncbi.nlm.nih.gov/2593742/) shares its asthma-related original title with [a separate paper from the same issue](https://pubmed.ncbi.nlm.nih.gov/2480497/). A [1954 record](https://pubmed.ncbi.nlm.nih.gov/13186314/) links a Portuguese title about inhaled treatment to a different English conference title. Check journal pages before assigning these records to asthma.
- **99 other matches**, counting the erratum above, include 62 aerospace association titles, seven personal names, two cardiac titles, two hay fever records and 26 unrelated technical or medical terms. Classification concerns what matched the search. Incidental mentions elsewhere remain possible.

## Potential double counting

Two abstracts in the same supplement compare dupilumab and omalizumab for severe allergic asthma. [ID 122, page 68](https://pmc.ncbi.nlm.nih.gov/articles/PMC12806674/) and [ID 227, page 147](https://pmc.ncbi.nlm.nih.gov/articles/PMC12806676/) have separate DOIs. Their XML abstract text spans 3,354 and 3,404 characters after whitespace normalization. Python's SequenceMatcher with autojunk disabled gives 98.93% character similarity. All 66 digit runs match in order, including non-outcome numbers. Ten of twelve normalized author name strings in each record match. Spelling variants can affect that count.

Treat these as potentially overlapping reports before any synthesis. Repeat submissions, revised text or duplicate indexing could explain this pattern. The comparison does not establish publication misconduct, and the two records alone cannot establish independent analyses.

## Language checks and reproduction

The [search field list](https://www.ebi.ac.uk/europepmc/webservices/rest/fields?format=json) exposed no separate original or translated title field. A probe for 哮喘 in TITLE returned [PMID 42751894](https://pubmed.ncbi.nlm.nih.gov/42751894/), a Chinese paper displayed with an English title. Brackets are recorded as a formatting signal only. The language column keeps source codes, including eng on the four Portuguese conference records. The [Spanish fact sheet](https://pubmed.ncbi.nlm.nih.gov/35951847/) also carries eng and the book's start year in Europe PMC. The individual sheet is dated 2025.

For 111 MED records, PubMed EFetch yielded 107 PubmedArticle entries. Nine contained VernacularTitle and 98 lacked it. The other four are marked unavailable for this check. Eight PMC records and one preprint fall outside that lookup. The vernacular and visible term columns report literal matches, not the search engine's tokenization. A blank vernacular term can mean absent metadata or variant spelling. The year field preserves Europe PMC values, with missing years left blank. The two overlap DOIs were recovered from article XML.

Run these scripts sequentially from this directory with Python 3. Each network request is followed by at least 3.2 seconds of rest. No article text is saved.

1. `python3 probe.py` tests title conventions on small samples.
2. `python3 collect.py` gets hit counts and compact outside records. Start with an empty scratch directory for a new snapshot. The bounded one-page retrieval fails if more than 1,000 outside results appear.
3. `python3 vernacular.py` checks original-title fields using one PubMed metadata request.
4. `python3 review.py` joins manual dispositions, checks for ID overlap with available project shards and writes the tables. Unseen identifiers are marked pending.
5. `python3 compare.py` recomputes the supplement comparison in memory from Europe PMC XML.

The query intersections determine the overlap counts. Checks against available project shards are additional safeguards because those inventories can still be in progress. Later search results may differ as metadata is revised.
