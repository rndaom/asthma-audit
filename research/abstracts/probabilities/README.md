# Probability, correlation and explicit test checks

The most informative finding came from checking the full paper behind a negative P value. Two independent arithmetic checks challenge the printed variability of changes in a [56-child asthma study](40726673.md). A separate [pediatric asthma article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589639/) has six out-of-range correlations. These are reporting discrepancies. The published summaries alone cannot establish intent or the underlying observations.

## Primary records checked

- [PMID 39606605](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589639/). Methods specify Spearman correlation. Tables 1–3 list all six pairwise results for four biomarkers as r values of 15.621, 9.581, 4.027, 17.316, 2.811 and 4.137. Every one exceeds the maximum of 1. The abstract repeats the first two and the Discussion explicitly calls them Spearman results. A mislabeled test statistic or decimal error is possible. The effect sizes cannot be recovered reliably by moving the decimal.
- [PMID 23179603](https://pmc.ncbi.nlm.nih.gov/articles/PMC3675711/). In the study of financial burden for families of children with asthma, the abstract and Results report χ²(3) = 7.41 with P < .05 for head of household. Table 1 marks significance and four household categories by two burden groups support three degrees of freedom. The usual upper tail is .05992, or .05978–.06006 allowing rounding. This changes that comparison at .05. Rounded percentages limit reconstruction and a misprinted statistic remains possible.
- [PMID 35283066](https://pubmed.ncbi.nlm.nih.gov/35283066/). The [pharmacy service abstract](https://www.sciencedirect.com/science/article/abs/pii/S1544319122000620) pairs χ² = 9.584 and five degrees of freedom with .048. The upper tail is .08790–.08794. Four degrees of freedom yield .04805, a plausible transcription explanation. The correct degrees of freedom and table were not independently verified.
- [PMID 41796075](https://pmc.ncbi.nlm.nih.gov/articles/PMC13327221/). The abstract and Results report 9.7% with limits 0.6–169.6 for a pooled prevalence among male controls. An unbounded log-scale interval can produce this, so the upper limit alone does not show an arithmetic mistake in the point estimate.

## Examples of reasons to set flags aside

- [PMID 36857047](https://pmc.ncbi.nlm.nih.gov/articles/PMC10363228/) specifies one-sided testing in the tables. The four t flags fit this convention, including t(48) = 1.789 giving .040 one-sided and about .080 two-sided. [PMID 25553312](https://pmc.ncbi.nlm.nih.gov/articles/PMC4274496/) also describes one-tailed testing.
- [PMID 21589728](https://pmc.ncbi.nlm.nih.gov/articles/PMC3091462/) concerns cancer. Its abstract F(1,58) = 3.95 gives about .052, while the body gives 13.95 for trait anxiety. A lost digit could explain the apparent significance reversal. The strict threshold below zero remains invalid as printed.
- [PMID 2070112](https://pubmed.ncbi.nlm.nih.gov/2070112/) gives χ²(1) = 7.0 with .08, consistent with a decimal slip from about .008. The text already describes significance.
- Bare P may denote placebo and R may describe a dimensional response or a ratio. A negative number can be a correlation misrendered as P. Truncated scientific notation, lost superscripts, adjusted P values, individual regression coefficients adjacent to omnibus F tests, and unbounded confidence procedures all require context. Many strings like P < 0.000 likely express small probabilities with poor precision. No corrected threshold can be inferred automatically.

## Coverage and reproduction

From this directory run `python3 -B -m unittest test_check.py` and `python3 -B check.py` against the completed direct Europe PMC cache. The script reads one page at a time and retains the first record per source and identifier. Of 223,698 records across 225 pages, 185,293 had abstract text. Excluding 12,014 patent abstracts left 173,279 screened. These include incidental mentions, preprints and conference material. Distinct identifiers can represent the same study.

| Pattern | Matched | Flagged occurrences |
|---|---:|---:|
| P expression | 114,075 | 66 outside [0,1], 82 strictly below zero at a zero threshold, 1 strictly above one at a one threshold |
| r or related symbol | 8,389 | 30 outside [−1,1] |
| 95% interval on r | 69 | 2 |
| 95% interval on a percentage | 247 | 1 |
| 95% interval on a fraction | 58 | 0 |
| Test with integer degrees of freedom and adjacent P | 218 | 20 excluded structurally, 38 discrepancies among 198 checked |

The 198 comprise 48 t, 64 F and 86 chi-square comparisons. [flags.csv](flags.csv) holds 220 overlapping flags across 152 records. [summary.json](summary.json) contains the counters. This is a screening list. Only selected examples above were checked against public primary records. Counts cannot estimate the frequency of errors or misconduct.

Page and character offsets start at zero after removing simple tags, decoding HTML entities and collapsing whitespace. MED identifiers are PMIDs. For interval checks the lower and upper fields are printed endpoints. For test checks they bound the recomputed probability over half a last displayed unit on either side of the statistic. Equality also allows half a last unit on the printed P value. Inequality thresholds are taken literally, allowing boundary contact in the numerical test. Strict P < 0 and P > 1 are also flagged separately. Rounded P = 0.000 alone is permitted.

[distributions.py](distributions.py) uses the regularized incomplete beta for two-sided Student t and upper-tail F, and the gamma recurrence for upper-tail chi-square. The checker assumes ordinary unadjusted tests and uses floating-point arithmetic. The selected formats require an adjacent P and explicit integer degrees of freedom up to 100,000. It misses alternative typography, fractional degrees of freedom, many scientific-notation values, separated statistics and table-only results. Interval checks require an explicit label or correlation symbol, exclude ordinary OR and HR labels and do not assess coverage or containment of the point estimate. The P and r counts refer to matched expressions before semantic review.
