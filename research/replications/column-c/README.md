# Can the published numbers belong together?

**Follow-up to Column C · Public records reviewed 28 December 2026**

A study of 130 children reports a difference in cough response that its own counts do not support. A separate check of six tables now finds that **45 of 46 printed pairs of test statistics and p-values disagree** under conventional two-sided t-tests for the stated group sizes. The discrepancies extend across symptoms, lung function, inflammatory markers and anatomy. This is enough to justify a formal request for the original analysis output.

The public evidence cannot establish who made the errors or whether anyone acted deliberately. No patient-level records, dispensing logs or original plotting projects were available. The checks below concern three selected papers. They cannot estimate the prevalence of misconduct or tell a patient to change treatment.


## 1. A clinical claim and six tables

[Cao, Wang and Deng, 2023](https://www.wjgnet.com/2307-8960/full/v11/i31/7610.htm) compared two groups of 65 children with cough-variant asthma. The paper says the added treatment improved the response rate. Table 2 labels both groups as controls. We used the results narrative to identify the groups. Swapping them would leave the two-sided tests unchanged.

| Response comparison | Result |
|:---|---:|
| Combination group | 63 of 65 |
| Control group | 59 of 65 |
| Difference in response rates | +6.2 percentage points |
| Approximate 95% interval, Newcombe method | −2.8 to +15.9 points |
| Printed p-value | 0.001 |
| Recalculated, two-sided Fisher exact | 0.2735 |
| Recalculated, uncorrected Pearson chi-square | 0.1443 |
| Recalculated, Pearson with all three response categories | 0.1981 |

The data are compatible with no benefit and with a range of possible effects. Neither the binary count nor a three-category comparison supports the paper's stated significance. [Table 2 in the journal PDF, p. 7614](https://f6publishing.blob.core.windows.net/1aaf49c9-4c91-40b6-88cf-356eb8b46b55/WJCC-11-7610.pdf#page=5)

### A test of the printed numbers alone

A t-statistic describes the size of a difference relative to its uncertainty. Once the type of test and degrees of freedom are known, its p-value follows mathematically. Checking whether the two agree requires no patient records.

For example, Table 6 gives **t = 0.794 and p = 0.001** for CD8 before treatment. The printed t implies a two-sided p of **0.428–0.430**. Using the group means and spreads instead gives about **0.619**. These are three different answers. The paper's narrative also describes no initial difference. [Table 6 in the archived paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/#T6)

[All 46 published pairs and their allowed intervals](pairs.csv)

The 46 pairs include 32 comparisons between groups and 14 before-and-after comparisons. We allowed rounding of each number by half its final printed digit. Each t could use **any** degrees of freedom from 64 to 128. This covers a paired test with 65 observations, a pooled independent test with 65 in each group, and Welch's test for these equal sample counts. The only potential overlap is the post-treatment FEV₁/FVC comparison. Overlap means that this check alone cannot rule it out.

- **31 of 32** between-group pairs and **14 of 14** before-and-after pairs miss that deliberately broad interval.
- **10 p-values** are too small for their t-statistics at *any* positive degrees of freedom in an ordinary two-sided t-test, even after rounding. A Student t distribution has heavier tails than the limiting normal distribution.
- A single shifted column cannot account for the whole pattern. Reassigning all 46 p-values in any order across all six tables, using each printed entry at most once, allows **at most six** compatible pairs. Within their original tables, the maximum is three.
- Treating differences up to 0.001 as rounding or truncation still leaves **43** mismatches. Even allowing either a one-sided test in the observed direction or a two-sided test with that wider tolerance leaves **42**.
- We verified the transcription against [the archived HTML](https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/). A second calculation using numerical integration agreed with the first calculation to within 0.00000000004 in absolute probability. The two calculations use the same source data.

The standard check treats printed decimals as reported p-values. A censored value such as “below 0.001”, an adjusted comparison, different sample sizes or a mislabeled statistic needs different interpretation. The article provides no row-level analysis output documenting such exceptions. These are related diagnostics of one paper. The mismatch counts must not be added together or treated as independent acts.



### One conclusion changes when recalculated

For IL-6 after treatment, [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/#T5) prints p = 0.012. Its printed t = 1.891 implies p around 0.061–0.063. Recomputing from 20.36 ± 4.54 and 21.9 ± 5.47 gives t ≈ 1.75 and p ≈ 0.083. Under a pooled two-sided test, even generous rounding gives p ≈ 0.073–0.095. Both checks move this comparison above 0.05. Other outcomes still fall below 0.05 on recalculation.

Two further checks address different questions. The means and SDs fail to reproduce **30 of 32** between-group t-statistics, including all 16 post-treatment comparisons. For paired tests, any child's before-and-after change must have a group SD between the absolute difference and the sum of the two SDs. **Six of 14** within-group t-statistics fall outside the resulting limits even with rounding. The reported method does not distinguish paired from unpaired tests.

### Could 68 children have stopped coughing?

[The methods on p. 7612](https://f6publishing.blob.core.windows.net/1aaf49c9-4c91-40b6-88cf-356eb8b46b55/WJCC-11-7610.pdf#page=3) require cough disappearance for the strongest category and define zero on the symptom scale as no cough. **If both tables assessed the same time window**, Table 2 requires more children at zero than Table 3 can accommodate.

| Group | Strongest response | Post-treatment cough score | Maximum possible zeros |
|:---|---:|---:|---:|
| Combination | 38 | 0.56 ± 0.54 | 31 |
| Control | 30 | 0.97 ± 0.47 | 12 |
| Total | 68 | | 43 |

For example, give 30 controls a score of zero. To obtain the printed average, even spreading the remaining scores as evenly as possible requires an SD of at least 0.900. The paper reports 0.47. This remains a problem with fractional scores. It is **conditional** because an end-of-treatment assessment and an average over earlier days can yield different answers. A translation of “marked improvement” as complete disappearance could also matter.

Separate from the timing question, a score confined to 0 through 3 with a mean of 2.26 in 65 controls can have a sample SD of at most about 1.31, allowing rounding. Table 3 reports 1.63 before treatment. Diaries and a scoring key would help establish whether the reported scale was the one used.

### A lung-function cross-check

[Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/#T4) gives the combination group a post-treatment first-second volume of 3.43 ± 1.25 L and peak flow of 3.56 ± 0.78 L/s. The average volume looks smaller than the peak flow sustained for one second. The spreads make those summaries hard to reconcile.

Assume the same 65 children, an early peak, and measurements calculated consistently from the same set of acceptable efforts under the [ATS/ERS spirometry standard, start of test and Table 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC6794117/). Then each first-second volume must fit below the volume obtainable by maintaining that child's peak flow for a second. Under those assumptions **one of the four group-by-time comparisons fails**. The effect is small enough that separate peak processing or selection rules deserve investigation. The paper does not document those details. This check carries less weight than the direct arithmetic discrepancies.

<details><summary>Show the symptom and spirometry calculations</summary>

For n children, z zero scores, mean m and population variance v, the squared sum cannot exceed n−z times the sum of squares. Hence z ≤ nv/(v + m²). We lowered m and raised the SD by 0.005 and allowed both population and sample SD conventions. For a score between 0 and 3, sample variance is at most n·m·(3−m)/(n−1).

Let X be first-second volume and Y peak flow multiplied by one second. The standard uses the tangent at peak flow to define time zero. If the peak occurs at time τ within the first second, the volume there is τ times peak flow and the remaining volume cannot exceed (1−τ) times peak flow. This accounts for the back-extrapolated start. Choosing the largest peak over the same acceptable maneuvers preserves the inequality.

For 0 ≤ X ≤ Y, the average of X² cannot exceed the average of XY. The covariance cannot exceed the product of the SDs. Thus mean(X)·[mean(Y)−mean(X)] ≥ (64/65)·SD(X)·[SD(X)−SD(Y)]. Even the most favorable rounded left side is 0.47950 L² against a minimum right side of 0.56389 L². At least one recorded pair would need to depart from the inequality by more than 24 mL. This bound describes a required departure under the assumptions, not an observed child's measurement.

</details>

### Which product was actually given?

The [methods](https://www.wjgnet.com/2307-8960/full/v11/i31/7610.htm) name budesonide and salmeterol. The first code, H20010552, agrees with [budesonide aerosol in a government formulary](https://hrss.tj.gov.cn/zhengwugongkai/zhengcezhinan/zxwjnew/202012/W020201206005868511362.pdf#page=253). The second, H20140382, corresponds to [salmeterol plus fluticasone propionate](https://pharm.ncmi.cn/zysjk/ypjkyp/202312/t20231205_401006.html). The registry dates cover the study period. If that code is accurate, a second corticosteroid complicates attribution to salmeterol. A mistaken code is also possible. No public dispensing record settled this.

There are citation problems too. The article cites [a prostate surgery study](https://pubmed.ncbi.nlm.nih.gov/32210252/) as reference 4 alongside a childhood asthma prevalence claim, and [a Crohn’s disease review](https://pubmed.ncbi.nlm.nih.gov/31513295/) as reference 23 alongside a claim about lung function in children. Each passage also cites another paper. A numbering error could explain the mismatches.

## 2. How different would the lab definitions have to be?

[He et al., 2026, Tables II and IV](https://pjms.org.pk/index.php/pjms/article/download/12488/3194#page=3) studied 120 children in two groups. The broad response finding still checks out at 56/60 versus 47/60, Pearson p = 0.0185. The paper describes retrospective selection by treatment. These counts alone cannot establish causation.

The immune table fails if the same children and cell definitions were used for CD4%, CD8% and the per-child ratio. As a comparison, we applied the same rule to all four combinations in [Jin et al., Table III](https://pjms.org.pk/index.php/pjms/article/download/5749/1351#page=3), a separate paper cited by He. **All four Jin summaries clear this particular check.** That is a comparison of the test’s behavior, not a validation of the other paper.

We tested a specific alternative explanation. Suppose that CD4 stays the same, but the lab counts only a subset of the cells represented by the CD8 percentage when it calculates the ratio. Keep the same children and the same underlying denominator. The last column estimates how much the average CD8 percentage would have to shrink, at a minimum.

| He et al. | Printed ratio | Outer range with same cells | Minimum CD8 gap, percentage points |
|:---|---:|---:|---:|
| Added treatment, before | 1.30 | 1.006–1.096 | 2.56 |
| Added treatment, after | 1.74 | 1.171–1.296 | 4.60 |
| Control, before | 1.31 | 0.956–1.076 | 2.82 |
| Control, after | 1.43 | 0.937–1.089 | 3.94 |

For the group reported at 22.27% CD8 after treatment, this alternative would require a subset averaging about 17.67% or less. These are conservative mathematical bounds rounded down. They are **not measurements of omitted cells**. Other denominators, different children, changes to both cell definitions or transcription errors remain possible.

<details><summary>Show the subset calculation</summary>

Let X and Y be the reported individual CD4 and CD8 percentages, Z the subset percentage and R = X/Z. Write z and y for the corresponding means and d = y−z. Since 0 ≤ Z ≤ Y, the average of Z² cannot exceed that of ZY. The population SD of Z therefore satisfies σZ² ≤ zd + σZ·σY. Given a proposed maximum gap d, a conservative upper bound on σZ is [σY + √(σY² + 4yd)]/2. The mean of X must be at least mean(R)·z − σR·σZ. We searched for the smallest d that could satisfy this necessary condition, using the most favorable rounding at each step and sample SDs as conservative upper bounds. Passing this condition would not establish feasibility.

</details>

The [archive PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12927119.1/PMC12927119.1.pdf) matched the publisher PDF byte-for-byte. The five [Europe PMC data links](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/41737154/datalinks?format=json) point to cited literature. None contains the children's measurements. An [earlier study by the same authors](https://brieflands.com/journals/ijp/articles/149058) shares part of the recruitment period but differs in age eligibility and treatment. There is no basis here for concluding that children were counted twice.

## 3. What the larger image resolves

The [mouse lung study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13652110/#F2) has two distinct issues. Figure 2H measures elastic fibres. The separate asthma experiment appears in Figure 6.

**A pattern in the five exceptions.** [Blacklight](https://blacklight.science/posts/papers-report-rng-data/recipes/PMC13652110/) identified F33–F152. In the six ranges checked in the [archived workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13652110.1/NIHMS2212242-supplement-2.xlsx), **all 713 values after the first entry of each range** match a fitted sequence. One first entry also matches. The five differences are confined to C155, F33, F185, I45 and I196. Allowing more precision in the fitted coefficients cannot resolve them under the same seeds, limits and rounding rules. A special first-cell adjustment preserving totals could fit the numbers after using those totals. That adds information from the answer, so the count remains **714 of 719**. No provenance or intent follows from that extra fit.

**A larger image confirms the mismatch but cannot identify the rows used.** We checked the means and error bars on the [publisher’s 3312 × 3982 image](https://ars.els-cdn.com/content/image/1-s2.0-S2211124726009691-gr2_lrg.jpg), treating the bars as standard errors across four mice. These marks were not used in the first search over plotted dots and p-values. They come from the same graph.

| Reconstruction | Largest discrepancy on larger image |
|:---|---:|
| Use all 956 measurements | 13.27 pixels |
| Exclude 719 patterned values only | 7.68 pixels |
| Also omit L60–L63 | 1.03 pixels |
| Three other close reconstructions | At most 1.18 pixels |

All four close reconstructions differ from one another by less than 0.36 pixel in the bar positions. The calibration itself misses axis ticks by up to 1.18 pixels. Two solutions use the originally flagged F range and two do not. We cannot tell which values went into the graph. None of these exclusions is a proposed correction to the data.

**A change in the description of the asthma experiment.** The [2025 preprint](https://pmc.ncbi.nlm.nih.gov/articles/PMC12148055/#F6) and [2026 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13652110/#F6) report different amounts of allergen in their methods. All 233 populated cells in the corresponding [earlier](https://pmc-oa-opendata.s3.amazonaws.com/PMC12148055.1/media-2.xlsx) and later worksheets agree. A correction to the description could explain this. A restriction to wild-type animals could explain the middle plot’s three control dots, but the same grouping does not reproduce the lower plot. The worksheet labels do not conclusively identify individual animals.

The [related dissertation](https://digitalcommons.library.tmc.edu/utgsbs_dissertations/1567/) lists a public release on February 4, 2027. Its abstract does not provide the original measurements. The [linked sequencing deposit](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE297319) does not contain the microscopy measurement log.

## What could resolve the findings?

1. **Cao et al.** The most useful first document would be the statistical output matching each t and p in Tables 3–8, with sample sizes, degrees of freedom, sidedness and any adjustments. Next are the symptom assessment dates, score definitions, raw spirometry export rules and de-identified pharmacy records. The paper's data-sharing statement says no additional data are available.
2. **He et al.** Request the lab's cell definitions, per-column counts, ratio formula and de-identified paired summaries or equivalent aggregate cross-products. This would test whether the columns were intended to describe the same measurements.
3. **Gacha-Garay et al.** Request the image-to-animal key, measurement exports, plotting file, and a reconciliation of the methods across versions. These would discriminate between candidate explanations that the image alone cannot separate.

No correction or retraction resolving these questions surfaced in the public records checked for [Cao](https://pubmed.ncbi.nlm.nih.gov/38078144/), [He](https://pubmed.ncbi.nlm.nih.gov/41737154/) or [Gacha-Garay](https://pubmed.ncbi.nlm.nih.gov/42704712/). Indexes can lag. Direct PubPeer access and parts of the publisher and Crossref checks were unavailable. We made no contact with authors, journals or institutions. No finding establishes deliberate fabrication, concealment or patient harm.
