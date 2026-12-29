# Which test does the P value describe?

Checked 29 December 2026. Fifteen of the 19 [context exclusions with a threshold mismatch](README.md) came from eight records with a meta-analysis term in the title or publication type. The [ledger](meta.csv) counts mentions. Several may describe the same result. None of these 15 entries is an additional flag in the original screen.

A pooled effect test asks whether the average effect differs from the null. A heterogeneity test asks whether the observed variation between studies exceeds what sampling error would explain. A subgroup comparison asks yet another question. Comparing the second or third P value with an individual interval can give a misleading impression.

## Ten mentions with a matching heterogeneity P value in the original figures or tables

| Source | What the source shows |
|---|---|
| [Pollen and childhood asthma](https://pmc.ncbi.nlm.nih.gov/articles/PMC12229992/), Figures 3, 5B and 6B | The tree pollen plot places P = 0.000 beside I² = 96.4%. The abstract gives P < 0.001 after 1.56 (0.99–2.12). The other plots place P = 0.156 and 0.298 alongside I² = 42.6% and 17.5%. These labels do not establish an effect test. See the [pooling scale check](pollen.md). |
| [Allergic asthma](https://pmc.ncbi.nlm.nih.gov/articles/PMC10715742/), Table 2 | The recessive comparison in the total row gives 1.48 (1.14–1.93). The next column explicitly labels 0.37 as the heterogeneity P value. See the [subgroup check](subgroups.md). |
| [Atopy and wheezing](https://pmc.ncbi.nlm.nih.gov/articles/PMC9715979/), Figures 3 and 4 | P = 0.171 and 0.018 appear on the heterogeneity lines for the two outcomes. The latter concerns wheezing. |
| [Exacerbations](https://pmc.ncbi.nlm.nih.gov/articles/PMC9300755/), Figure 6 | The child and shorter follow-up groups have within-group heterogeneity P = 0.83 and 0.95. The between-group tests give 0.25 and 0.04. Separately, the abstract lists overall RR 0.69 with limits 0.41–0.88. Results and both overall diamonds give 0.60 with these limits. The adult subgroup has RR 0.69 with limits 0.40–1.17. |
| [Two complementary outcomes](https://apm.amegroups.org/article/view/83532/html), Figures 6 and 7 | Both mentions of 0.33 match the heterogeneity test. The abstract also repeats the odds ratio for ineffectiveness when describing effectiveness. |

### Reconstructing the complementary outcomes

The eight rows of [Figure 6](https://cdn.amegroups.cn/journals/amepc/files/journals/8/articles/83532/public/83532-PB10-7186-R1.jpg) sum to 105/916 and 179/604 events. In [Figure 7](https://cdn.amegroups.cn/journals/amepc/files/journals/8/articles/83532/public/83532-PB11-7594-R1.jpg), every row uses the complementary counts, totaling 811/916 and 425/604. Using the same group order, fixed-effect Mantel–Haenszel odds ratios reproduce both plots.

| Endpoint | Odds ratio | 95% interval |
|---|---:|---:|
| Ineffectiveness | 0.29 | 0.22–0.38 |
| Effectiveness | 3.49 | 2.64–4.62 |

The odds ratios are reciprocal before rounding. Both plots give absolute Z = 8.74 for the overall effect and Q = 8.02 on seven degrees of freedom for heterogeneity (P = 0.33). The prose also calls 0.29 a heterogeneity P value. Neither plot supports that label. The Results paragraph for Figure 7 gives the reciprocal estimate correctly. The abstract's numerical direction depends on which outcome the reader assigns to 0.29. This arithmetic does not establish the trial definitions, independence or quality.

## Five remaining mentions

* [PMID 23242126](https://pubmed.ncbi.nlm.nih.gov/23242126/) gives 0.73 (0.41–1.28) with P = 0.03. A [secondary copy of Figure 2](https://www.academia.edu/124500806/Association_between_Helicobacter_pylori_and_asthma) places P = 0.030 beside I² = 66.6%. From the four aggregate rows, inverse-variance pooling on the log scale with DerSimonian–Laird heterogeneity reproduces the estimate and interval. Cochran's Q = 8.98 on three degrees of freedom gives P ≈ 0.030. The conventional two-sided normal test of the pooled effect gives P ≈ 0.267. The figure transcription was not verified against a publisher copy.
* [PMID 17234901](https://pubmed.ncbi.nlm.nih.gov/17234901/) explicitly labels 0.232 as a comparison following the estimates for men and women. It does not test the women's estimate alone.
* [PMID 32308092](https://pubmed.ncbi.nlm.nih.gov/32308092/) gives 0.238, 0.213 and 0.149 after three intervals below one. The abstract does not identify the tests. Heterogeneity is a possible explanation. All three remain unresolved without a verified source table.

No linked corrections appeared in the eight retained direct records. This is a limit of those fields. The checks describe reported summaries and do not support treatment decisions.

Run `python3 -B research/abstracts/context-recheck/forests.py` for the two count reconstructions. The [abstract replay](verify.py) checks the 15 intervals against the published inventories. With `--cache .local/direct` it also verifies their positions, operators and P values in the frozen extraction. Figure and table labels require separate source review.

## Additional comparisons

The [asthma control replay](control.md) checks two sets of counts and the time labels in five studies. The [other test comparisons](other-tests.md) cover exacerbations, genetic associations and respiratory infections. These follow-ups fall outside the 15 mentions above.

The [seven forest plot checks](plot-checks.md) compare effect measures, confidence limits, shared controls and model choices with the corresponding abstracts.

The [cohort comparisons](cohorts.md) distinguish individual estimates from pooled results in three forest plots and compare the intensive care estimate in a quality subgroup with the all-study estimate.

The [abstract label checks](labels.md) examine negative estimates labeled as ratios, four lung function measures and two descending intervals.

The [adult review of nebulized magnesium](nebulized.md) reproduces four forest plots and compares the admission outcome with the primary trial reports.

The [pediatric review comparison](magnesium.md) traces two sets of risk ratios to arm totals and event counts in the trial reports.

The [recurrence comparison](recurrence.md) checks a risk ratio that repeats the lower confidence limit against a later review's supplementary tables.
