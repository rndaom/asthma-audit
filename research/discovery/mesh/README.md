# PubMed controlled-vocabulary extension

On 2026-12-28 UTC the [PubMed asthma heading](https://pubmed.ncbi.nlm.nih.gov/?term=Asthma%5BMeSH+Terms%5D) returned 154,080 distinct PMIDs. The [MeSH tree](https://meshb.nlm.nih.gov/record/ui?name=Asthma) includes exercise-induced and occupational asthma. Without expansion the parent heading would miss 3,106 records found only through narrower headings. Indexing may be incomplete, delayed, or incidental to the main research question.

## Comparison after both cursors finished

The [complete comparison](counts-complete.csv) uses the [final shard list and hashes](inputs-complete.csv). Of 154,080 PubMed records indexed under the asthma heading, 132,158 matched both search lists, two matched only the direct list, 21,850 matched only the broad list and 70 matched neither. The [gap list](gaps-complete.csv) retains all 21,920 outside the direct list with their broad-search status. Of the 70 absent from both, 68 were indexed only under a narrower heading. One was indexed as a trial, a [pediatric wheezing study](https://pubmed.ncbi.nlm.nih.gov/14557840/) indexed under status asthmaticus.

All 83 retracted articles in this subject search appeared in at least one list. Of the 82 distinct notices linked from those articles, 32 were absent from both searches. A notice missing from the search inventory may already have been checked through a reference or publication link.

## Earlier comparison through 0275

The direct inventory contained 223,698 records including 203,394 distinct MED identifiers. Broad shards 0000 through 0275 contained 299,986 records including 285,160 distinct MED identifiers. [Input hashes](inputs-0275.csv) freeze these files. Only MED IDs were compared to PMIDs. Another source, DOI or version may already represent the same work. The PubMed query used no date cutoff. Europe PMC used a first-index-date cutoff of 2026-12-28. These are separate live indexes.

Of 21,920 PMIDs missing from direct, 2,076 were already in broad and 19,844 were absent from both at this cutoff. The latter include 872 clinical-trial publication types, 353 exercise-induced and 49 occupational asthma records. These groups overlap. A broad search still in progress can account for many gaps. [Counts](counts-0275.csv) describe screening coverage only. [Gaps](gaps-0275.csv) lists every PMID missing from direct with 1 for a broad match and 0 otherwise.

Examples absent from both sets include [bronchial thermoplasty safety](https://pubmed.ncbi.nlm.nih.gov/29496284/), [exercise-induced bronchial obstruction](https://pubmed.ncbi.nlm.nih.gov/30827475/) and [occupational peak flow monitoring](https://pubmed.ncbi.nlm.nih.gov/30864383/). Each PubMed title lacks the literal English string “asthma”. The latter two occur only through descendant headings. These examples establish a search gap. No judgment about their findings follows.

## Retractions

The retracted-publication type and the retraction-link query returned the same 83 PMIDs. Three were missing from direct.

- [2014 meeting proceedings](https://pubmed.ncbi.nlm.nih.gov/24674104/) were absent in broad too. PubMed limits the [notice](https://pubmed.ncbi.nlm.nih.gov/24892183/) to abstract AB67. The notice was present in both inventories.
- A [sleep and multiple disorders study](https://pubmed.ncbi.nlm.nih.gov/32673344/) and [its notice](https://pubmed.ncbi.nlm.nih.gov/42837348/) were missing from both.
- A [COPD treatment study](https://pubmed.ncbi.nlm.nih.gov/36277008/) was in broad. [Its notice](https://pubmed.ncbi.nlm.nih.gov/38124924/) was missing from both. A subject heading alone cannot establish an asthma treatment claim.

The asthma heading intersected with notice or expression-of-concern publication types returned zero. Following the original records' PubMed ESummary links instead yielded [82 distinct notice PMIDs for the 83 records](retractions.csv). All 83 had a link. Thirty-three notice PMIDs were absent from both inventories. Two proceedings records have explicit abstract-only limits. Separate notices are outside the parent denominator. A retraction alone does not establish misconduct.

## Reproduction

Run from this directory with Python 3.10 or later. For the local comparison use only `python -B join.py`. After the broad cursor finishes, `python -B join.py --complete` writes separate files labeled complete. The complete mode requires an exhausted broad cursor. Both modes check shard continuity, record counts and existing input hashes.

For a fresh PubMed snapshot use a clean copy and run `python -B collect.py`, `python -B links.py`, then `python -B join.py` sequentially. [ESearch query log](queries.csv) records terms, translations, UTC retrieval times and counts. [PubMed IDs](pubmed.csv) uses 1 for membership and blank otherwise. [NLM changed the retraction notice label](https://www.nlm.nih.gov/pubs/techbull/ma26/ma26_pubmed_update_MeSH_changes.html) in 2026. The initial legacy label failed query validation and was replaced with the current notice filter.

To stay below the [ESearch limit](https://ncbiinsights.ncbi.nlm.nih.gov/2021/10/05/updated-pubmed-api/), 30 nonoverlapping PMID intervals cover 1 through 45,000,000. Their unique sum equaled the unrestricted parent total. Subsets over 9,999 use separate ranges with recursive splitting. Disagreement with the unrestricted count or duplicate IDs stops collection. No unresolved request errors, missing intervals or unmatched link IDs remained. If the index grows past the upper bound expand the interval limit and rerun in a fresh directory. Cached queries in ignored scratch are for interrupted runs. A new snapshot can differ. No abstracts or article files are collected.
