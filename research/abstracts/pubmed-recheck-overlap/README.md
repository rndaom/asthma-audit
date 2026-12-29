# Numerical matches in rechecked PubMed records

**Two matches** emerged from the [recheck of 6,192 records](../pubmed-recheck/README.md) that lacked text in earlier Europe PMC selections. Both involve a main article abstract and a [previously screened record](../broad-extra-overlap/coverage.csv). Neither involves a direct-search record.

[Pair locators](pairs.csv) · [Main abstract coverage](coverage.csv) · [Secondary fields](secondary.csv)

## Two comparisons

- The [osteoarthritis study](https://pubmed.ncbi.nlm.nih.gov/41710587/) reports a psychiatric disorder hazard ratio of 1.11 (95% CI 1.04–1.19) and an anxiety hazard ratio of 1.14. The [healthcare use study](https://pubmed.ncbi.nlm.nih.gov/43072991/) gives the same first estimate and limits for the hospital admission rate ratio. Its next estimate, 1.14, concerns nights in hospital. The confidence limits on the second comparison differ.
- The [pneumonia score article](https://pubmed.ncbi.nlm.nih.gov/43148999/) and its [indexed preprint](https://doi.org/10.64898/2026.06.02.26353886) share 21 consecutive numbers, including performance estimates for in-hospital mortality. The preprint record explicitly links to the article. Count these as two versions of one report.

We found no indexed correction for these pairs in the fields checked on 29 December 2026. Other or later changes remain possible. A numerical match alone cannot explain why results coincide.

## Coverage

The 35 PubMed files returned 6,191 records, all articles. [PMID 39757161](https://pubmed.ncbi.nlm.nih.gov/39757161/) was absent. The 322 main abstracts included 196 with numbers, 122 with six or more and 50 with at least one qualifying six-number window (414 starts).

Among the 5,869 without main abstracts, 120 records had 125 secondary fields. We excluded 14 image or figure redirects and two labels ([a figure](https://pubmed.ncbi.nlm.nih.gov/41587483/) and [a comment](https://pubmed.ncbi.nlm.nih.gov/33710748/)). We retained 76 plain-language summaries and 33 publisher fields across 104 records. Four records qualified, with seven starts and no matches.

Adding 322 main abstracts and 104 records with secondary prose to the [earlier 428,699](../nonmed-coverage/README.md) gives **429,125 of 509,346** original broad-only IDs with a text field under the combined rules. That leaves 80,221 without one. A field can contain a short description or a placeholder. Counts describe indexed records, not unique studies.

## Method and replay

We kept the [main screen](../pubmed-overlap/README.md) unchanged. As before, we joined main abstract sections with a space, preserved [secondary section boundaries](../pubmed-other/README.md), removed trailing citation text beginning with the German citation label and used the [frozen six-number rule](../number-overlap/README.md). We compared qualifying streams with one another and with all prior eligible streams through the [non-MED extension](../nonmed-overlap/README.md). Each qualifying record contributed one stream. We kept the longest run per ID pair. Page numbers start at zero. Node, section and token positions start at one, with zero marking an excluded field. Different markup, rounding or order can prevent a match.

Run `python3 -B research/abstracts/pubmed-recheck-overlap/recheck_overlap.py` for the public checks. Full replay also needs the recheck request list and XML files in `$RECHECK` and the retained inputs and outputs from the non-MED replay. Keep the new output private.

```sh
p=research/abstracts/pubmed-recheck-overlap
out=$(mktemp -d)
python3 -B "$p/recheck_overlap.py" --root "$RECHECK" --folder "$NONMED" --core "$CORE" --baseline "$BASELINE" --runs "$RUNS" --other "$OTHER" --out "$out"
```
