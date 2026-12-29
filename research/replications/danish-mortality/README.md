# Mortality after an asthma diagnosis in Denmark

[Tupper et al., BMJ Open 2021](https://doi.org/10.1136/bmjopen-2021-049243) studied 785 people who developed asthma. Of these, 76 died during follow-up. Three reported 95% intervals are too narrow for that number of deaths under the conventional analysis described below. They concern employment, marital status and a number in the abstract about men. **The main estimate for physical activity passes this check.** The check cannot tell us the correct estimates or establish a causal effect.

## What can be checked without statistical assumptions

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8491292/#T1) divides the 785 people into 709 alive and 76 dead. The Results report complete follow-up. Four of the [22 rows of counts](counts.csv) fail addition.

| Characteristic | Reported total | Alive | Dead | Sum |
|---|---:|---:|---:|---:|
| Men | 290 | 136 | 19 | 155 |
| Former smokers | 260 | 241 | 33 | 274 |
| Current smokers | 174 | 150 | 19 | 169 |
| At least 10 years of education | 167 | 150 | 23 | 173 |

The smoking categories give 85 deaths and the education categories give 82. The age and marital-status categories each give 76. The prose also reports 495 women, consistent with 290 men in total. These checks do not identify the correct subgroup values.

The abstract gives 2.38 as the upper limit for men. The Results and [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8491292/#T2) both give 2.93. Both versions and the count differences appear in the deposited [revision file](https://pmc-oa-opendata.s3.amazonaws.com/PMC8491292.1/bmjopen-2021-049243.draft_revisions.pdf), including PDF pages 6, 21–22, 78, 94 and 96. The [published PDF](https://bmjopen.bmj.com/content/bmjopen/11/10/e049243.full.pdf) and the deposited XML agree on these entries.

## What depends on the analysis

In a conventional survival analysis, the number of deaths limits how precisely two groups can be compared. With 76 deaths even the most favorable split gives an upper confidence limit at least 2.458 times the lower limit, rounded to three decimals. We allowed each printed value to vary by 0.005 to give the reported intervals the greatest possible width.

| Location and comparison | Ratio and limits | Minimum deaths from width | Meets minimum with 76 deaths |
|---|---|---:|---|
| Abstract, men vs women | 1.83 (1.14–2.38) | 112 | No |
| Table 2, adjusted, men vs women | 1.83 (1.14–2.93) | 69 | Yes |
| Table 2, adjusted, not employed vs employed | 1.04 (0.87–1.25) | 444 | No |
| Table 2, adjusted, single vs married | 2.16 (2.06–4.40) | 106 | No |
| Table 2, adjusted, active vs inactive | 0.53 (0.33–0.85) | 66 | Yes |

The employment interval could be centered correctly on the log scale and still be too narrow. The marital-status interval and abstract interval for men also fail the separate midpoint test. For marital status, the same limits appear in the Results and abstract. The three failures refer to distinct displayed estimates. They do not establish three independent failures in the underlying analysis.

The [complete ledger](intervals.csv) includes all 27 estimates with intervals in Table 2 and the alternate abstract value for men. The continuous fruit-intake measure is outside the binary-indicator width check. The other 26 table rows are group contrasts. The event ceiling uses all 76 deaths even for contrasts between two of several categories. Excluding observations would only tighten this ceiling.

The paper describes a Cox regression with age as the time scale, followed by backward elimination. For a 0/1 indicator, each event contributes at most 1/4 to the information for its coefficient under ordinary unweighted partial likelihood. The [derivation and limits](../direct-asthma-p-range-2/precision.md) cover inverse-information log-Wald intervals and the conventional profile likelihood ratio check. With d deaths and z the 97.5th percentile of a standard normal distribution, the required log width is at least 4z/√d. The midpoint test applies only to log-symmetric intervals. See the [Cox partial likelihood notes](https://web.stanford.edu/class/stats305b/notes/Survival_II.html) and [variance and tie options](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/coxph.html). The paper does not specify every option. Weighting, robust covariance, a different contrast, a different endpoint or a different estimation method would need separate checks. The data and statistical output were unavailable.

A separate conditional check concerns body mass index in Table 1. If the parenthetical quantities are sample standard deviations for those same two groups, combining 26.4 (4.2) and 27.1 (4.6) gives an overall standard deviation at most 4.294 after rounding. The printed overall entry is 26.5 (12). That row does not explicitly define the parentheses.

## Later uses and limits

On 29 December 2026 [PubMed](https://pubmed.ncbi.nlm.nih.gov/34607861/) showed no linked correction. The version inventory listed one XML version. This does not exclude other changes. Five citing articles were returned by PubMed. None of the five inspected XML texts repeated the three disputed intervals.

- [PMID 40599545, ref 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC12209392/), [PMID 40192932, ref 106](https://pmc.ncbi.nlm.nih.gov/articles/PMC11977067/) and [PMID 39890876, ref 30](https://pmc.ncbi.nlm.nih.gov/articles/PMC11785945/) discuss physical activity.
- [PMID 35350274, ref 18](https://pmc.ncbi.nlm.nih.gov/articles/PMC8958218/) discusses comorbidities.
- [PMID 40272211, ref 46 and Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig4-17534666251333965) shows 2.87 (1.04–7.90) for myocardial infarction. The Danish estimate of 2.87 (1.04–7.89) compares people with and without a previous infarction within the asthma cohort for death from any cause. That is a separate question from the review’s comparison of cardiovascular deaths in people with and without asthma. The [Figure 4 reconstruction](../cardiovascular-mortality/README.md) follows this estimate and the other 13 entries through the pooled analysis.

## Reproduction

Run from the repository root. The script uses the shared precision calculations in the neighboring directory. The two CSV files can be rebuilt offline. The optional XML check compares every transcribed count and Table 2 interval with the [deposited file](https://pmc-oa-opendata.s3.amazonaws.com/PMC8491292.1/PMC8491292.1.xml) after verifying its SHA-256 digest.

```sh
python3 -B research/replications/danish-mortality/check.py
python3 -B research/replications/danish-mortality/check.py --xml /path/to/PMC8491292.1.xml
```
