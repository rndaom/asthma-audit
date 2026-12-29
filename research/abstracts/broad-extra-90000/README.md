# Repeated numbers through 90,000 broad search rows

The expanded comparison found **142 new pairs** after accounting for both earlier screens. Of the **44 new pairs involving the direct search**, 42 shared short numerical runs for different measures and two linked related reports. None of these comparisons established repetition of an asthma outcome across independent studies.

[Pair decisions](pairs.csv) · [Record links and indexed notices](records.csv) · [Additional coverage](added.csv) · [Repeated rows](repeats.csv) · [Page hashes](pages.csv)

## What the direct matches capture

* **24.** The [journal article](https://pubmed.ncbi.nlm.nih.gov/33683189/) and [preprint](https://doi.org/10.2139/ssrn.3705284) name the ACCORD study, share authors and describe 1,788 adults selected from 2,235 records. The matched estimate concerns mortality in severe or critical COVID-19. The journal abstract uses an asthma-related word to describe a treatment. We found no explicit version link in the retained metadata.
* **46.** The [preprint](https://doi.org/10.1101/2022.10.09.22280804) identifies the [published study](https://pubmed.ncbi.nlm.nih.gov/38123476/). The 31 shared numbers concern alpha globin and exhaled nitric oxide. The preprint mentions future research on asthma risk. It does not give an asthma risk estimate in this run.
* **5 and 39** match the same two ratios and confidence limits in [a caesarean delivery study](https://pubmed.ncbi.nlm.nih.gov/40348957/). The direct records concern respiratory trends and arthritis. Their own match is already [direct pair 59](../number-overlap/pairs.csv). **22 and 116**, and **84 and 142**, each connect a single broad record to two versions of one direct paper. The corresponding version links are direct pairs 142 and 393. Counting record pairs can overstate the number of distinct comparisons.

## Other informative pairs

**81.** A [breath study](https://pubmed.ncbi.nlm.nih.gov/39767720/) and an [electrocardiography study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12038698/) share 12 numbers for bicycle ergometry, including discrimination, specificity and sensitivity. Both describe 80 participants split 31 and 49 by perfusion findings. Authors overlap and reference 2 of the second article cites the first. A common comparator sample is plausible. The degree of participant overlap remains unverified.

**94.** The [first synthesis](https://pubmed.ncbi.nlm.nih.gov/40220861/) and [second synthesis](https://pubmed.ncbi.nlm.nih.gov/40600829/) share author names and a March 2025 search cutoff. Both report COPD exacerbation hazard ratios of 0.618 (0.462–0.827) against DPP-4 inhibitors and 0.620 (0.526–0.731) against sulfonylureas. The first reports eight studies and an overall hazard ratio of 0.646, the second seven studies and 0.609. Matching subgroups could draw on overlapping evidence. The abstracts do not resolve the subgroup membership or explain the overall difference.

**107.** The [COVID-19 study](https://pubmed.ncbi.nlm.nih.gov/40809227/) gives unadjusted and adjusted mortality hazards for anion gap. The [statin study](https://pubmed.ncbi.nlm.nih.gov/41328992/) gives adjusted odds for two different eye outcomes. Both sequences contain 1.12 (1.09–1.15) and 1.07 (1.04–1.11), both with P below 0.001. The ten matching tokens include two confidence levels and two thresholds.

Across the 142 new pairs, 63 were short matches for different measures, 44 had indexed preprint links, 24 were likely related reports without a verified direct link, four were parallel preprint deposits and five were probable index copies. The remaining two are pairs 81 and 94. The probable copies include three AGR and MED pairs and two pairs of MED records with identical titles and authors and the same DOI suffix under different prefixes (70 and 72).

## Corrections and limits

Europe PMC lists an “Erratum in” link for five records. For two of them, cached PubMed records link the article and notice in both directions. We also checked both correction texts.

* For **76**, [PMID 39394579](https://pubmed.ncbi.nlm.nih.gov/39394579/) links to [PMID 39849399](https://pubmed.ncbi.nlm.nih.gov/39849399/). The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC11755960/) concerns combined respiratory symptoms in supplementary tables. The shared abstract estimates concern COPD.
* For **9 and 19**, [PMID 39696262](https://pubmed.ncbi.nlm.nih.gov/39696262/) links to [PMID 40055629](https://pubmed.ncbi.nlm.nih.gov/40055629/). The [corrected Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11889820/) includes the two gallstone subgroup estimates in the abstract, for men and non-Hispanic Black participants.

For the other three pairs, [10](https://pubmed.ncbi.nlm.nih.gov/36342478/), [28](https://pubmed.ncbi.nlm.nih.gov/36169981/) and [40](https://pubmed.ncbi.nlm.nih.gov/37612697/), we have **Europe PMC index links only**. We could not independently verify those notices or establish their impact on the printed numbers.
REMOVE [10](https://pubmed.ncbi.nlm.nih.gov/36342478/), [28](https://pubmed.ncbi.nlm.nih.gov/36169981/) and [40](https://pubmed.ncbi.nlm.nih.gov/37612697/), lack independent confirmation here. Their impact on the printed numbers is unknown.

We used cached abstracts, author and relationship metadata, the two notices above and the second article in 81. Where the selected source lacked a publication year we used the repository index. We made no new requests. The cache may omit later versions and notices. Identical numbers do not establish the same underlying observations or imply intent. The screen can miss reordered, rounded or shorter sequences. Numeric tokens can include dates, scale names, test thresholds and fragments of decimal commas.

## Frozen scope and reconciliation

On 29 December 2026 we checked Europe PMC core pages 00000–00089 against their saved hashes and cursor chain. We retained the first occurrence of each source and ID combination. **All five repeated rows matched on every saved field**, including abstract text. The 90,000 rows contained 82,053 nonempty abstracts. Deduplication left **89,995 IDs and 82,048 abstracts**. None of the IDs belongs to the original direct search. The 89,983 original broad IDs (82,037 with text), eight [date additions](../number-overlap/coverage.csv) and four additional keys remain separately labeled. The latter are MED:42355741, MED:43166862, MED:43208050 and PPR:PPR1388219. None of the twelve outside the original broad index matched another record under this rule.

| Coverage | First 25 pages | Pages 25–89 after deduplication | Combined |
|---|---:|---:|---:|
| Distinct IDs | 25,000 | 64,995 | 89,995 |
| Nonempty abstracts | 21,793 | 60,255 | 82,048 |
| At least one number | 18,571 | 52,335 | 70,906 |
| At least six numbers | 12,994 | 37,146 | 50,140 |
| Qualifying IDs | 4,688 | 12,833 | 17,521 |
| Qualifying starts | 37,871 | 105,717 | 143,588 |

Of the 3,024 IDs also in the [first broad screen](../broad-number-overlap/README.md), 2,895 had a previously seen normalized sequence and 129 differed. Seventeen of the 3,024 had no text on the 90 pages. These comparisons include empty sequences. We retained earlier variants for comparison. Across the first broad selection and the 90 pages, **91,142 of 509,346 original broad-only IDs** have abstract text, leaving 418,204 outside this text coverage. The [first 25 pages](../broad-extra-overlap/README.md) are part of the 90.

The cumulative search yields 178 unordered pairs. The [25-page list](../broad-extra-overlap/pairs.csv) accounts for 29. All 29 retained their run and stream hashes and positions. In earlier pairs 6, 12, 15 and 24 a newly available copy tied with the original stream. The [149 rows here](pairs.csv) exclude those 29 and include seven earlier broad pairs marked `prior_broad`. This leaves 142 new pairs, comprising 90 within the 90 pages, 44 with the direct search and eight with earlier broad sources. No direct-only pair was added.

## Reproduction

[screen90.py](screen90.py) follows the [earlier rule and tie order](../broad-extra-overlap/README.md#reproduction). A qualifying run includes six consecutive normalized numbers with at least four distinct qualifying decimals. Each pair shows the first qualifying six within its longest match. Starts and offsets are one-based. Page numbers are zero-based and repeated-row positions are one-based. The earlier coverage and pair tables remain frozen.

Run `python -B research/abstracts/broad-extra-90000/check.py` to reconcile the public indexes, coverage, pair membership, example windows and links. To repeat the search from retained inputs, supply the 90 core pages and the baseline from the [25-page replay](../broad-extra-overlap/README.md#reproduction). The script verifies the baseline digest. Raw abstracts are excluded from the repository.

```sh
p=research/abstracts/broad-extra-90000
out=$(mktemp -d)
python -B "$p/screen90.py" --folder "$CORE" --baseline "$BASELINE" --out "$out"
python -B "$p/check.py" --run "$out"
```
