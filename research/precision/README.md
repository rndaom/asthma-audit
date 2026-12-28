# Precision of odds ratios in asthma abstracts

The strongest finding is in a Korean health insurance study. **Seven of 42 intervals in Table 3 are too narrow under a conventional person-level logistic regression calculation**, even after allowing for rounding. Separately, a published childhood asthma biomarker table has reversed interval limits and conflicting significance results. Neither observation establishes how the discrepancies arose.

## Screening scope

The December 28, 2026 snapshot used all nine local `data/direct/ratios-*.csv` exports through 0200 and their matching index files. Running `python screen.py` here regenerates `queue.csv` from the currently available exports. The direct cursor ended at 223,698 records. The last three exports yielded no new candidates.

Of 27,967 extracted associations, 20,519 were labeled odds ratios, including adjusted, crude, unadjusted and pooled labels. I skipped 76 already flagged by the ordering check and 15 with a nonpositive lower rounding boundary. For each remaining row I expanded each limit by half the final printed unit and used the point estimate nearest 1 within its rounding range. The screen retained 40 rows with maximum log width ≤0.025 and a conservative absolute Wald score of at least 20. One further record had no positive width left after expanding the reversed limits. These 41 rows cover 23 source records. Some records describe the same study. Rows and source records are not counts of errors.

For reproducibility, log width is ln(upper/lower) after expansion. The screening score is 3.91993 times the absolute log of the estimate nearest 1 divided by that width. It is a ranking heuristic assuming a two-sided 95% log-Wald interval. Cutoffs followed exploratory inspection and carry no inferential error rate. The screen cannot detect all decimal errors or attribute an interval to the right outcome. It inherits the abstract parser’s coverage limits. I prioritized asthma-title records, including a preprint and corrected versions, and reviewed ten leads below. Remaining records are pending.

## Kim et al., 2025 — comorbidities and asthma

[Publisher, Table 3](https://jtd.amegroups.org/article/view/98283/html) · [Archived Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11986733/#t3) · [PubMed](https://pubmed.ncbi.nlm.nih.gov/40223970/)

All 42 sets of case counts, adjusted odds ratios, limits and p-values match across the two HTML copies. The authors describe logistic regression adjusted for age and sex. The header gives 1,642,766 people with asthma and 1,474,022 controls. The methods mention matching; the groups have different sizes. The records include multiple claims per person. The calculation below assumes an intercept, a binary predictor coded 0/1, a common effect without interactions, ordinary unweighted maximum likelihood, one independent observation per person and a model-based two-sided Wald interval. The paper does not specify every detail necessary to confirm those assumptions.

| Table 3 outcome | Adjusted OR and 95% interval | Largest compatible log standard error | Minimum under the sample-only check |
|---|---|---:|---:|
| Rhinitis | 1.944 (1.940–1.948) | 0.001181 | 0.002266 |
| Respiratory disease | 1.467 (1.465–1.468) | 0.000696 | 0.002266 |
| Reflux | 1.662 (1.657–1.668) | 0.001841 | 0.002266 |

Hypertension, psychiatric disorders, dyslipidemia and endocrine disorder also fall below this minimum. A stricter check assuming exactly the printed four cell counts gives seven additional leads, several marginal. Some published percentages suggest different denominators, so the stricter screen is secondary. The rhinitis and respiratory disease intervals would still exclude 1 if widened only to the sample-only minimum. The minimum does not reconstruct the real interval or establish significance.

The type 1 diabetes row reports 1.031 (0.995–1.068), with p = 0.002. Inverting that interval as a log-Wald test gives p ≈ 0.091. A separate unadjusted Pearson test of the displayed counts gives p ≈ 0.380. Neither reproduces 0.002. A different test, population, weighting scheme, variance method or a misaligned table column could explain the result. The discrepancy warrants checking the analysis unit, model family, denominators, repeated claims, variance estimator and original output. No linked correction resolving it appeared in the record checked.

### Why a minimum is available

The maximum variance of a binary outcome is 1/4. In logistic regression, for group g the total information for its log odds, before allowing for nuisance parameters, is the sum of fitted probabilities times their complements. This cannot exceed n_g/4. Estimating further covariates cannot increase the available information for the group contrast at those fitted probabilities. Thus the standard error of the log odds ratio is at least √(4/n₁ + 4/n₀), itself at least 4/√N.

When the displayed cells a,b,c,d are the actual analysis counts, the intercept and exposure score equations fix each group's mean fitted risk to its observed fraction. Concavity of p(1−p) then gives the stronger standard-error floor √(1/a + 1/b + 1/c + 1/d). Transposing outcome and predictor leaves these four reciprocals unchanged. `python bounds.py` reads the public counts in `table3.csv` and writes `bounds.csv`. It expands both confidence limits outward by 0.0005 before comparison. This is not a universal rule for survey, matched, penalized, conditional, repeated-observation, risk-ratio or continuous predictor models.

## Pediatric biomarker record — preprint and published article

The [preprint](https://doi.org/10.21203/rs.3.rs-4182358/v1) indexed as [PPR876908](https://europepmc.org/article/PPR/PPR876908) gives TSLP 1.009 with limits 1.0087–1.0086 in the harvested abstract. The rounded endpoints can at most touch. The linked [published article, Table 4](https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2025.1492644/full) gives 1.009 (1.008–1.008), p = 0.023. Its point and upper-limit rounding bands only touch. A continuous per-unit biomarker may legitimately give narrow intervals, but this does not explain the additional reversed limits for FEV1/FVC and total IgE. The printed FEV1 percent-predicted interval, 0.959–0.966, excludes 1 while the p-value is 0.411. Check whether the intervals and p-values came from different models or a transcription error. The published odds ratios should not be used to infer individual remission probabilities from these summaries. No linked correction resolving Table 4 was identified.

## Eight other leads

- [2005 US survey of adults with asthma](https://pubmed.ncbi.nlm.nih.gov/21967575/). The abstract reports a middle socioeconomic status category OR of 1.596 (1.592–1.600). The [entire CDC file](https://www.cdc.gov/brfss/annual_data/annual_2005.htm) has 356,112 records before restricting to adults with asthma. This would be too narrow under the ordinary independent binary contrast, but the abstract does not establish the survey variance method. Request the weight specification and model output before drawing conclusions.
- [US obesity trends, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7052313/). The paper repeats 1.61 (1.61–1.61) for Black versus White participants. It reports 543,574 participants with asthma across all years and stratified probability weighting. Table 2 covers the 2016 wave alone. The apparent precision merits checking whether sampling weights were handled as frequency weights, but two-decimal rounding can collapse a very narrow interval. The published methods do not resolve the variance calculation.
- [E-cigarette use study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8025916/) and [corrected version](https://pmc.ncbi.nlm.nih.gov/articles/PMC8530195/). Both give asthma OR 1.26 (1.25–1.27). The [correction](https://doi.org/10.18332/tid/141989) links the two versions. These are one lead. The corrected analysis describes matching, survey methods and multinomial regression. The binary independent-person check is not sufficient.
- [H. pylori study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4778996/). OR 1.050 (1.047–1.053) is for age in relation to infection. The predictor is measured in years, and the endpoint is not asthma. No discrepancy established.
- [California case-crossover study](https://pubmed.ncbi.nlm.nih.gov/30938205/). The estimate is per 0.01 ppb with conditional logistic regression over 3,878 emergency visits. Repeated observation and continuous exposure make a person-count floor inappropriate. Abstract check only.
- [Socioeconomic position and asthma](https://pubmed.ncbi.nlm.nih.gov/25537562/). The abstract gives a pooled unadjusted association, 1.38 (1.37–1.39). Study weights and individual sample sizes would be needed to verify the interval.
- [Preterm delivery and subsequent asthma](https://pubmed.ncbi.nlm.nih.gov/17030233/). The fixed-effect estimate is 1.074 (1.072–1.075), while the reported random-effects interval is much wider. The abstract reports substantial heterogeneity. These are different models, and the discrepancy alone does not identify a decimal error.
- [Asthma and obesity during pregnancy](https://pmc.ncbi.nlm.nih.gov/articles/PMC12152584/). The preterm birth estimate is a pooled adjusted OR from two studies, 1.26 (1.25–1.27). The number of studies cannot substitute for the number of people. The numerical identity with the vaping study does not link the studies.

## Follow-up on the remaining records

The initial ten checks cover eleven records because the electronic cigarette paper has a separate correction. The remaining 22 estimates from 12 records are covered in three follow-ups. The follow-ups also examine related outcomes in their tables.

- [Six estimates in respiratory and population studies](42759155.md) include a small survey subgroup with a strikingly narrow interval.
- [Seven estimates in four studies](37734964.md) led to a separate discrepancy in a Spanish study. The use of aggregate data leaves the reason uncertain.
- [Nine estimates in four abstracts](27002979.md) include a previously flagged asthma survey, a continuous exposure and non-asthma outcomes.

A screen of a printed interval cannot recover the variance estimator, sampling weights or program used to fit a regression. An unresolved flag calls for the original analysis details.
