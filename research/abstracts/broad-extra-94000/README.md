# Repeated numbers through 94,000 broad search rows

The last four saved pages added **19 pairs**, five involving a direct record. Four of the five share short runs across different measures. The fifth links two diabetes reports that may draw on the same participants. The first mentions asthma as a topic for future study. None of the five establishes reuse of an asthma result in independent studies.

[Pair decisions](pairs.csv) · [Record links](records.csv) · [Added coverage](coverage.csv) · [Repeated rows](repeats.csv) · [Page hashes](pages.csv)

## What repeated

**Pair 9.** The [2024 report](https://pubmed.ncbi.nlm.nih.gov/38476498/) and [2025 report](https://pubmed.ncbi.nlm.nih.gov/40281848/) share three author names and describe 400 patients with type 2 diabetes in two Malaysian hospitals. Both compare 200 patients per group over one year. Both abstracts report HbA1c decreases of 3.59% and 2.17% and intervention blood pressure changes of 9.29 and 7.58 mmHg. The six matching numbers include two P thresholds.

The first abstract describes two visits. The second describes an initial visit and two follow-ups, reports 143 control and 156 intervention completers, and adds medication costs. The reported cholesterol changes also differ (0.87 and 0.13 mmol/L). The abstracts do not resolve participant overlap, analysis populations for each estimate or the reason for the cholesterol difference. We would avoid counting these estimates as independent without checking enrollment and follow-up details.

**Pairs 2, 14 and 15.** The [same record](https://pubmed.ncbi.nlm.nih.gov/40109423/) matches two asthma admissions studies and a sleep study. The two admissions studies also match each other in [direct pair 104](../number-overlap/pairs.csv). The overlap involves common ratios and confidence limits for different exposures. **Pair 7** repeats a match already seen with the preprint in [pair 99 of the earlier screen](../broad-extra-90000/pairs.csv). The preprint and article are linked in pair 8 here.

Across all 19 pairs, nine were short matches between different measures. Six had reciprocal preprint links in Europe PMC. Three more (11–13) appear to be related reports based on author overlap, study setting and matching samples or estimates. We found no explicit version link for these three in the retained records. Pair 9 remains a possible shared sample. The 33 records had no indexed erratum, retraction or concern link in the fields checked. This offline comparison cannot exclude later changes or establish intent.

## Coverage on 29 December 2026

All 3,998 added IDs belong to the original broad-only index. The two repeated rows at the start of page 92 matched every retained field of their page 91 counterparts. We kept the first occurrence. [The source inventory](../broad-coverage/README.md) records seven repeats across all 94 pages.

| Measure | Pages 90–93, deduplicated | All 94 pages, deduplicated |
|---|---:|---:|
| IDs | 3,998 | 93,993 |
| Nonempty abstracts | 3,721 | 85,769 |
| At least one number | 3,229 | 74,135 |
| At least six numbers | 2,364 | 52,504 |
| Qualifying IDs | 827 | 18,348 |
| Qualifying starts | 6,620 | 150,208 |

Of 141 added IDs also in the [first broad selection](../broad-number-overlap/README.md), 133 had a previously seen number sequence and eight differed, including one without abstract text here. Earlier streams remain available for comparison. Of the cumulative abstracts, 85,758 are from the original broad-only index, seven from date additions and four from outside both. Combining the first selection and these 94 pages gives abstract text for **94,723 of 509,346** original broad-only IDs.

## Reproduction

We retained the [earlier rule](../broad-extra-overlap/README.md#reproduction) of six consecutive normalized numbers with at least four distinct qualifying decimals. The screen compares new streams with each other, the [first 90 pages](../broad-extra-90000/README.md), the initial broad selection, direct search and date additions. Each of the 19 matches has exactly one newly added ID. Fourteen involve another record on the first 90 pages. The 178 earlier pairs stay frozen, giving 197 cumulative pairs involving these pages. Pages are zero-based. Repeated-row positions, stream starts and offsets are one-based. Each pair gives the first qualifying six within its longest match. Differences in rounding or order can defeat this screen.

Run `python3 -B research/abstracts/broad-extra-94000/check.py` to reconcile the public files. To repeat the search with the retained pages and [earlier baseline](../broad-extra-overlap/README.md#reproduction), use the following commands. Raw abstracts are excluded from the repository.

```sh
p=research/abstracts/broad-extra-94000
out=$(mktemp -d)
python3 -B "$p/screen94.py" --folder "$CORE" --baseline "$BASELINE" --out "$out"
python3 -B "$p/check.py" --run "$out"
```
