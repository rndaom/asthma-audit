# PubMed notice references without a related PMID

The [first 2,072 PubMed batches](../pubmed-coverage/README.md) contain **1,200 references without a related PMID** across 1,171 records. The original link inventory kept one entry per source, relationship and related PMID. It therefore represented the 1,200 references with 1,171 rows. The [reference ledger](references.csv) keeps the position of each entry, including the 29 additional ones.

These references describe what PubMed linked on 29 December 2026. A single journal page can address several papers. One paper can have several notices, and a reference can point to a companion article. The counts cannot establish the number of corrections.

| Relation in the source record | Entries | Source records |
|---|---:|---:|
| ErratumIn | 1,193 | 1,164 |
| ErratumFor | 4 | 4 |
| RetractionIn | 2 | 2 |
| RetractionOf | 1 | 1 |

Of 24 records with more than one entry, 23 have two each. The [Thorax abstract collection](https://pubmed.ncbi.nlm.nih.gov/17905822/) has seven, identifying different abstracts on four printed pages. The 1,200 references contain 1,165 distinct citation strings. Twenty-five entries share 23 of those strings with the [direct-search references](../../relations/unkeyed/README.md). None shares a source PMID with that list. Identical citations alone do not resolve whether the notices address the same material.

## An asthma correction in a review

Seventeen notes mention a dosage error. Fourteen refer to the article text, two to both the text and the abstract, and one to the abstract alone. These labels come from PubMed. We have not established the content or clinical relevance of all 17 corrections.

One [2007 review of butterbur](https://pubmed.ncbi.nlm.nih.gov/17545337/) has an asthma subject heading and no abstract in the retrieved record. The American Academy of Pediatrics' [clarification on page 385](https://doi.org/10.1542/pir.28-10-385) identifies an asthma study summarized on page 235. The review printed grams in place of milligrams, a thousandfold difference in units. This describes an error in the review. It provides no evidence of what participants received or whether any reader acted on the text. We checked the publisher's indexed clarification against the PubMed citation. The clarification's DOI is absent from the PubMed reference itself.

## Checking DOI matches

The references supply 81 distinct DOIs. Seventy-five have no match in the original direct or broad indexes. Four point back to the source record's own DOI, including both `RetractionIn` entries. The [separate notice review](../../notices/pubmed-links/README.md) retains the limitations on those links. The two matches to different records illustrate why we also checked the direction of each link.

* [PMID 26727421](https://pubmed.ncbi.nlm.nih.gov/26727421/) carries `ErratumIn` with the DOI of an earlier [asthma paper](https://www.jci.org/articles/view/79337). The [publisher](https://www.tandfonline.com/doi/full/10.1080/19490976.2015.1105427) identifies the source as an addendum to that paper. The match does not establish a correction to either paper.
* [PMID 28112995](https://pubmed.ncbi.nlm.nih.gov/28112995/) carries `ErratumFor`. The citation and [publisher](https://www.tandfonline.com/doi/abs/10.1080/19491034.2016.1263411) describe an Extra View on [PMID 27203112](https://pubmed.ncbi.nlm.nih.gov/27203112/). We found no correction established by that reference.

The [separate 35-batch recheck](../pubmed-recheck/README.md) includes a notice with 99 DOI targets. Those entries are outside these totals.

## Reproduction

Run `python3 -B research/abstracts/pubmed-unkeyed/references.py` from the repository root. The public check verifies the ledger against the published PMID relationships and recomputes the DOI matches from both indexes. With the original private PubMed cache, add `--xml "$BATCH_DIRECTORY"` to re-read the 703 relevant XML files and check their uncompressed digests. Add `--out PATH` to write a new CSV at an unused path.

`page` starts at zero. `node` starts at one within all CommentsCorrections entries for a record, including unrelated link types. `group_size` counts blank-partner entries with the same source and relation. `ref_sha256` covers the UTF-8 text of RefSource after XML decoding. `locator` retains the citation for repeated groups and dosage notes. The ledger omits the free-text notes. DOI comparison ignores case and removes a final period from the cited identifier. A missing related PMID says only that this field was empty in the saved response.
