# Count and regression checks in a retracted bronchitis paper

The publisher [retracted this article on 21 June 2023](https://doi.org/10.1155/2023/9830847). The [original](https://doi.org/10.1155/2023/1816818) describes children with asthmatic bronchitis. The asthma search includes this record, but the diagnosis label alone does not establish an asthma cohort. These calculations concern the printed tables only. The retraction notice is separate evidence and does not identify these calculations as the reason for retraction.

## Counts and reported probabilities

[Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9957635/) combines the first two outcome categories into 45 of 49 versus 36 of 49. The third category contains the complements, 4 and 13. Swapping success and failure leaves a two-by-two chi-square statistic unchanged. The table prints **7.636 and 8.574** for those complementary comparisons, both with P < 0.001.

From the [published counts](counts.csv), both yield Pearson chi-square 5.765 and P = 0.0164, Yates-corrected P = 0.0328 and two-sided Fisher P = 0.0307. All three are below 0.05 and above 0.001. The separate second category (17 versus 19) gives Pearson P = 0.675. None of the four printed chi-square statistics gives P < 0.001 at one degree of freedom. The four comparisons overlap. Using all three mutually exclusive categories once in a two-by-three table gives Pearson chi-square 7.565 on two degrees of freedom (P = 0.0228). Table 3 labels both groups as 45 rather than 49. A smaller follow-up sample could explain those labels, but the Table 2 categories sum to 49 in each arm.

In Table 4, the text and header state 43 poor and 55 good outcomes. Seven of nine two-category breakdowns reproduce those margins.

| Rows | Factor | Poor | Good | Total |
|---|---|---:|---:|---:|
| 18–19 | Recurrent infections | 38 + 6 = 44 | 13 + 41 = 54 | 98 |
| 21–22 | Allergy history | 30 + 3 = 33 | 15 + 40 = 55 | 88 |

Missing responses could explain an allergy subgroup of 88, but a subset of 43 poor outcomes cannot contain 44. A different classification or a transcription error could account for the change. No replacement counts were assumed. For the three factors used in Table 6, the unadjusted Pearson tests based on the displayed counts give P < 0.001 even though the printed chi-square statistics in Table 4 do not give those probabilities.

## Does reversing the coding resolve Table 6?

Table 5 codes yes and bad as 1, no and good as 2. Reversing one binary contrast in a conventional logistic regression would invert an odds ratio. Neither direction reproduces the displayed values.

| Table 6 factor | Printed odds ratio | exp(B) | exp(−B) | P from B/SE |
|---|---:|---:|---:|---:|
| Family history | 0.117 | 4.195 | 0.238 | 0.247 |
| Recurrent infections | 0.082 | 5.579 | 0.179 | 0.121 |
| Allergy history | 0.089 | 4.726 | 0.212 | 0.203 |

The three [printed Wald statistics](regression.csv) imply P between 0.0031 and 0.0059, whereas the table gives P < 0.001 throughout. Using the coefficients and standard errors instead gives P above 0.05 throughout. The choice of columns changes the apparent support for the adjusted associations. Marginal counts cannot reconstruct their joint distribution or determine which estimates the analysis produced.

## Sources and reproduction

Checked 29 December 2026 UTC. The [original XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC9957635.1/PMC9957635.1.xml) matches the version 1 hash in the [direct file list](../../fulltext/direct/files.csv). The [notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC10307025/) names the article in reference 1. The [Europe PMC citation query](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/36845635/citations?format=json&pageSize=100) returned only that notice. This query cannot rule out other citations.

Run `python -B research/replications/bronchitis-counts/check.py --out scratch/bronchitis` and compare both CSVs with this directory. Add `--online` to verify the source hash and the numeric inputs and coding in Tables 2–6. Each row of counts.csv uses the two rows (a, b) and (c, d). Table 2 compares each category against its complement by arm. Table 4 compares poor and good outcomes across the two listed categories. Chi-square probabilities use one degree of freedom. Fisher's test sums fixed-margin table probabilities no greater than that observed, including ties. The regression check uses a two-sided normal Wald test and a unit change in the printed predictor.
