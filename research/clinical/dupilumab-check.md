# Dupilumab review — independent check of magnitudes and trial overlap

[Xiong et al., 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6544936/) report very large standardized improvements in lung function and a pooled severe exacerbation ratio of 0.73. The original trials support a benefit. The review's numerical magnitudes are unreliable for different reasons in the two analyses. Neither finding establishes intent.

## Lung function

[Figure 3](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/ad26/6544936/9354d0dd2c8b/12931_2019_1065_Fig3_HTML.jpg) gives both QUEST comparisons an SD of 0.02 L in each arm. Dividing the reported 0.14 and 0.13 L differences by 0.02 and applying the small-sample correction reproduces the review's 6.99 and 6.49 standardized effects. These are implausible as effects measured in units of patient-to-patient variation.

The [QUEST registry](https://clinicaltrials.gov/study/NCT02414854?tab=results) gives the following data in outcome 2, change at week 12, overall intention-to-treat population. The [registry data](https://clinicaltrials.gov/api/v2/studies/NCT02414854) distinguish observed summaries from adjusted treatment contrasts.

| Dose every two weeks | Active group mean change ± SD (L) | Matched placebo mean change ± SD (L) | Adjusted difference (95% CI) in L | Observed Hedges g |
|---|---|---|---|---|
| 200 mg | 0.28 ± 0.45 (611) | 0.15 ± 0.36 (307) | 0.14 (0.08–0.19) | 0.308 |
| 300 mg | 0.31 ± 0.43 (610) | 0.18 ± 0.39 (313) | 0.13 (0.08–0.18) | 0.312 |

For each row, divide the observed mean difference by the square root of the sample variances weighted by their degrees of freedom and apply the factor 1 − 3/(4 × total degrees of freedom − 1). The arm standard errors calculated as SD divided by the square root of the observed count are 0.017–0.022 L, all rounding to 0.02. An SD of 0.02 in both arms would give a simple mean difference interval only about ±0.003 L wide on either side, far narrower than the trial's adjusted interval. The evidence strongly supports a confusion of uncertainty around means with participant SDs. It does not prove how the inputs were selected.

**Limits on the pooled correction.** The observed effects above are trial-level checks. The published means in the review are adjusted, and multiplying their putative standard errors by the square root of randomized counts cannot in general recover observed SDs. Model adjustment, missing visits and pooling multiple dose arms matter. The previously estimated pooled effect near 0.30 is a sensitivity analysis. The narrower SD range 0.34–0.41 L quoted elsewhere does not describe the four overall QUEST week-12 arms.

[Figure 4](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/ad26/6544936/4ef6d4932c43/12931_2019_1065_Fig4_HTML.jpg) assigns the two QUEST arm sizes to Wenzel and assigns the 52/52 and 537/127 comparisons to Castro. The [early trial](https://clinicaltrials.gov/study/NCT01312961?tab=results) and [phase 2b trial](https://clinicaltrials.gov/study/NCT01854047?tab=results) support a row attribution problem. The mismatch alone would not change a pooled result if values stayed together. QUEST week-24 change SDs are 1.01–1.10 for ACQ-5 and 1.03–1.14 for AQLQ. Week-24 morning and evening symptom SDs are 0.69–0.76 and 0.72–0.78 respectively. The early trial reports morning scores of −0.4 and +0.3 with SD 0.7 in each arm, while Figure 6 uses 0.1. These are corroborating scale discrepancies. A blanket finding for every cell of all six endpoints would exceed this check, especially for exhaled nitric oxide, where the input scales vary.

## Severe exacerbation ratios

The results text points to Figure 8 for exacerbations. The actual forest plot in [Figure 9](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/ad26/6544936/9f9dfe65a2c9/12931_2019_1065_Fig9_HTML.jpg) shows a second reproducible pattern. Seven printed log entries agree to two decimals with base-10 logarithms of annualized rate ratios. Raising e to each printed log value reproduces the displayed ratio instead of recovering the original trial ratio. This systematic pattern survives removal of all overlapping trial arms.

| Source and contrast | Ratio from trial | Base-10 log rounded to two decimals, also printed in Figure 9 | Figure 9 ratio |
|---|---:|---:|---:|
| [QUEST](https://clinicaltrials.gov/study/NCT02414854?tab=results) 200 mg | 0.523 | −0.28 | 0.76 |
| QUEST 300 mg | 0.540 | −0.27 | 0.76 |
| [VENTURE](https://clinicaltrials.gov/study/NCT02528214?tab=results) | 0.649 / 1.597 = 0.406 | −0.39 | 0.68 |
| [Wenzel 2016](https://clinicaltrials.gov/study/NCT01854047?tab=results) 200 mg every two weeks | 0.269 / 0.897 = 0.300 | −0.52 | 0.59 |
| Wenzel 200 mg every four weeks | 0.415 / 0.897 = 0.463 | −0.33 | 0.72 |
| Wenzel 300 mg every four weeks | 0.599 / 0.897 = 0.668 | −0.18 | 0.84 |
| Wenzel 300 mg every two weeks | 0.265 / 0.897 = 0.295 | −0.53 | 0.59 |

Calculations use the unrounded quotients of the source rates. Wenzel rows are matched by numerical correspondence. For QUEST 200 mg, log10(0.523) = −0.2815, ln(0.523) = −0.6482 and exp(−0.28) = 0.756. Thus the review gives the impression of a 24% reduction where the trial reports about 48% fewer events per year. The distinction between event rates and the proportion of patients with any event also matters. A separately calculated binary risk ratio could differ from a rate ratio, but the exact seven-row transformation and absence of corresponding binary counts in this plot make a log-base mismatch a stronger explanation.

The original QUEST ratio confidence limits are 0.413–0.662 and 0.43–0.68. Dividing the difference of the natural logs of each pair of limits by 3.92 gives approximate standard errors 0.120 and 0.117. Using base-10 logs gives 0.052 and 0.051 respectively. Neither log convention reproduces the plot's 0.08 in both rows. Simply changing the log base of the pooled result therefore does not fix the weights. Combining **only** these two distinct QUEST contrasts by inverse variance on the natural log scale gives 0.532 (95% CI 0.451–0.627). This illustrates the scale using the disjoint QUEST groups and a working independence assumption. It does not replace the multi-trial estimate.

### The two Weinstein estimates

[Weinstein et al., Tables II–IV](https://www.sciencedirect.com/science/article/pii/S0091674918300770/pdfft?md5=025c8b71e3b64152f87675304fbcba6a&pid=1-s2.0-S0091674918300770-main.pdf#page=6) report separate results for patients with and without perennial allergic rhinitis (PAR), with two active doses per stratum. The control counts of 43 and 69 at week 24 in Table II match the review’s Figure 3 groups 1 and 2, respectively. The corresponding placebo means and **explicitly labeled standard errors**, 0.17 ± 0.05 and 0.12 ± 0.04 L, appear unchanged in the review’s mean and **SD** columns. The active sample sizes 86 and 139 equal the two dose counts added within each stratum. The review’s Table 1 labels these groups by dose, which conflicts with this mapping. Table IV also gives 92 non-PAR active safety participants (50 + 42), versus 95 in [Figure 10](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/ad26/6544936/3363b4e62d32/12931_2019_1065_Fig10_HTML.jpg), consistent with using efficacy denominators there. The safety numerators 41 + 30 = 71 and 42 on placebo give (71/92)/(42/56) = 1.029, whereas the review's (71/95)/(42/56) = 0.996. Both estimates remain close to unity.

For exacerbations, Table III reports adjusted rates and percentage reductions from a negative binomial model. Figure 9 supplies no group sizes. The mapping below assumes the same stratum order as Figure 3. Equal weighting of the two adjusted rates is a diagnostic check, not a combined treatment estimate.

| Assumed stratum | Annualized rates at 200 and 300 mg vs placebo | Reported reductions | Mean active rate divided by placebo | Base-10 log | Natural log | Review input → ratio |
|---|---|---|---:|---:|---:|---|
| Without PAR | 0.153 and 0.210 vs 0.904 | 83.0% and 76.8% | 0.20077 | −0.69729 | −1.60557 | −0.70 → 0.50 |
| With PAR | 0.200 and 0.199 vs 0.413 | 51.5% and 51.7% | 0.48305 | −0.31601 | −0.72763 | −0.31 → 0.73 |

The first row agrees to two decimals even if weighted by active arm sizes (52 and 43). The second rounds to −0.32, including when weighted by 73 and 84. Averaging the published reductions gives ratios 0.201 and 0.484, with base-10 logs −0.69680 and −0.31515. The latter is close to a rounding boundary. Using the 200 mg arm alone or rounding the combined active rate to 0.200 before division gives log10(0.200 / 0.413) = −0.31492, consistent with −0.31. The precise aggregation cannot be established. The first Weinstein row supports the pattern under the stated assumption. The second remains ambiguous.

**Uncertainty check.** The review's intervals follow exp(log entry ± 1.96 × SE). With entries −0.70 ± 0.28 and −0.31 ± 0.25 this yields 0.287–0.860 and 0.449–1.197, which round to the published limits. Applying (log upper − log lower) / 3.92 to those rounded published intervals gives natural-log SEs 0.277 and 0.250 or base-10 SEs 0.120 and 0.109. This checks how the figure displays its own inputs. Table III provides CIs for individual rates, not pooled dose contrasts. Assuming two-sided normal Wald tests, dividing absolute log ratios from the stated reductions by the normal quantile for each reported p-value (0.0002, 0.0012, 0.0506 and 0.0373 in table order above) gives approximate per-dose natural-log SEs 0.476 and 0.451 without PAR, 0.370 and 0.349 with PAR. The corresponding base-10 values are 0.207, 0.196, 0.161 and 0.152. Since the two dose contrasts share placebo and fitted covariates, neither review SE can be reconstructed uniquely without the covariance and combination rule.

## Reuse of participants

[Weinstein et al.](https://pubmed.ncbi.nlm.nih.gov/29355679/) explicitly identify their analysis as post hoc from NCT01854047, also reported by [Wenzel et al.](https://pubmed.ncbi.nlm.nih.gov/27130691/). The reference to NCT02414854 in Weinstein concerns the doses being studied in phase 3. The rhinitis paper reports 241 participants with perennial allergic rhinitis. Its two review rows should not both be described as a single 241-person subgroup. Overlap with the parent study remains the issue even if the two secondary strata are mutually exclusive. Figures 3, 9 and 10 include both publications. Wenzel's four phase 2b dose arms also share one placebo group. In contrast, QUEST randomized separate matched placebo arms.

A defensible reanalysis would retain one source per cohort, handle common comparators with covariance or a prespecified arm selection, align visits and populations, and extract trial-reported rate contrasts and their own uncertainty. The previously reported shift from 0.727 to 0.734 isolates an arm-selection sensitivity while retaining the questionable scale. It cannot establish that the rate effect is accurate.
