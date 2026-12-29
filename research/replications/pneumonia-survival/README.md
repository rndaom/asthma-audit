# Asthma and 30-day mortality in the pneumonia cohort

[Table 5 of the inflammatory bowel disease study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7406928/) labels the asthma estimate an odds ratio of 0.88 with 95% limits 0.81–0.94 and P = 0.41. The Results repeat these numbers and describe no significant increase in mortality. The interval excludes 1, yet the P value is large. **A survival risk ratio and a separate Pearson test reproduce all four numbers.** The same calculation fits nine other flagged rows with known group sizes. The numbers do not support interpreting 0.88 as the ordinary odds ratio for death.

## Reproduction from aggregate counts

Table 1 lists asthma in 5 of 97 people with inflammatory bowel disease. Table 2 gives the same total across disease subgroups (1 + 4). Tables 3 and 4 report 11 deaths within 30 days (5 + 6). The joint counts by asthma status are unavailable.

Consider the possible allocation with zero deaths among the five. The survival risk ratio comparing those without asthma to those with asthma is `(81/92)/(5/5) = 0.880435`. Its conventional log interval is 0.816571–0.949294. The uncorrected Pearson test on the same hypothetical table gives P = 0.411559. Rounding to three decimals then truncating to the displayed precision yields 0.88, 0.81–0.94 and 0.41. The article specifies chi-squared tests for categorical data. The inferred display rule explains why the smoking lower limit of 0.799819 appears as 0.80, while the asthma lower limit of 0.816571 appears as 0.81.

[The calculation](check.py) enumerates every possible number of deaths among the `m` with each factor using the same 97 participants and 11 deaths. For survivors `a` of `m` with the factor and `b` of `n = 97−m` without it, the log risk ratio has estimated variance `1/a − 1/m + 1/b − 1/n`. At zero deaths in the first group its contribution vanishes. This boundary makes the interval unreliable and helps explain the disagreement with the test.

- For all ten rows with Table 1 margins, only the zero-death allocation matches all four values under this rule. No ordinary uncorrected odds ratio in either direction matches even the point estimate. The smoking count uses 13, supported by Table 2 (7 + 6), despite the 3% in Table 1.
- The same calculation also reproduces an unflagged row. For HMG-CoA reductase inhibitors (Table 1 row 23, 26 participants), Table 5 row 28 gives 0.84 (0.76–0.93), P = 0.03.
- For pulmonary embolism or deep vein thrombosis during hospitalization, Table 5 row 8, a group size of four would reproduce the entry. We found no independent margin for this comparison.

The computation assumes complete data on these factors and checks each factor separately. It cannot recover individual outcomes, prove the analysis method or establish a protective effect. Asthma is a baseline variable. The adjusted results in Table 6 are outside this check.

## Sources and verification

The [screening list](../../fulltext/broad/candidates.csv) supplies the Table 5 numbers for PMC7406928 version 1. Rows count XML table rows from one, including headers. The [review](../../fulltext/broad-review-130000/adjudications.csv) gives source hashes and locations for BREV130000-014 through 024. On 29 December 2026 Eastern time, [PubMed](https://pubmed.ncbi.nlm.nih.gov/32821289/) and [Europe PMC](https://europepmc.org/article/MED/32821289) showed no linked correction. Other notices may exist.

Run `python3 -B research/replications/pneumonia-survival/check.py` from the repository root. The output lists both source rows, group size, displayed values and matching death counts.
