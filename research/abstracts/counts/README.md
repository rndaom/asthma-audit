# Do the counts match the percentages?

The strongest finding is a [COVID-19 review that used deaths as its denominator](mortality.md). It described 107 out of 160 as mortality among asthma patients taking inhaled steroids. Those 160 people were everyone who died in both groups. Its plot also counts one cohort alongside two of its own subgroups. Other flags had simpler explanations. For example, a stroke abstract gives a count equivalent to 79.31% next to 2.6%. The table supports 2.6%.

## Scope

The Europe PMC snapshot through December 28, 2026 contained 223,698 distinct source and ID combinations. Of those, 185,293 had abstract text and 2,730 had at least one count and percentage in the formats checked. Of 5,903 triples, 5,469 fit the printed precision, 343 missed by less than one percentage point beyond the rounding allowance, and 91 in 80 records met or exceeded that threshold. Of those 91, 47 in 41 records had “asthma” in the title. A record can mention asthma incidentally or overlap another study.

[Record-level review](review.csv) covers all 91 flags in 80 records. Each position links back to the source, ID and position in flags.csv. The ten detailed examples below were selected in the first pass for large gaps, clinical relevance or the opportunity to compare different parts of the report. We then read the remaining 77 flagged passages in context, consulting public tables and articles where indicated. Abstract-only assessments use the indexed Europe PMC text, with links for verification. They leave the original typesetting, translations, eligibility criteria and underlying data unverified. These counts cannot estimate an error rate or establish intent.

| Disposition | Records | Flags | Meaning |
|---|---:|---:|---|
| documented | 1 | 1 | The review's own plot identifies the wrong denominator for mortality. |
| reconciled | 11 | 13 | A second source or a different section explains the figure. |
| qualified | 5 | 8 | Weighting, rounded means, uncertainty terms or lower bounds explain the apparent mismatch. |
| possible | 24 | 29 | A specific explanation remains tentative. |
| duplicate | 1 | 1 | Preprint and journal report share the same discrepancy. |
| unresolved | 38 | 39 | Evidence reviewed cannot establish which figure or interpretation to use. |

## Reconciled numbers

- [Stroke cohort, abstract and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6601683/) · PMID 31317041, positions 2 and 4. For ischemic stroke, the control count of 93,079 out of 117,364 gives 79.31%. The table gives 3,079 or 2.62%. The asthma count of 922 out of 117,364 gives 0.79%. The table gives 2,849 or 2.43%. The 922 belongs to hemorrhagic stroke in controls. Both printed percentages agree with the table. This does not validate the adjusted analysis.
- [Guadalajara, English abstract](https://pubmed.ncbi.nlm.nih.gov/27174756/) · PMID 27174756, position 2. The monosensitized count of 47/186 gives 25.27%. Indexed text of the [Spanish journal PDF](https://revistaalergia.mx/ojs/index.php/ram/article/download/184/265#page=1) gives 4/186, which rounds to the printed 2.2%. Direct download returned a landing page, so the page image was not verified.
- [Beijing survey, English abstract](https://pubmed.ncbi.nlm.nih.gov/23663334/) · PMID 23663334, position 3. For boys, 345/1,790 gives 19.27%. The indexed [Chinese issue summary](https://bi-dmp-cs.yiigle.com/cn/toc/15488) gives 345/7,190 or 4.80%. Subtracting 6,323 girls from 13,513 respondents also gives 7,190. With 152 girls affected, an uncorrected Pearson comparison gives the reported χ² of 54.446 using 7,190 boys, versus 690.391 using 1,790. This checks arithmetic only, without assessing survey design.
- [Mobile sensor study, abstract and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC6716491/) · PMID 31518318, positions 5 and 6. The abstract gives 4/17 and 3/17 for 29% and 21%. The fall group had 14 participants, equivalent to 17% of 83. Using 14 as in the Results gives 28.57% and 21.43%. The percentage may have been copied into the count field.

## Plausible explanations with remaining uncertainty

- [CHICAGO report, C6](https://www.ncbi.nlm.nih.gov/books/NBK613524/) · PMID 40238951, position 1. The six-month completion claim gives 263/373 or 70.51% alongside 63%. The [journal article, Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10461791/) reports at least one primary outcome for 76 + 82 + 78 = 236 participants, or 63.27%. A digit transposition is plausible. Visit completion and having one outcome could differ.
- [Montelukast study, English abstract](https://pubmed.ncbi.nlm.nih.gov/15858257/) · PMID 15858257, position 6. Placebo participants with no protection are given as 27/42 or 84.4%. The fraction gives 64.29%. Placebo categories sum to 4 + 1 + 27 = 32, consistent with 72 total minus 40 treated. Then 27/32 gives 84.4%. A separate check of complete protection gives crude odds ratio (25 × 28)/(15 × 4) = 11.67, different from the nearby 1.87. The analysis, timing and contrast are needed to determine comparability. Do not substitute this calculation for a treatment effect.
- [Emergency discharge survey, Results](https://pubmed.ncbi.nlm.nih.gov/38627029/) · PMID 38627029, positions 5 and 6. Only 61 of 66 sites submitted documents. The printed ratios 50/66 and 11/66 give 75.76% and 16.67%. Using submitted documents gives 81.97% and 18.03%, close to the printed 81.9% and 18.0%. The first requires truncation instead of ordinary rounding. The intended denominator needs confirmation.
- [Pregnancy and wheeze, abstract, Results and Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC4606262/) · PMID 26500933, positions 2 and 3. Both improvement and stable symptoms appear as 2/26 with 15%. Each fraction gives 7.69%. Discussion reports four improved, consistent with 15%. With 18 worse, four stable would complete the group if the categories are exhaustive. The stable count remains inferred.

## Unresolved discrepancies

- [Allergic asthma cohort, abstract, Methods and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC12535299/) · PMID 41111549, position 4. Well-controlled asthma is given as 319/552 or 60.7%. This gives 57.79%. The other denominator of 522 in the Results gives 61.11%. Category counts of 319, 217 and 16 sum to 552, while the published percentages sum to 102.9%. The complement of the partly controlled group, 335/552, gives 60.7%. That coincidence cannot establish how the analysis coded the groups. A corrected frequency table and the grouping used in the adjusted analysis would resolve this.
- [Dupilumab extension, publisher abstract](https://www.sciencedirect.com/science/article/pii/S1081120622019123) · PMID 36356712, position 2. The reported subgroup size of 61/187 is 32.62% against 48% printed. This describes subgroup membership. It does not measure response. The subgroup table and eligibility counts are needed before choosing a denominator.

## Reproduction and limits

Run `python -m unittest -v` and `python counts.py` here with the original 225 pages and matching metadata in the repository's `.local/direct` directory. The script reads one page at a time, checks page sequence and sizes, and deduplicates by source and ID. See [summary.json](summary.json) for the query and snapshot endpoint. Live search results may change.

[flags.csv](flags.csv) gives zero-based page and character offset after HTML decoding, tag removal and whitespace normalization. Position counts accepted triples from one within each abstract. The gap column is the raw absolute difference in percentage points. The threshold subtracts half the last displayed unit, including exact ties as compatible, before requiring at least one point of excess. Decimal places come from the displayed text.

The patterns require adjacent counts and percentages, such as 12/30 (40%), 40% (12/30), 12 (40%) of 30 or (40%, 12/30). They exclude many less explicit formats and some approximate expressions. Commas can group thousands in counts or mark decimals in percentages. OCR, translation, digit grouping and indexing can alter a number. Different study arms or follow-up subsets can sit side by side. Weighted surveys or adjusted estimates can legitimately differ from crude fractions. Context tags flag words anywhere in the abstract that suggest weighting, statistical adjustment or subsets. They do not decide whether those explanations apply. This screen did not inspect page images systematically or search for every subsequent correction.
