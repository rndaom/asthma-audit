# Repeated numerical results in additional non-MED abstracts

**658 pairs involve newly covered records.** Two involve the direct search. One compares a paper with its preprint, and the other matches numbers for different outcomes. The pairs involve 1,233 distinct identifiers. Multiple versions of a work can contribute several pairs.

[Pair decisions](pairs.csv) · [Record links](records.csv) · [Coverage by record](coverage.csv) · [Source inventory](../nonmed-coverage/README.md)

## Two direct comparisons

- **7.** In the [vitamin C trial](https://pubmed.ncbi.nlm.nih.gov/24838476/), 40% is the control group frequency of wheezing in infancy. The [carnitine preprint](https://doi.org/10.2139/ssrn.3857663) describes a roughly 40% reduction for severe COVID-19. The first reports a risk ratio and the second an odds ratio, both 0.56 (95% CI 0.33–0.95), P = 0.03.
- **280.** The [particle exposure article](https://pubmed.ncbi.nlm.nih.gov/34678637/) and [preprint](https://doi.org/10.21203/rs.3.rs-569549/v1) have reciprocal version links. The shared sequence concerns COVID-19 severity and mortality. The article lists asthma among comorbidities.

## What the other matches mean

| Evidence | Pairs |
|---|---:|
| Preprint explicitly linked to the matched article, including pair 280 | 435 |
| Two preprints linked to a common publication | 16 |
| Possibly related preprint and paper without that exact link | 145 |
| Possibly related preprints without a common indexed target | 36 |
| Related abstract and article | 7 |
| Parallel index entries or reports | 4 |
| Shared method | 1 |
| Short runs with different meanings, including pair 7 | 13 |
| Unresolved severe COPD comparison | 1 |

**16.** The [2019 study](https://pubmed.ncbi.nlm.nih.gov/31694093/) and [2021 preprint](https://doi.org/10.21203/rs.3.rs-312327/v1) give the same estimate for severe COPD and sleep apnea despite different reported sample sizes. The [later article](https://pubmed.ncbi.nlm.nih.gov/34983482/) cites the earlier study. The exact comparison is under separate review. No inference about participant overlap or the cause of the match follows from the numbers.

**3, 8 and 525.** A thesis and article share laboratory density thresholds in pair 3. In pair 8 both records name the Honolulu Heart Program, and one specifies the stroke-free subset. In 525 the Norwegian registry reports give 45,656 and 45,701 service users. Overlap of methods or a source population does not establish identical analytic samples.

**448 and 471.** In 448 the preprint points to [34720310](https://pubmed.ncbi.nlm.nih.gov/34720310/), a parallel record discussed in [PubMed pair 31 for files 120–359](../pubmed-overlap/README.md#files-120-to-359-on-29-december-2026). In 471, [the preprint](https://doi.org/10.1101/2021.10.20.21265299) shares a title and author names with [36490283](https://pubmed.ncbi.nlm.nih.gov/36490283/), but the indexed link points to [35537788](https://pubmed.ncbi.nlm.nih.gov/35537788/), a differently titled report. We retain the link as supplied.

Thirteen matched records carried indexed erratum links. The [correction in pair 99](https://pmc.ncbi.nlm.nih.gov/articles/PMC8009240/) concerns the participant count and units, outside the matching run. See the [earlier review](../pubmed-overlap/README.md#files-120-to-359-on-29-december-2026). We did not resolve every notice's impact. Missing links, unindexed updates and different publication histories remain possible.

## Coverage and method on 29 December 2026

Of 12,255 distinct identifiers, 12,251 belong to the original broad-only search. Of these, 2,377 repeat earlier texts with identical normalized numerical sequences. Our check includes the [first selection](../broad-number-overlap/streams.csv) and [pages 0–24](../broad-extra-overlap/coverage.csv), [25–89](../broad-extra-90000/added.csv) and [90–93](../broad-extra-94000/coverage.csv). We retained repeat rows in coverage and excluded their streams from the additions.

A nonempty abstract field may be a placeholder, as in [PMC7163517](https://pmc.ncbi.nlm.nih.gov/articles/PMC7163517/). Of the **9,874 new broad-only fields**, 8,883 contain numbers and 6,900 contain at least six. The [original matching rule](../number-overlap/README.md) yielded 14,265 qualifying starts in 1,613 records. Four further preprints fall outside both searches and the 53 date additions. PPR1388219 was already covered. Of the three additional preprints, only PPR1267679 qualified (eight starts). None of those four contributed a pair.

We compared new qualifying sequences against each other and all prior qualifying streams. Of the matches, 563 involve the main PubMed screen, 32 the 94 Europe PMC pages, 12 the first broad selection, two the direct search and 49 two new records. No pair involved the secondary or book screen. The longest run per distinct ID pair is retained, with one-based positions and hashes of space-separated normalized values. Different signs, markup, order and rounding can change detection.

The decision ledger uses indexed version links, numerical runs, titles, author metadata and abstract context. Five indexed pairs share a DOI. For uncertain relationships the similarity columns are descriptive. Title similarity compares ordered lowercase alphanumeric tokens with the standard sequence matcher. Term overlap divides the intersection of distinct abstract terms by their union. Name tokens count shared lowercase first terms in comma-separated author entries. Abbreviations, group authors and name collisions limit these checks. Neither similarity nor a common identifier in an index verifies a study's methods or participants. Source links identify the matched records. Missing dates in five summaries were filled from the original broad index.

## Reproduction

Run `python3 -B research/abstracts/nonmed-overlap/check.py` to verify the published counts, IDs and links. For full offline replay, retain the projected pages, the [PubMed comparison inputs](../pubmed-overlap/README.md#reproduction) and the [secondary comparison output](../pubmed-other/README.md#replay). Keep replay outputs private.

```sh
p=research/abstracts/nonmed-overlap
out=$(mktemp -d)
python3 -B "$p/screen_nonmed.py" --folder "$NONMED" --core "$CORE" --baseline "$BASELINE" --runs "$RUNS" --other "$OTHER" --out "$out"
python3 -B "$p/check.py" --run "$out"
```
