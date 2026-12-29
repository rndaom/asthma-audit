# Asthma and mode of delivery in Figure 4

Checked 29 December 2026. Section 3.4 of the [delivery-mode review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7662709/) gives different denominators from its asthma plot. The [respiratory infection check](other-tests.md) concerns a different outcome.

| Delivery group | Section 3.4 text | Sum of plotted denominators | Plotted asthma events |
|---|---:|---:|---:|
| Caesarean | 1,791,855 | 324,494 | 14,926 |
| Vaginal | 1,277,620 | 1,277,600 | 57,802 |

The 12 rows represent 11 studies. Reference 89 contributes two populations. Summing the rows counts observations as plotted and does not establish the number of distinct children across studies.

**The pooled odds ratio reproduces from the plot.** The [replay](delivery.py) gives 1.23 (95% CI 1.14–1.33), Z = 5.42, P below 0.00001, Q = 66.86 and I² = 84%. It uses the [Mantel–Haenszel and random-effects calculation](subgroups.py) on the 12 sets of counts, with no changes to the denominators. It does not pool the two column totals as one study.

## Three comparisons with original tables

* **Reference 73.** Table 2 of the review lists 1,385 and describes a case-control study. [The original study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5575109/) describes a population-based sample of 12,639. Its Table 1 asthma row gives 111 + 92 + 14 + 34 = 251 across the four caesarean categories and 177 among vaginal deliveries. The corresponding denominators in Table 2 are 2,369 + 2,424 + 267 + 902 = 5,962 and 6,677. These are the counts plotted in Figure 4.
* **Reference 74.** [Tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5055095/) give 461 events among 12,355 planned caesarean deliveries and 1,964 among 56,015 unscheduled caesarean deliveries. The plot combines these groups and compares them with 8,624 events among 252,917 vaginal deliveries. The outcome here is asthma requiring hospital admission.
* **Reference 81.** The review's Table 2 gives the full sample of 491,590. In [Tables 1 and 3 of the original paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6282837/), the three caesarean groups total 3,556 events in 107,560 births. Figure 4 pairs these with the spontaneous vaginal group alone, 5,738 in 185,883. The other three vaginal groups are separate in the original tables. The full sample size therefore cannot be substituted for the plotted comparison.

## Other differences in sample size

Summing all 12 sample sizes printed in Table 2 gives 1,792,404. The full study size and the denominator for an outcome can differ for legitimate reasons. For example, the [abstract of reference 88](https://pubmed.ncbi.nlm.nih.gov/23826787/) distinguishes 4,779 eligible children from 3,181 with linked questionnaire data. Those numbers match Table 2 and Figure 4 respectively.

Two differences need further source verification. The [abstract of reference 20](https://pubmed.ncbi.nlm.nih.gov/26371844/) reports 750,569 children. The review gives 790,569 in Table 2 and the same total in Figure 4. The [abstract of reference 85](https://pubmed.ncbi.nlm.nih.gov/18571710/) describes 432 children, matching Figure 4, whereas Table 2 gives 498. These comparisons use abstracts only.

These checks verify the arithmetic and three source mappings. They do not establish that all studies measured asthma in the same way or that the delivery method caused the observed differences.

Run `python3 -B research/abstracts/context-recheck/delivery.py` from the repository root.
