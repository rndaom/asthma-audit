# Cardiovascular mortality in the earlier nine-report review

[Zhang et al. (2022), Figure 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8968068/#F7) gives a pooled relative risk of **1.25 (95% CI 1.14–1.38)**. Its nine printed rows reproduce that result. Two reports follow the same Danish clinic cohort. Keeping either one gives **1.22 or 1.25**, with both intervals above 1 under the review’s fixed-effect calculation.

## Which comparisons overlap?

[Ulrik and Frederiksen (1995)](https://pubmed.ncbi.nlm.nih.gov/7606941/) and [Ali et al. (2013)](https://pubmed.ncbi.nlm.nih.gov/23471206/) each describe 1,075 people with asthma recruited in 1974–1990. The [later TRAIL study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8529759/#Sec2) identifies both publications as earlier descriptions of its Frederiksberg cohort in Methods, references 17 and 18. Ulrik reports a mean 8.6 years of follow-up. Ali follows the cohort through 2011. Their combined weight is 10.8%. Follow-up length and cause definitions may differ. We cannot determine the precise overlap in deaths, controls or the correlation between estimates.

Four reports also appear in [Jiang et al. (2025), Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/#fig4-17534666251333965). They are He, Lemmetyinen, Ng and Strand. The two reviews therefore offer partly shared evidence. They sometimes select different comparisons. For example, Zhang’s 1.41 matches [current asthma](https://pmc.ncbi.nlm.nih.gov/articles/PMC7809422/#Fig2), while Jiang’s 1.27 matches the [overall asthma comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC7809422/#Fig1).

## Removal checks

We used the printed log ratios and standard errors throughout this table. Each interval uses the review’s independence assumption for the retained rows.

| Rows retained | Reports | Pooled ratio (95% CI) | I² |
|---|---:|---:|---:|
| All | 9 | 1.251 (1.137–1.376) | 13.4% |
| Omit Ali | 8 | 1.220 (1.107–1.345) | 0% |
| Omit Ulrik | 8 | 1.247 (1.130–1.377) | 23.8% |
| Omit both clinic reports | 7 | 1.214 (1.097–1.343) | 0% |
| Omit both and Ng | 6 | 1.216 (1.099–1.346) | 0% |
| Only the four shared with Jiang | 4 | 1.197 (1.062–1.349) | 0% |
| Omit the four shared reports and both clinic reports | 3 | 1.259 (1.041–1.523) | 0% |

These checks show how much the summary depends on the selected reports. The last row retains Lange, Markowe and Vandentorren. We could verify the cardiovascular estimate for only one of those three. A narrow interval cannot resolve differences in populations, follow-up or endpoints.

## Source checks

[The nine-row ledger](rows.csv) links each paper and records the comparison we could verify. Blank primary estimates indicate that the specific cardiovascular result was unavailable. The `shared_with_jiang` column refers only to reports in Jiang’s mortality figure.

* **Four matching point estimates.** We checked [He, Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7809422/#Fig2), [Lemmetyinen’s thesis, Study III, Table 9, p. 43](https://helda.helsinki.fi/server/api/core/bitstreams/9eab7a09-343a-44ef-a124-df524ed89317/content#page=55), [Strand, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5988076/#T2) and the indexed text of [Vandentorren, Table 4](https://publications.ersnet.org/content/erj/21/3/462.full). The first three report hazard ratios. For all four, `ln(point / lower limit) / 1.96` reproduces the printed standard error to four decimal places. That explains how small differences in upper limits can arise. Using both source limits for these four alone gives 1.218 (1.089–1.362), compared with 1.220 (1.091–1.365) from the plot.
* **Ng.** Figure 7 gives 0.82 (0.19–3.54). The [2021 abstract](https://pubmed.ncbi.nlm.nih.gov/33819390/) gives a cardiovascular mortality hazard ratio of 0.91 (0.21–3.89). [Zhang’s Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8968068/#T1) pairs the 2021 label with reference 39, the [2020 respiratory paper](https://pubmed.ncbi.nlm.nih.gov/32810754/), and the 2020 label with reference 43, the 2021 cardiovascular paper. Both describe the same school cohort and a subgroup. We could not establish which analysis supplied 0.82. Substituting the abstract estimate and its log interval width gives 1.251 (1.137–1.377) for all nine.
* **Ali, Ulrik, Lange and Markowe.** Primary abstracts establish the populations and mortality comparisons. We could not verify their specific cardiovascular estimates. Total deaths across all causes cannot supply those counts. The [later TRAIL table](https://pmc.ncbi.nlm.nih.gov/articles/PMC8529759/#Tab3) compares causes among deaths with Danish population statistics and cannot substitute for either earlier comparison.

We checked sources on 29 December 2026. PubMed records for the review, the nine reports, the companion Ng paper and the TRAIL follow-up showed no linked errata or retractions in the retrieved records. Later updates and unindexed notices remain possible.

## Reproduce

Run `python -B research/replications/cardiovascular-mortality/earlier/check.py` offline. [The script](check.py) verifies all nine printed intervals and weights, then computes the weighted mean of log ratios with weights 1/SE² and normal 95% limits. It reproduces Q = 9.23 on 8 degrees of freedom and Z = 4.59. The calculations preserve the review’s effect scale. A hazard ratio alone does not determine a risk ratio at a specified time.
