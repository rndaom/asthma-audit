# Repeated numbers in the broad search

This first pass found **10 pairs connecting a direct record to a broad-only record** and **33 pairs within the broad-only set**. One linked preprint and article share an unresolved count problem. Nine other cross-search pairs match only short runs around estimates and intervals for different measures. None of the 33 broad-only pairs established a repeated asthma outcome across distinct cohorts.

[Pairs and individual reasons](pairs.csv) · [Records and notice links](records.csv) · [Coverage](scope.csv) · [Numerical streams](streams.csv)

## One cohort, one unresolved episode count

In pair 43, the [preprint](https://doi.org/10.1101/2024.03.18.24304483) links to the [journal article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11812910/). The two abstracts share 25 consecutive numbers. Both describe a Buenos Aires cohort after severe respiratory syncytial virus disease. The measured outcome is wheezing and its cost. Asthma appears in the background.

Both abstracts give **429 episodes among 150 children**, median 5 and interquartile range 3–7. The journal Results add a range of 2–11. Table 1 has 150 children with wheezing and 106 without. Tables 2 and 3 independently partition 429 episodes by care setting (105 + 324) and age (177 + 152 + 100).

* With 150 integer counts sorted from low to high, the two central observations must sum to 10 for a median of 5. The minimum total occurs when both equal 5. Even ignoring the quartiles, the minimum is **74 × 2 + 75 × 5 + 11 = 534**. If a median of 4.5 rounded up to 5, the minimum is 533. Allowing a minimum of one episode instead of two still requires 459 at median 4.5.
* With the reported range and an exact median of 5, at most 120 children fit within 429 episodes. Even excluding all 24 reported losses from the 150 hypothetically would leave 126 children, requiring at least 449 episodes at median 4.5.
* Methods include parent reporting and physician assessment. Entry into the cost analysis required at least one physician-diagnosed episode. A broader symptom history, a subset with complete follow-up or only some episodes entering the cost ledger could change the comparison. Results describe the median during follow-up, and the paper distinguishes repeated visits from episodes. We could not identify separate denominators that reconcile the figures.

The cost estimates also depend on which observations enter each mean. Weighting Table 2's hospital and single outpatient visit amounts gives $141.56, consistent with Table 3's age-weighted $141.56. Results attribute $60,729.81 to 105 admissions. At $473.06 each these would sum to $49,671.30. Adding 324 outpatient visits at $34.13 gives $60,729.42, within rounding of the reported total. Using Table 2's **all visits per episode** amounts gives $194.20, against $185.00 in Results. The two setting-specific means including nonmedical expenses give $200.82 against $191.01 overall. At $191.01 across all 429 episodes, the implied mean for 150 children would be $546.29. Table 5 reports $415.99 for wheezing alone.

Those are conditional comparisons. The study estimates some expenses in two stages, reports incomplete family expense information and gives different sample sizes in Table 4. Without the expense denominators, weights and follow-up records we cannot identify the appropriate mean or revise the cost conclusions. The [earlier review](../../fulltext/broad-review-35000/adjudications.csv) examined different Table 1 percentages. The [version inventory](../../discovery/pmc/versions.csv) lists version 1 and the cached publication record has no linked correction. Later changes remain possible.

## Other pairs

* **34–42** share six to eight numbers. In 38, both intervals match, but [temperature and chronic conditions](https://pubmed.ncbi.nlm.nih.gov/36609287/) and [air pollution and allergic symptoms](https://pubmed.ncbi.nlm.nih.gov/37231445/) use different surveys and endpoints. Several surnames coincide, but the accompanying initials differ. In 41 an asthma imaging odds ratio matches a vaccination agreement statistic. Matching printed numbers alone does not establish common observations.
* **1** has matching author names, hospital and sample size, with [separate](https://pubmed.ncbi.nlm.nih.gov/40658649/) [retractions](https://pubmed.ncbi.nlm.nih.gov/30867964/). **2** illustrates why the surrounding text matters. The [retracted COPD trial report](https://pubmed.ncbi.nlm.nih.gov/30419103/) gives intervention and control means of 0.72 and 1.40. The [later report](https://pubmed.ncbi.nlm.nih.gov/31593271/) gives 1.40 and 0.72. Both print a difference of 0.68 with the same limits and P value.
* The other 31 broad-only pairs include 21 indexed preprint links, seven likely reports of the same registered comparison without a verified version link, two pairs of preprint deposits and one parallel journal pair. For 19 and 20 the same registration covers separate treatment comparisons. Each match is within a comparison. For 12 the run begins after differing placebo counts (144 versus 183). A match does not imply that all results agree.

## Frozen coverage and limits

The [broad index](../../../data/broad/summary.json) has 733,039 distinct keys. The 735 original Europe PMC lite pages contain 733,102 rows including 63 repeats and no abstract text. Of the distinct keys, 223,693 also appear in the direct index. Of **509,346 broad-only keys**, the frozen local sources supplied abstracts for **12,112**. The remaining **497,234** lack usable text in this selection. This is a convenience sample enriched for trial registrations, previous table flags and notice reviews.

There were 11,620 keys with numbers, 10,184 with at least six and 2,936 qualifying. The 12,503 distinct within-record streams yielded 22,337 qualifying windows. We compared them with each other and with the [earlier scan](../number-overlap/README.md) of 223,698 direct and 53 date-only records. No date-only record matched. Earlier pairs were excluded. No additional network search was used for this pass.

[screen.py](screen.py) uses the earlier six-number rule, requiring four distinct qualifying decimal values. It reads the cached [trial-link search](../../../data/README.md) and [frozen files](sources.csv) from earlier public literature checks. Europe PMC records match by source and ID, PubMed XML by PMID and article XML by the broad index PMCID. PubMed abstract sections are joined with spaces. Each top-level journal abstract is separate. Identical number streams within a key count once, using trial-link records first, then other Europe PMC records, PubMed and article XML. Alternative streams remain eligible. The longest run wins, then earliest one-based offsets and stream hashes. Hashes cover source bytes or space-separated normalized numbers as labeled. Pairs count records, including versions. Notices reflect available metadata only. Except where specified, the checks stop at abstracts and indexed links.

Run `python -B research/abstracts/broad-number-overlap/check.py` from the repository root to reconcile public indexes, stream counts, pair IDs and the worked calculations. Add `--lite` with the original broad cache directory to check page order, repeats and missing text. To rerun with retained caches, supply a private CSV with `kind,file,sha256` matching the source list, local trial-link and direct pages, and the earlier 53-record response. The repository contains no raw abstracts.

```sh
p=research/abstracts/broad-number-overlap
OUT=$(mktemp -d)
python -B "$p/screen.py" --manifest "$MANIFEST" --extra "$ADDITIONS" --out "$OUT"
python -B "$p/check.py" --run "$OUT"
```
