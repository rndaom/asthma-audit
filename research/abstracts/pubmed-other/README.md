# Secondary abstracts and books in the PubMed search

**One pair links two reports of the same COPD trial.** This extension covers 152 articles with secondary prose and 87 book abstracts outside the [main article screen](../pubmed-overlap/README.md). No qualifying pair involved a direct-search record.

[Field ledger](fields.csv) · [Pair and locators](pairs.csv) · [Source inventory](../pubmed-coverage/README.md)

## Walk On!

The [2019 article](https://pubmed.ncbi.nlm.nih.gov/31418811/) and [2020 research report](https://www.ncbi.nlm.nih.gov/books/NBK622631/) describe a 12-month coaching trial. Both give the same enrollment period (July 2015 to July 2017), group sizes (1,358 and 1,349) and participation count (321). The article lists [NCT02478359](https://clinicaltrials.gov/study/NCT02478359).

The article abstract and [fourth abstract section of the report](https://pubmed.ncbi.nlm.nih.gov/42184315/) share ten normalized numbers beginning at token 24 in each stream. Their **as-treated** odds ratios are 0.84 (95% CI 0.65–1.10) for all-cause hospitalization and 0.62 (0.35–1.11) for death. Both report the primary intention-to-treat comparison separately. Count these as one trial. Neither estimate concerns an asthma outcome. The cached article metadata and [selected PubMed links](../pubmed-coverage/links.csv) supplied no correction for this pair. Later or unindexed changes remain possible.

## Coverage on 29 December 2026

Of 372,793 returned records, 372,705 were articles. Of 48,842 articles without main abstract text, 48,656 lacked an `OtherAbstract` field. The remaining 186 had 201 fields. We excluded the 5,320 secondary fields on 4,660 articles already covered by main abstracts.

- The 201 fields comprised 133 publisher fields, 32 plain-language summaries, 27 PIP and nine KIE fields. We removed 29 bare image or figure redirects. [One record](https://pubmed.ncbi.nlm.nih.gov/30318182/) had prose in another field, leaving 158 records.
- We excluded four titles or title translations, one interview label and one illustration legend. We retained 165 distinct fields within 152 records after counting an identical [repeated field](https://pubmed.ncbi.nlm.nih.gov/35701205/) once. We kept short descriptions of study aims. Availability of prose does not guarantee results or a full abstract.
- Of 88 books, [one](https://pubmed.ncbi.nlm.nih.gov/41021711/) lacked abstract text. The other 87 already count toward the source inventory. The original main article totals remain unchanged.

| Source | Records with prose | Any number | Six in one section | Eligible records | Eligible starts |
|---|---:|---:|---:|---:|---:|
| Secondary fields | 152 | 105 | 47 | 7 | 45 |
| Books | 87 | 64 | 31 | 11 | 109 |

We screened each retained `AbstractText` section separately, without language restrictions. The ledger uses the supplied language codes. Some passages tagged as other languages are in English. Section text excludes labels, image markers and selected trailing notices, citation or registration details and acknowledgements. The script records character cutoffs after whitespace normalization. Node and section positions start at one, file numbers at zero. `max_numbers` is the largest token count in a retained section. Joining sections within each field as a sensitivity check adds two starts in [one article](https://pubmed.ncbi.nlm.nih.gov/36627967/) and no newly eligible record.

We used the [previous six-number rule](../number-overlap/README.md) with at least four distinct qualifying decimals. Exactly one section qualified in each of 18 records. We compared them to one another and to all eligible streams from the direct search, date additions, first broad selection, 94 Europe PMC pages and 2,072 PubMed files. We kept one longest match per distinct ID pair. Shorter runs, reordered or rounded results and sequences across section breaks can be missed. Record counts do not measure independent studies.

## Replay

Run `python3 -B research/abstracts/pubmed-other/check.py` to verify the published ledger against the main article coverage. Full offline replay requires the retained inputs and private output directory from the [main article replay](../pubmed-overlap/README.md#reproduction), here called `$RUNS`. Keep the new output private as well.

```sh
p=research/abstracts/pubmed-other
out=$(mktemp -d)
python3 -B "$p/screen_other.py" --root "$PUBMED" --folder "$CORE" --baseline "$BASELINE" --runs "$RUNS" --out "$out"
python3 -B "$p/check.py" --run "$out"
```
