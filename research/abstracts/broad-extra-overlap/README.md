# Repeated numbers in 25,000 additional search records

We found **25 new pairs**, including **seven with a direct-search record**. Five of those seven share just six numbers around different measures. The other two appear to be related reports. Neither establishes repetition of a childhood asthma result across independent cohorts.

[Pair decisions and six-number examples](pairs.csv) · [Source links and indexed notices](records.csv) · [Coverage by ID](coverage.csv) · [Frozen page hashes](pages.csv)

## What the asthma references mean

**Pair 8.** The [preprint](https://doi.org/10.21203/rs.3.rs-4488058/v1) describes physician assessment of asthma at age five. The [journal paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12599587/) describes the same sample size of 1,025 CHILD infants, stool at three months and body mass index at age five. The authors overlap in a different order. The 19 shared numbers include estimates for colonisation and body mass index. We found asthma in the journal introduction and maternal asthma in Study Design and Table 1. We could not locate a childhood asthma estimate in either abstract or in the journal article text. The reason for the different scope and the result of any childhood asthma analysis remain unknown.

**Pair 19.** The [preprint](https://doi.org/10.21203/rs.3.rs-3873081/v1) lists asthma among the exposures. The matched estimate concerns ischemic stroke and herpes zoster. The [journal article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13183033/) adds adjusted P values between otherwise matching estimates. Sections 2.2 and 3.3 and Tables 1 and 3 retain asthma as an exposure for the two zoster outcomes. Its absence from the journal abstract alone would give an incomplete picture.

**Pairs 2, 3, 4, 11 and 23.** Several matches include the number 95 for the confidence level. For example, in [one paper](https://pubmed.ncbi.nlm.nih.gov/42582514/) 1.17 (1.13–1.21) is an odds ratio for long sleep and cardiovascular disease. In [the other](https://pubmed.ncbi.nlm.nih.gov/43067379/) it is a hazard ratio for bronchodilator use. Both next estimates are 1.11, but their intervals differ.

## Related records and limits

Of all 25 new pairs, seven have reciprocal preprint links, one has a common DOI stem with explicit version numbers, one is a probable index copy, eight appear related without a verified version link, one shares a registration and seven are short matches between different measures.

* In pair 17, both records give KCT0007286 and describe neonatal phthalates and dermatitis. The [first title](https://pubmed.ncbi.nlm.nih.gov/42019625/) is marked withdrawn. The index gives no separate notice ID. We found no such flag on the [second record](https://pubmed.ncbi.nlm.nih.gov/42217752/) with a different DOI. The reason for withdrawal is unresolved here.
* Pairs 7 and 27 could themselves share a sample. The [glucocorticoid](https://pubmed.ncbi.nlm.nih.gov/40640771/) and [exacerbation](https://pubmed.ncbi.nlm.nih.gov/43126657/) analyses have the same authors, period (2016–2023), sample size (56), mean age and several matching comorbidity percentages. The outcomes differ. Participant overlap cannot be measured from the abstracts.
* Notices reflect the available indexes. Pair 5 includes an [erratum link](https://pubmed.ncbi.nlm.nih.gov/40958161/). Treat the runs as comparisons of the indexed text, without assuming the estimates are current. We used abstracts and bibliographic records, supplemented by version 1 journal XML for pairs 8 and 19 checked against the [file inventory](../../fulltext/broad/files.csv) on 29 December 2026. Author lists missing from the new fields came from the original broad search. No inference about intent follows from a match.

## Coverage

This snapshot uses Europe PMC core pages 00000–00024 on 29 December 2026, with the [broad query](../../../scripts/inventory.py) excluding `TITLE_ABS:asthma*`. The 25,000 source and ID combinations were distinct. Of these, 21,793 had abstract text, 18,571 had numbers, 12,994 had at least six and 4,688 had a qualifying run. There were 37,871 qualifying starts. Missing text on 3,207 records limits the comparison.

* **24,996** occur in the original broad index. None occur in the original direct index. The [first broad screen](../broad-number-overlap/README.md) already covered 817. Of these, 783 had the same normalized numbers and 34 differed. These comparisons include empty sequences, with 11 of the 817 now missing text. Of the 214 qualifying repeats, 13 supplied different sequences.
* **20,983** of the remaining 24,179 original broad records supplied text. The two screens together cover **33,095 of 509,346** original broad-only keys, leaving 476,251 outside the available abstracts in these selections.
* **Four** fall outside both original indexes. MED:40349022 repeats a [date addition](../number-overlap/coverage.csv). MED:43166862, MED:43208050 and PPR:PPR1388219 are separate additions. Only MED:43208050 qualified and none paired.

We compared all qualifying sequences within these pages and against the earlier direct, date and first broad screens. Of 29 distinct pairs, four were already in the [first broad list](../broad-number-overlap/pairs.csv). Pairs 6, 12, 16 and 24 here correspond to 27, 29, 30 and 31 there. The 25 new pairs comprise 16 within these pages, seven with the direct search and two with earlier broad sources. No date addition matched.

## Reproduction

[compare.py](compare.py) reuses the [six-number rule](../number-overlap/README.md) with at least four distinct qualifying decimals. It ignores self-matches, keeps different streams and chooses the longest run per unordered ID pair. Ties use earliest starts in ID order, then source, record and stream hashes. Starts and the example offset within each run are one-based. Stream and run hashes use SHA-256 over normalized numbers joined by single spaces. Numeric normalization can discard distinctions such as equality versus an inequality.

Run `python -B research/abstracts/broad-extra-overlap/check.py` from the repository root to reconcile public IDs, counts, previous pairs, qualifying examples and links. The public data omit abstract text. To repeat the search with retained inputs, use the [first screen's source manifest and caches](../broad-number-overlap/README.md#frozen-coverage-and-limits), the earlier date response and the additional core page directory. The script checks the page hashes, cursor chain and the uncompressed baseline digest. Omit `--manifest` to reuse the verified baseline.

```sh
p=research/abstracts/broad-extra-overlap
out=$(mktemp -d)
python -B "$p/compare.py" --folder "$CORE" --manifest "$MANIFEST" --extra "$ADDITIONS" \
    --baseline "$out/base.gz" --out "$out"
python -B "$p/check.py" --run "$out"
```
