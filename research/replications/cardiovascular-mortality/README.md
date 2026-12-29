# Which deaths did the asthma review count?

[Jiang et al. (2025)](https://doi.org/10.1177/17534666251333965) asked whether people with asthma have a greater risk of dying from cardiovascular disease than people without asthma. [Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig4-17534666251333965) reports a relative risk of **1.26 (95% CI 1.05–1.51)**.

Five of the 14 plotted entries appear to answer a different question. Among people in asthma cohorts, did a heart condition predict **death from any cause**? Those entries carry **41.64% of the displayed weight**. This is the share of statistical weight in the published calculation. It says nothing about the percentage of patients or deaths.

The strength of the source evidence varies. Three matches accounting for 21.59% are visible in two primary tables and one primary abstract. Two more, accounting for 20.05%, rely on indexed text of the same paper as the abstract. Removing all five in a reconstruction leaves a positive association, 1.21 (1.04–1.42). Which studies to combine and how much uncertainty to allow remain open questions. The figures below are sensitivity analyses. They do not establish a corrected risk for individual patients.

The same review also combined [30 estimates of cardiovascular disease from 22 papers](incidence/README.md). We checked how the choice of outcome and repeated study populations affect that separate analysis. A [comparison of two coronary conditions](angina-comparison/README.md) and an [earlier mortality review](earlier/README.md) have their own source checks.

## Trace the five entries

[The input table](figure4.csv) follows Figure 4 from top to bottom, numbering the 14 entries from one. The review identifies ten references for this analysis in its Results section. Its eligibility criteria specify a comparison with people without asthma.

| Row | Figure 4 estimate and weight | What the source measured |
|---|---|---|
| 9, Backman | 1.43 (1.20–1.71), 9.16% | [Table 4, model 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5492099/#T0004) gives the same estimate for ischaemic heart disease as a predictor of all-cause mortality. All 2,055 participants were in the study’s asthma cohort, which also admitted highly suspected cases. |
| 12, Tupper | 2.87 (1.04–7.90), 2.41% | [Table 2, univariate model](https://pmc.ncbi.nlm.nih.gov/articles/PMC8491292/#T2) gives 2.87 (1.04–7.89) for a previous myocardial infarction. Of 785 people with incident asthma, 13 had a prior infarction and four of those died. The 57,053 in the review’s Table 1 refers to the larger parent cohort. [Separate checks of this study](../danish-mortality/README.md) concern other estimates. |
| 13, Carter | 1.81 (1.75–1.87), 10.02% | [The abstract](https://pubmed.ncbi.nlm.nih.gov/30846341/) gives these values for the contribution of heart failure to all-cause mortality in asthma. The paper also compared patients with matched controls for other analyses. |
| 11 and 14, Carter | 1.04 (1.01–1.07), 10.03% and 1.07 (1.04–1.10), 10.02% | The [indexed results](https://www.scribd.com/document/1069881407/Association-of-Cardiovascular-Disease-with-respiratory-disease) give both values in the asthma paragraph referring to Table 3 and Figure 2, for ischaemic heart disease and atrial fibrillation respectively. This paragraph also gives the heart failure result. The search text interleaves two columns. The publisher’s full typeset table was unavailable for independent visual verification. |

These source distinctions matter even if all the figures in the original studies were calculated correctly. Heart failure as a predictor and cardiovascular death as an outcome play different roles. Changing a hazard ratio to a risk ratio cannot change the exposure, cause of death or comparison group.

## Check what happens to the pooled estimate

The calculation uses the ratios and limits as displayed, recalculating all weights after each exclusion. The interval in the last column uses a small-sample adjustment that prevents the standard error from shrinking below the conventional one. A ratio of 1 means equal risk.

| Entries kept | Rows | Reconstructed ratio and conventional 95% CI | I² | Modified Hartung–Knapp 95% CI |
|---|---:|---:|---:|---:|
| All displayed entries | 14 | 1.261 (1.056–1.507) | 98.3% | 1.037–1.534 |
| Omit Backman and Tupper | 12 | 1.218 (1.007–1.473) | 98.6% | 0.984–1.507 |
| Also omit Carter’s heart failure entry | 11 | 1.109 (1.041–1.181) | 61.1% | 1.006–1.222 |
| Omit all five within-asthma matches | 9 | 1.214 (1.037–1.421) | 49.6% | 1.009–1.461 |
| Also retain only the broader outcome from each of two overlapping pairs | 7 | 1.262 (1.040–1.531) | 57.9% | 0.992–1.606 |
| Also omit an external population comparison, leaving rows 1–6 | 6 | 1.156 (1.033–1.292) | 0.0% | 0.998–1.338 |
| Also omit the two least traceable estimates, Bellia and Ng | 4 | 1.153 (1.029–1.291) | 0.0% | 0.959–1.386 |

The middle estimate can rise after exclusions because removing an entry changes both which comparisons are included and how they are weighted. I² describes variation across reported estimates relative to their precision. A value of zero in the smaller sets cannot establish that their methods or populations are comparable.

The paper’s 1.26 is reproducible to two decimals. Our lower limit rounds to 1.06 versus the published 1.05, and I² differs by about 0.2 percentage points. The [individual weights](weights.csv) differ from the printed ones by at most 0.072 percentage points. More precise inputs and the original statistical commands would be needed to explain the residuals.

## Repeated cohorts and different comparison groups

- **Rows 3 and 8.** [Strand et al., Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5988076/#T2) uses the same 14,917 people with asthma and 431,429 comparators. The 50 coronary deaths in the asthma group fall within the 182 cardiovascular deaths by the study’s diagnostic code definitions. These entries together carry 17.43% of Figure 4.
- **Rows 2 and 10.** [Galobardes et al.](https://doi.org/10.1136/thx.2007.086744), the only cited Galobardes paper in the analysis, was published in 2008. The paper followed 9,544 former students for mortality. The asthma column of [indexed Table 3, model 3](https://citeseerx.ist.psu.edu/document?doi=d4da4e45b6cb5c5fc955f7e17e92f46c5e58fd0c&repid=rep1&type=pdf#page=4) matches both point estimates and all four limits, for 600 cardiovascular and 399 coronary deaths overall. Figure 4 labels the second entry 2015. We treat it as the same 2008 source for sensitivity analysis. The indexed copy could be searched but the direct PDF link returned 404. The year and the exact mapping remain unconfirmed.
- **Row 7.** [Torén et al.](https://pubmed.ncbi.nlm.nih.gov/8671564/) compared 58 observed deaths from ischaemic heart disease with 29.9 expected among 262 patients with severe asthma requiring prolonged oral steroid treatment. The abstract gives 1.9 (1.4–2.4). Recentring the log interval around 1.9 gives 1.45–2.49 as plotted. This comparison uses an external expectation. Table 1 in the review gives 273 people.
- **Rows 11, 13 and 14.** The three Carter estimates come from the same asthma population. A patient could have several heart conditions. The joint covariance of these estimates cannot be recovered from the published intervals.

[All 37 calculations](sensitivity.csv) include the four possible choices of one outcome per Galobardes and Strand pair, both with and without Torén. After removing the five within-asthma entries, these choices give ratios from 1.261 to 1.293 with Torén and 1.156 to 1.182 without. The conventional intervals stay above 1 in all eight cases. The modified intervals include 1 in five. All eight analyses use overlapping information.

### What did the published sensitivity analysis omit?

[Supplemental Figure S4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#suppl1-17534666251333965) has 14 points. Omitting one Figure 4 row at a time reproduces the horizontal positions of all 14 centers to within 1.08 pixels in the original 885 × 590 graphic. Omitting just the heart failure row gives 1.157, the leftmost point. Omitting the entire Carter paper gives 1.266 (1.098–1.461). They answer different sensitivity questions.

For [the visual check](figure_s4.csv), x starts at zero on the left. The outer tick positions are 82 and 821 pixels at the displayed labels 1.01 and 1.61. Marker centers are the midpoints of the leftmost and rightmost pixels of each ring. The linear calibration uses those two ticks only. The inner ticks at 138, 392 and 696 display 1.05, 1.26 and 1.51. The comparison concerns centers, with uncertainty from rounded labels and inputs. It cannot establish the exact software command or reproduce the unrounded confidence limits.

## Other sources and conversion limits

[He et al., Figures 1 and 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7809422/) distinguished any history of asthma from current asthma. The first entry of Figure 4 aligns with the broader fully adjusted comparison of 1.27 (0.99–1.64). This was a US survey, although Jiang Table 1 labels it China. For [Lemmetyinen et al.](https://pubmed.ncbi.nlm.nih.gov/29461632/), the [author’s thesis, Study III, Table 9, printed p. 43](https://helda.helsinki.fi/server/api/core/bitstreams/9eab7a09-343a-44ef-a124-df524ed89317/content#page=55) gives 82 versus 136 cardiovascular deaths and the adjusted hazard ratio 1.23 (0.93–1.63). The same values appear in row 4.

[The Bellia abstract](https://pubmed.ncbi.nlm.nih.gov/17890479/) reports 210 people with asthma and 1,023 controls. It gives mortality rates and the distribution of causes of death. It does not identify the ratio in row 5. [The Ng abstract](https://pubmed.ncbi.nlm.nih.gov/33819390/) reports 0.91 (0.21–3.89) for cardiovascular death. [An earlier review, Figure 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8968068/) gives 0.82 (0.19–3.54), close to row 6. The two complete journal tables were not available for verification. A different model or subgroup could explain the choice.

Jiang describes converting hazard ratios using `[1 − (1 − r)^HR] / r`, where `r` is the reference risk. For a hazard ratio between 0 and 1, this moves the result toward 1, so it cannot turn Ng’s 0.91 into 0.82. The review does not provide a row-by-row ledger of the reference risks. [Five illustrative calculations](illustrations.csv) substitute crude reference death fractions. For example, 136/1,889 gives about 1.220 for the Finnish estimate and 72/772 gives about 2.627 for the Danish estimate. These fractions may differ from adjusted, time-specific risks in censored cohorts. Similarity to an original hazard ratio alone cannot show that conversion was skipped.

## Reproduce and check the limits

From the repository root, run `python3 -B research/replications/cardiovascular-mortality/recalculate.py --check`. The calculation needs only Python’s standard library. Omitting `--check` regenerates the four derived CSVs. The input is a transcription of [the published image](https://pmc-oa-opendata.s3.amazonaws.com/PMC12035221.1/10.1177_17534666251333965-fig4.jpg), SHA-256 `3d6f1a6a18b5105c246d2375a3f3007f5f3a5c1bd1617c818816d3d014f7cc97`. The marker measurements are included in the script.

The reconstruction takes natural logs, estimates each standard error as `log(upper/lower) / 3.92`, estimates between-study variance with DerSimonian–Laird and uses inverse-variance random effects. It treats the selected entries as independent to approximate the published analysis. This assumption is questionable for shared cohorts. The conventional limits use 1.96. The Hartung–Knapp columns use a t multiplier with one fewer degree of freedom than the number of rows and a variance factor equal to weighted residual sum of squares divided by that degree count. The modified variant sets the minimum factor to one. These choices are sensitivity checks. The article specifies random effects without giving the complete fitting commands.

On 29 December 2026 the PubMed entries for the review and its ten cited papers had no linked correction or retraction in the records checked. Carter’s [linked commentary](https://doi.org/10.1016/j.jacc.2018.11.068) is separate. [A later review repeats the published cardiovascular mortality result](citations/README.md). Access to abstract text alone was sufficient to repeat it. We cannot tell which sections the later authors consulted. These checks concern the evidence behind one summary. They establish neither intent nor a change in clinical care.
