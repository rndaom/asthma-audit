# Recovering estimates lost after inequality signs

The original screen missed 4,625 ratio estimates in 1,960 records. Of these, 21 estimates in 20 records have reversed limits or fall outside their printed limits even after allowing for rounding. Fifteen of the 21 comparisons concern asthma directly, five concern related conditions and one occurs in a paper with only an incidental asthma mention. An abstract and a table can disagree while the table itself is coherent.

## What changed

A less-than sign in a result such as `P &lt; 0.01` can precede an entire sentence and then the next section heading. The [original text extraction](../../../scripts/inventory.py) decoded the sign and removed everything through the next `>` as if it were one formatting tag. The [second extraction](../significance/check.py) strips tag-shaped sequences before decoding text. Both extractions use the same [ratio pattern and rounding rules](../../../scripts/screen.py).

We replayed 225 pages covering all 223,698 direct records. Text changed in 24,279 of 185,293 nonempty abstracts. We matched every original occurrence within its record by label, printed values and classification, including repeats. All 27,967 original occurrences were retained. In all 20 newly flagged records the omitted section started at a less-than sign in a P value and ran through the end of a subsequent tag.

| What is counted | Original | With recovery |
|---|---:|---:|
| Ratio estimates with 95% limits | 27,967 | 32,592 |
| Records contributing an estimate | 10,340 | 11,482 |
| Estimates flagged | 97 | 118 |
| Records with a flag | 80 | 99 |

One preprint, [PPR261465](https://europepmc.org/article/PPR/PPR261465), already had a flag on another comparison. Of the added estimates, 4,604 passed this narrow check. Eleven were above both limits, six below both and four had reversed limits. These are occurrences in records. Reviews, preprints, translations and later versions can repeat one study. This comparison does not measure the prevalence of errors in asthma research.

## Source review

The [review](review.csv) gives a source and locator for each added flag. For 12 we could compare the body of the paper, for one an indexed manuscript excerpt and for eight only the abstract. The [version comparison](../../intervals/33610780.md#ppr261465--a-preprint-discrepancy-absent-in-the-journal-article) includes both the original preprint table and its journal counterpart. These levels describe individual comparisons. The linked action field records comments or corrections found in the saved records. An empty search for such links cannot rule out another version or an unindexed correction. We did not resolve the content of the erratum linked to [PMID 22397465](https://pubmed.ncbi.nlm.nih.gov/22397465/).

* [Provider adherence, Table 3](https://library.idc.edu.ph/wp-content/uploads/2026/01/a-pilot-study-to-improve-provider-adherence.pdf#page=4) gives 1.85 with limits 1.61–2.13. The [abstract](https://pubmed.ncbi.nlm.nih.gov/37499439/) gives 8.52–14.54 for the same estimate. The table limits agree with the reported standard error.
* [Milk intake, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7614013/) gives 1.334 (1.287–1.382) after adjustment for age, sex, smoking, alcohol and body mass index. The abstract presents the rounded limits in reverse order. The Results text gives them in ascending order.
* In [inhaler technique, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4075912/), the income row and device row share limits of 1.35–1.85. The income estimate is 2.67. In [asthma self-management, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11543570/), the adjusted duration estimate 0.44 is below both limits (1.04–1.26). In [pediatric follow-up](https://pmc.ncbi.nlm.nih.gov/articles/PMC8328289/), the secondary time comparison in Results repeats the abstract's 1.93 (0.82–1.45). The published figures alone cannot establish replacement estimates. [Checks against the sample sizes and group counts](../../replications/self-management/README.md) examine all three comparisons.

## Reproduction

Run both commands from the repository root with Python 3. No downloads are required.

```sh
python3 -B research/abstracts/markup-recovery/check.py
python3 -B research/abstracts/markup-recovery/test_recovery.py
```

The public check joins [page counts](pages.csv) against the [direct index](../../../data/direct/summary.json) in order, checks positions and rounding classifications in [added estimates](added.csv), and requires a one-to-one match with the reviewed flags. Page numbers start at zero. Positions start at one in the revised extraction within each record. When identical occurrences repeat, earlier matches satisfy the original count first. The added position identifies the unmatched occurrence by this convention.

To reproduce extraction as well, append `--cache PATH` to the first command. PATH must contain the original direct search's compressed JSON pages and matching metadata in the [inventory format](../../../scripts/inventory.py). The script checks the cursor chain, record order, archived extraction and exact output bytes. The page hashes cover the decompressed JSON arrays. Raw abstracts are excluded from the repository. A new search can return different records or text.

This recovery keeps the original exported screen intact. It covers only the existing ratio pattern. Other formats, missing abstracts, incorrectly labelled measures and incorrect values within their limits can all escape it. The [adjacent significance check](../significance/README.md) already used the revised text handling and has separate inclusion rules.
