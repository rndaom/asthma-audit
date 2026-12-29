# Pairs excluded by abstract context

Checked 29 December 2026. The [original screen](../significance/) skipped every pair in an abstract if the title or abstract mentioned a possible alternative test. Among 2,017 skipped pairs, 19 had a 95% ratio interval and an adjacent P value on opposite sides of the 0.05 decision rule after allowing for rounding. Fifteen were in records with a meta-analysis term in the title or publication type and are [reviewed separately](meta.md). The other four are below. The original 26 flags are unchanged.

## Childhood asthma preprint

[Version 1](https://doi.org/10.21203/rs.3.rs-3856245/v1) reports the same three estimates in its abstract and Results ([PDF](https://assets-eu.researchsquare.com/files/rs-3856245/v1/263ae28c-cd81-4efc-a105-61582f0ce956.pdf?c=1715964640), pp. 2 and 6). Methods on p. 4 uses a nominal threshold of 0.05. The heterogeneity reference elsewhere in the abstract does not label these P values.

| Reported group | Odds ratio (95% CI) | Printed P | Compatible two-sided normal P |
|---|---|---|---|
| Actinomycetaceae | 0.391 (0.173–0.883) | 0.224 | 0.023747–0.023989 |
| Fusicatenibacter | 0.465 (0.230–0.938) | 0.019 | 0.032332–0.032611 |
| Coprobacter | 1.826 (1.106–3.016) | 0.032 | 0.018525–0.018691 |

Only the first row crosses the decision threshold. Figure 4F on p. 13 marks the family as nominally significant for the inverse-variance weighted analysis. The figure cannot supply an exact replacement P value. The nearby order Actinomycetales has a distinct estimate of 0.390 and its own P of 0.024.

The last two rows are secondary checks of the same paragraph. Exchanging their P values would fit both intervals at the displayed precision. This is one possible explanation. The calculation assumes a common two-sided normal test and a symmetric interval on the log scale. Different tests or adjustments could break that relationship. Without the underlying output, the intended values remain unresolved. This check does not establish a causal relationship or evaluate multiple-testing control.

## Three journal abstracts

* [PMID 24711060](https://pubmed.ncbi.nlm.nih.gov/24711060/) reports 2.8 (1.01–8.5) with P = 0.066. The interaction wording is in the background. The interval excludes one but the P value exceeds 0.05. A different test or interval construction remains possible. The [earlier study review](../../intervals/25821420.md#egyptian-asthma-severity-study-pmid-24711060) discusses this comparison and a separate out-of-range estimate. Count the study once.
* [PMID 37271300](https://pubmed.ncbi.nlm.nih.gov/37271300/) contrasts women and men in a sentence reporting an interaction. P = 0.038 follows both estimates. Treating it as a test of the men's odds ratio alone, 0.87 (0.35–2.19), would be unwarranted.
* [PMID 21717196](https://pmc.ncbi.nlm.nih.gov/articles/PMC3146711/) concerns glioma. Results explicitly identifies P = 0.03 as a trend test in the restricted analysis near Table 5. The fourth-versus-first quartile estimate of 0.63 (0.37–1.08) addresses a different question. Asthma appears in background material.

No linked correction was present in the four retained direct records. These fields can be incomplete. The preprint check applies to version 1 only.

## Reproduce

Run `python3 research/abstracts/context-recheck/verify.py` for the [six rows](rows.csv), published ratio inventories and P calculations. For each reported number the calculation allows half a unit in the last place. It bounds the log odds ratio b and the endpoints b ± 1.959964 s for positive standard error s. Extreme two-sided P values occur at vertices of the feasible region for these three intervals. The table rounds the bounds to six decimal places.

With the original 225 compressed pages, append `--cache .local/direct` to verify the [page hashes](../markup-recovery/pages.csv), all 7,030 original pair detections, the split and the six normalized offsets. Pages and offsets start at zero. This reuses the original decimal P syntax and its exclusions for immediate test qualifiers. It does not expand coverage to scientific notation or repair spaces inside numbers. Reading the source passages and figure remains a separate check.
