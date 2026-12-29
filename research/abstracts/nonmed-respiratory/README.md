# Severe COPD and sleep apnea across three abstracts

[Pair 16](../nonmed-overlap/pairs.csv) links the published 2019 article by Xiong et al. to the 2021 preprint by Zhang et al. The coefficient −0.459 appears in both abstracts and in the 2022 journal article by Zhang et al. Neither regression table in the two Zhang versions gives that coefficient for severe COPD. These observations do not establish why the coefficient recurs. The comparison concerns obstructive sleep apnea (OSA) in chronic obstructive pulmonary disease (COPD). It does not assess an asthma outcome.

## Which estimate recurs?

The [2019 abstract](https://pubmed.ncbi.nlm.nih.gov/31694093/) reports lower odds of sleep apnea with severe versus mild or moderate COPD. The [2021 preprint](https://doi.org/10.21203/rs.3.rs-312327/v1) and [2022 journal abstract](https://pubmed.ncbi.nlm.nih.gov/34983482/) report the same coefficient −0.459, OR 0.632 (95% CI 0.401–0.997) and P = 0.048. These can round together in an ordinary log-Wald calculation, for example with coefficient −0.459 and SE 0.23255. The ten-token hit includes two 0.05 thresholds, a subscript and 50% cutoff. OR, interval and P share inputs. This is one overlapping estimate. The 2022 abstract separates the minus from the number, so the frozen tokenizer drops the sign, leaving five matching tokens. The journal version was located by title and author metadata, independently of the six-token check.

The 2021 and 2022 versions share the same nine author surnames and initials in order, cross-sectional design, title stem and sample size of 842 (preprint abstract and journal Results). Count them together. Zhang et al. sampled 11 Xuzhou regions from December 2018 to December 2019. Xiong et al. (12 November 2019) give 431 patients and use AHI >15 vs ≤15. Their affiliations are in Wuhan and Beijing. Recruitment dates and exact centers are not established in that abstract. The lists differ, with no identical surname and initials. We could not establish whether any participants overlapped. Zhang's Discussion cites Xiong as [reference 28](https://pmc.ncbi.nlm.nih.gov/articles/PMC8725359/#CR28) on inpatient prevalence, age and sex, symptoms and spirometry including the lower severe proportion. No citation in the sentence giving the numerical abstract result identifies it as a prior result. A citation or a match alone cannot establish why the estimates agree. No correction link appeared on either cached PubMed record or the preprint. We lacked the 2019 full text, participant data and fitted outputs. The source checks on 29 December 2026 cannot exclude later changes.

## Which table supports the abstract?

Zhang et al. use the apnea–hypopnea index (AHI) and count AHI ≥5 for prevalence (556/842). Statistical analysis codes AHI ≥15 as 1, below 15 as 0, and predicted FEV1 below 50% as 1, at least 50% as 0. Tables 3 and 4 say >15. Exact ties could affect comparability. Compare [Tables 1–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8725359/#Tab1).

| Source | Coefficient | OR | 95% CI | P |
|---|---:|---:|---|---:|
| Abstract | −0.459 | 0.632 | 0.401–0.997 | 0.048 |
| Table 3, univariate | −0.621 | 0.551 | 0.412–0.691 | 0.041 |
| Table 4 and adjacent Results, adjusted | −0.549 | 0.578 | 0.392–0.782 | 0.045 |

The [19 March 2021 preprint](https://doi.org/10.21203/rs.3.rs-312327/v1) already contains the abstract result on page 2. All 26 numerical rows in Tables 3 and 4 (pages 6–7) match the journal tables. The below-50% counts in Table 1 and the Table 5 grid also agree across versions. Both cite Xiong as reference 28. Both give P < 0.001 in the univariate Results sentence beside Table 3, although the row gives 0.041. The adjusted table and its Results repeat one another.

Neither table gives the full set of numbers in the abstract. Table 3's coefficient exponentiates to 0.5374. Table 4's permits 0.578. If each Wald column is a one-degree-of-freedom statistic for that coefficient, 7.412 and 5.893 imply P = 0.00648 and 0.01520. Inverting the coefficients and Wald statistics gives ordinary 95% intervals of 0.344–0.840 and 0.371–0.900. These checks do not recover the actual fit. Three-place rounding does not reconcile them. Neither interval is log-centered on its printed OR. The Table 3 and Table 4 rows for raw FEV1 are separate from the below-50% contrasts. Table 3 raw FEV1 β 0.006, OR 1.009, Wald 2.457 and P 0.047 disagree (exp β 1.006, P 0.117). Table 3 percent expected β 0.025 points opposite to OR 0.958. Table 4 raw FEV1 β 0.023, OR 1.023 and Wald 2.086 allow P 0.149. Its narrow interval would require checking whether the raw scale was continuous despite Methods describing above-average indicator coding.
For this sensitivity check we assume a binary outcome (AHI ≥15 versus below 15) and a binary predictor (FEV1 above versus below the mean, coded one unit apart). The Methods leave ties at the mean unspecified. With 842 independent, unweighted observations in an ordinary unpenalized logistic fit with an intercept, the conventional standard error cannot be below 4/√842 = 0.138. The information per observation is at most one quarter, and the centered sum of squares of a binary indicator is at most 842/4. Other free slopes cannot increase the available information. The Table 4 coefficient and Wald statistic imply 0.016. The binary bound does not apply to a per-unit continuous effect. Alternative scales, tests, other fits or variance methods would require documentation.

For the 14 univariate and 12 adjusted rows, independent nearest-rounding envelopes flag 14 and 7 β/OR mismatches, 7 and 5 Wald/P mismatches, and 12 and 7 failures of OR log-centering respectively. These are overlapping conditional checks. The fitted covariate sets also need clarification. Results discuss several adjustments including CCI, absent from Table 4's rows and footnote. Discussion combines a reference to univariate regression with adjustment for age, smoking, CCI and FEV1. Aggregate tables cannot identify an intended adjusted estimate.

## Counts and the adjacent claim

Table 1 gives below-50% counts by ascending AHI category of 169, 190, 51 and 24 (434). Grouping GOLD III and IV together in Table 5 gives 173, 165, 54 and 20 (412). Both total 842 across identical AHI margins. If the same threshold defines severe disease, the counts differ. For AHI ≥15 the Table 1 OR is (75×289)/(359×119) = 0.5074 (Pearson χ² 16.754 vs printed 10.047). In Table 5 the OR is (74×310)/(338×120) = 0.5656. For ≥5 the two ORs become 0.6305 and 0.4925. The first approaches 0.632 but gives an ordinary CI 0.472–0.841 and P about 0.0017. Changing the cutoff does not reproduce the whole tuple.

All four Table 5 Pearson tests reproduce by comparing each AHI category with the rest across four GOLD grades. For 15 to <30, the within-grade proportions are 22/110, 47/320, 38/304 and 16/108 (20.0%, 14.69%, 12.50%, 14.81%). The adjacent Results describe a decrease with P <0.001. The table gives χ²(3) = 3.652, P = 0.302. An equally spaced trend test gives P = 0.185, and severe vs remaining grades P = 0.227. The ≥30 column does decrease, P = 0.000104, and the <5 column increases, P ≈ 0.000002. A combined comparison would ask a different question. These checks leave the reported direction of the severe contrast plausible while the precise magnitude, uncertainty and explanation of the shared numbers remain unresolved.

## Sensitivity to signs and markup

The [frozen rule](../number-overlap/README.md) requires six consecutive numbers including four distinct qualifying decimals. In the journal record, a space separates the minus sign from 0.459. Treating the sign as part of that number restores a six-token match with each of the other two records. The original preprint-to-2019 match remains ten tokens. See [three-record comparisons](contrasts.csv).

For a narrow diagnostic, we joined a detached ASCII or Unicode minus to the following numeral after an equals sign, opening parenthesis or opening square bracket. We also tested removing tag-shaped text before decoding character entities with the same tag matcher. Reversing the markup order alone changed no numerical sequences here. That does not validate all markup or mathematical comparisons.

Across the 12,255 non-MED records, the sign rule changed 24 token sequences and 15 lists of qualifying windows including their positions. For the 9,874 new broad-only fields the numbers were 15 and eight. Each scope gained one start on balance, with no change in which records qualified. The combined rule gave the same counts. [Counts](sensitivity.csv) cover eligibility only. We rescored just the three records above and left the archived screen intact.

## Reproduction

Run `python3 -B research/abstracts/nonmed-respiratory/check.py` with [the regression inputs](regression.csv). For each row it allows half a last digit on both sides of a rounded value and treats P < 0.001 as a bound. It compares exp(β) with OR, the upper tail of a one-degree-of-freedom chi-square with P, and the product of the confidence limits with the squared OR. A failed condition is sufficient for a discrepancy under that convention. Passing separate checks need not establish joint consistency. Table 5 calculations use independent counts and equally spaced grade scores for the trend test.

The optional parser check uses the retained non-MED pages and the original PubMed XML files.

```sh
p=research/abstracts/nonmed-respiratory
out=$(mktemp -d)
python3 -B "$p/sensitivity.py" --folder "$NONMED" --root "$PUBMED" --out "$out"
cmp "$p/sensitivity.csv" "$out/sensitivity.csv"
cmp "$p/contrasts.csv" "$out/contrasts.csv"
```
