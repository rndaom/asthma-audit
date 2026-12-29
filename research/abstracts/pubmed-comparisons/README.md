# Two matches from the broad abstract screen

[Pairs 70 and 58](../pubmed-overlap/720/pairs.csv) illustrate what can and cannot be checked after a numerical match. Neither comparison estimates an asthma effect. Both came from the broad index, where respiratory disease can be incidental. The matches identify places to check. They do not establish how the numbers arose.

## Pair 70 · Kidney disease and hospital mortality

**In one report the printed group counts give unadjusted odds ratios of 12.18 and 8.03. Its regression table gives 1.57 and 1.14.** A separate check of the confidence intervals also fails under ordinary logistic regression, even without assuming the event counts are correct.

- [Khatri et al., Tables 1–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8786103/) studied 3,905 people admitted to three New York area hospitals from March to August 2020. Their hospital mortality endpoint includes discharge to hospice.
- [Kumar et al., Tables 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9810892/) describe 745 intensive care patients in Lucknow from December 2021 to mid-February 2022. Table 3 separates deaths from discharges home.

The [abstracts](https://pubmed.ncbi.nlm.nih.gov/35368350/) of [both papers](https://pubmed.ncbi.nlm.nih.gov/36618157/) give 1.58 (1.31–1.91) before adjustment and 1.11 (0.88–1.40) after full adjustment for nondialysis chronic kidney disease versus none. The [table transcription](reported.csv) shows more detail. All 12 interval endpoints in the six corresponding mortality rows agree. The six estimates and five numeric P values in Kumar Table 4 are each 0.01 lower than in Khatri Table 3. Both tables give P < 0.001 for the remaining comparison. Both Results sections give 0.57 (0.33–0.95) for end-stage disease versus nondialysis disease after adjustment.

### Counts

| Source | No chronic kidney disease | Nondialysis disease | End-stage disease | Crude odds ratios against the first group | Printed unadjusted ratios |
|---|---:|---:|---:|---:|---:|
| Khatri | 753/3,189 | 197/588 | 35/128 | 1.630 and 1.217 | 1.58 and 1.15 |
| Kumar | 65/622 | 54/92 | 15/31 | 12.177 and 8.034 | 1.57 and 1.14 |

The [group totals](kidney.csv) reproduce the unadjusted comparison for a single binary outcome with a separate fitted rate per group, using everyone in each table. Neither paper matches this calculation exactly. A different analysis sample or outcome definition could matter. For Kumar, the deaths sum to 134/745 (17.99%), whereas the reported overall 17.44% corresponds to about 130 deaths (130/745 = 17.4497%, which truncates to 17.44%). A Pearson comparison of those three displayed groups gives χ²(2) = 146.73, P about 1.38 × 10⁻³². Table 3 shows P = 0.539. The exact test behind that cell is unclear.

### Can the intervals be this narrow?

We used the group sizes alone. Under the assumptions below, the smaller sample cannot support the reported precision. **All six Kumar table intervals and the additional Results interval are too narrow, even with rounding.** The two abstract versions also fail. The New York intervals clear this size check, which is only a necessary condition.

| Groups, Kumar | Lower bound on distance to either 95% limit, log scale (rounded down) | Largest distance allowed by the printed numbers on either side, rounded up |
|---|---:|---:|
| Nondialysis vs none | 0.43786 | 0.250 |
| End-stage vs none | 0.72137 | 0.491 |
| End-stage vs nondialysis | 0.81405 | 0.571 |

We assumed independent binary observations, one per person, ordinary unweighted unpenalized logistic regression with a finite maximum, and free group intercepts. This includes pairwise models and an intercept with separate group indicators and common adjustment slopes. Each contrast is the difference of two group intercepts. We used the full group sizes as upper bounds. Removing incomplete records alone makes the minimum distance larger.

For groups of sizes `a` and `b`, each observation contributes `p(1−p) ≤ 1/4` to the information for its group intercept. Estimating other slopes cannot add information relative to knowing them. Thus the ordinary model-based standard error of a log odds ratio is at least `2 √(1/a + 1/b)`. Multiply by the 97.5th percentile of a standard normal distribution for the smallest possible distance to a Wald limit.

The same distance bound holds for limits defined by the usual one-degree-of-freedom profile likelihood ratio cutoff. To shift the log odds ratio by `d`, add `bd/(a+b)` to the first intercept and subtract `ad/(a+b)` from the second. Hold other parameters fixed. The slope of the log likelihood along this path is zero at the fitted maximum. Its negative second derivative is bounded everywhere by `ab/[4(a+b)]`. Twice the log likelihood loss is therefore at most `ab d²/[4(a+b)]`. Optimizing the remaining parameters at that contrast can only reduce the loss. Reaching the cutoff `z²` requires at least the displacement above.

[Calculated distances](distances.csv) allow ±0.005 on each printed estimate and limit. For instance, the largest possible left distance is `log((estimate + 0.005)/(lower − 0.005))`. The two sides are checked separately. This argument does not cover weighted or repeated observations, sandwich errors, constrained trends, interactions changing the contrast, penalties, other interval definitions, interpolation error or an unreported larger population. The underlying model output was unavailable.

## Pair 58 · Complications after wrist fracture surgery

[The COPD study](https://pubmed.ncbi.nlm.nih.gov/34185160/) reports 467 exposed patients among 12,424. [The bleeding disorder study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10781517/) reports 442 among 16,489. Both used the same surgical registry over 2007–2018 and share three author names. The abstracts report the same adjusted odds ratios and P values for transfusion (17.437, P = 0.001), a stay longer than three days (1.564, P = 0.038) and readmission (2.515, P < 0.001). Table 4 in the second paper also gives those values.

We could check only the abstract of the first paper. The samples may overlap. Raw totals in the second paper cannot reproduce adjusted models without the fitted sample and covariates. The reason for the agreement remains unresolved.

## Recheck

On 29 December 2026 the four saved PubMed records had no linked correction or retraction in the fields checked. This does not exclude later or unindexed changes. Run `python3 research/abstracts/pubmed-comparisons/checks.py --check` to recompute the kidney comparisons from the transcribed totals and estimates. The wrist comparison is a source check only.
