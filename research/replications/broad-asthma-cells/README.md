# Asthma variables in the first 100,000 broad records

Of [3,852 flags across 1,114 papers](../../fulltext/broad/reviewed.csv) through record 100,000, **24 flags in 21 papers concern an asthma variable**. The original reviews classified 16 flags in 14 papers as numerical or table discrepancies. Only one flagged test used asthma as the regression outcome. Its paper already has a [separate analysis](../pollution/README.md).

The [evidence table](evidence.csv) identifies each flagged location by review ID, article version, XML table, row and column. It includes the published numbers, recalculation, interpretation, original verdict and source digest. The count is per flagged cell. Two papers each contribute two checks on the same regression row, and one contributes two group percentages.

| Asthma variable | Discrepancy | Screening mismatch | Plausible rounding | Total |
|---|---:|---:|---:|---:|
| Diagnosis or status | 8 | 4 | 1 | 13 |
| Covariate or group comparison | 7 | 0 | 0 | 7 |
| Family history | 0 | 1 | 1 | 2 |
| Regression outcome | 1 | 0 | 0 | 1 |
| Estimated attributable deaths | 0 | 0 | 1 | 1 |

Selection used the variable attached to the flagged number, including column headings, parent rows and reference groups. For example, the row labelled “Yes” in [Table 3 of the antitrypsin study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10889736/) belongs to asthma history. Its odds ratio of 1.53 exceeds the upper limit of 1.43. Three combined asthma and COPD cells cannot separate the conditions. They are excluded, as are wheezing alone, drugs, biomarkers, other outcomes in asthma studies and diagnoses that merely share a table with asthma. Study-level classifications therefore give a different count. These checks cover flagged entries only.

## What the surrounding numbers establish

- **Counts and percentages.** [Table 7 of the reflux study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11974629/) prints 2/40 as 10%. The count gives 5%. Together with 4/42 it accounts for all six cases in Table 1 and reproduces the reported Pearson P of 0.432. Changing the numerator to four would give P = 0.942. In [the COPD cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC9898364/), the percentage for women differs from the printed fraction. Comparing the counts with those for men still gives P below 0.001.
- **Regression entries.** In [Table 5 of the influenza vaccine study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9872545/), replacing −10.130 with −1.130 would simultaneously explain the odds ratio of 0.323, Wald statistic of 2.629 to within 0.001 and P of 0.105. This is a possible transcription explanation. In the [vaccine effectiveness study, Table 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC11925275/), the asthma interval implies a log standard error of 0.418 under a symmetric Wald calculation, compared with 0.3135 in the table. The results repeat the estimate, odds ratio, interval and P value. The printed and reconstructed P values are both below 0.05.
- **Fatigue.** In [Table 2 of the post-COVID study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12552793/), 18/19 and 48/56 reproduce the fatigue percentages and a crude odds ratio of 3. The two-sided Fisher P of 0.4337 rounds to the reported 0.43. The corresponding log-Wald interval is about 0.35–25.71. The printed 0.9–1.32 excludes its own estimate. The inferred denominators and calculation method remain conditional.
- **Family history.** The [original review](../../fulltext/broad-review-30000/adjudications.csv) treated BREV30000-124 as a screening mismatch because the t check encountered a binary row. That does not explain the printed P of 0.523. [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11492410/) gives one versus two participants with a family history in groups of 15. Uncorrected Pearson gives 0.543 and two-sided Fisher gives 1. The specific calculation remains unresolved. The original verdict is retained for traceability.
- **Rounding.** Four apparent fractions are yes/no splits. The denominator is the sum of the counts. Two other percentages can arise from rounding twice. For [attributable asthma deaths](https://pmc.ncbi.nlm.nih.gov/articles/PMC9949658/), rounding the estimated counts to 4 and 486 permits an underlying proportion from about 0.719% to 0.927%, compatible with 0.9%.

## Verification and scope

Checked 29 December 2026 UTC. The [PMC inventory](../../discovery/pmc/versions.csv) lists only version 1 for each of these 21 papers. All matched [Europe PMC](https://europepmc.org/) records by PubMed ID and PMCID. None returned a linked correction or retraction. A preprint link does not supply a correction. Unindexed changes are possible. The original reviews remain unchanged, and alternative values above are sensitivity checks.

Run `python3 check.py` with Python 3.10 or later. It reads the fixed prefix of the review ledger, verifies the selected review keys, rebuilds the evidence table and prints the supplementary calculations. The optional `--cache` check requires the original local XML copies for all 1,114 flagged papers. It compares hashes and validates the selected table locations. XML indices start at one, including headings. The numeric columns follow the original screen and can refer to related cells in the same row. The checks use aggregate values only.
