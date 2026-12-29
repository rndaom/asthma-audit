# Ambulance arrival and emergency visits for asthma

The [national survey analysis](https://doi.org/10.1002/emp2.13026) reports 602,569 weighted visits arriving by emergency medical services (EMS) and 4,723,797 by other means. Their sum is 5,326,366. These are estimates of visits in 2016–2019. Individual observations cannot be inferred from the totals.

The weighted counts reproduce the abstract's urgent triage odds ratio of 22.2 and the hospital admission odds ratio of 2.81. Six percentages in [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10436788/#emp213026-tbl-0002) disagree with the count and header denominator in their own column. Two are explained by summing the groups.

| XML row and column | Printed | Calculation |
|---|---|---|
| 15, respiratory rate 16–20, other | 6.5% | 3,143,563 / 4,723,797 = 66.55% |
| 16, rate at least 21, EMS | 27.6% | 158,683 / 602,569 = 26.33%. The other group gives 27.62%. |
| 25, oxygen saturation above 95%, total | 3,649,379 (68.7%) | The groups sum to 3,659,379 (68.70%). The printed total gives 68.52%. |
| 27, urgent triage, EMS | 71.9% | 443,738 / 602,569 = 73.64% |
| 34, short-acting beta agonists, total | 2,803,718 (54.0%) | The groups sum to 2,876,119 (54.00%). The printed total gives 52.64%. |
| 41, intubation, total | 0.0005 in a percent column | 2,615 / 5,326,366 = 0.0491%. The proportion rounds to 0.0005. |

Only rows 25 and 34 differ from the sum of the two groups by more than one weighted visit. The discrepancies are 10,000 and 72,401 respectively. Rounding weighted counts independently can account for one-unit differences. Missing digits, copied percentages or a proportion in a percent column could explain the other entries.

The limitations section assigns zero intubations to the EMS group. Table 2 and the results assign zero to the other group and 2,615 weighted visits to EMS. This changes which group is described as having no intubations. The small underlying sample precludes a reliable group comparison.

## Comparing odds

For respiratory rate at least 21 versus 6–15, (158,683 / 1,304,651) divided by (12,300 / 100,214) yields 0.9910. This agrees with the printed 0.99, outside its interval of 0.17–0.57. The reported P = 0.99 also points away from an interval wholly below one under the same two-sided test. The correct limits are unknown.

Across 30 Table 2 rows and both disposition rows in [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10436788/#emp213026-tbl-0003), 21 of 22 numeric odds ratios agree to the precision shown. The remaining ratio for noninvasive ventilation gives 3.228 versus 3.22. The paper marks both group estimates in that comparison, EMS intubation, non-urgent EMS triage and EMS admission as unreliable because they use fewer than 30 observations. Matching an odds ratio does not validate its precision.

## Reproduction and limits

Run `python3 check.py` to reproduce [results.csv](results.csv) from [inputs.csv](inputs.csv). Add `--online` to verify the [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC10436788.1/PMC10436788.1.xml) digest, denominators and numeric entries. Rows start at one including headers. Percentages allow half the last displayed unit plus one weighted visit. Odds ratios use the table reference categories, excluding missing triage from that comparison. Binary tests, treatments and interventions use the group complements. Length-of-stay rows use different denominators and are excluded. The checks cannot reconstruct survey design variances or verify the underlying weights.

Checked 29 December 2026 UTC against the [archived PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC10436788.1/PMC10436788.1.pdf). The [initial screen](../../fulltext/review-12500/adjudications.csv) flagged row 16 at REV12500-12. The [archive catalog](../../discovery/pmc/versions.csv) lists one version. [Europe PMC](https://europepmc.org/article/MED/37600901) and the Crossref updates search returned no linked correction. Unindexed revisions remain possible.
