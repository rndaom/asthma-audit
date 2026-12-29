# Asthma variables in broad records 200,001–215,000

The [evidence table](evidence.csv) isolates five flags on standalone asthma percentages from 671 flags in 190 articles. Four cells disagree with the printed fractions. One has a plausible rounding explanation. The [previous review](../broad-asthma-cells-170001-200000/README.md) remains unchanged. Through record 215,000 the four reviews cover 44 such cells in 39 articles, with 30 discrepancies, six plausible explanations and eight screening mismatches. Those counts describe selected flags, not the frequency of errors in the literature.

| Source and one-based XML position | Printed | Check |
|---|---|---|
| [Anticoagulation groups](https://pmc.ncbi.nlm.nih.gov/articles/PMC8902052/), Table 1, row 17, column 2 | 1/23 (4.4%) | 4.3478% gives 4.3% directly. Rounding half up first to 4.35% and then to 4.4% fits. |
| [Maternal age groups](https://pmc.ncbi.nlm.nih.gov/articles/PMC6305379/), Table 1, row 29, column 2 | 10/29 (15.9%) | 34.48%. No whole count out of 29 rounds to 15.9%. Against 29/154, two-sided Fisher P = 0.0814 agrees with 0.08. |
| [All reported asthma](https://pmc.ncbi.nlm.nih.gov/articles/PMC4215350/), Table 3, row 22, columns 2 and 3 | 23/171 (11.9%) and 20/179 (10.0%) | Literal division gives 13.45% and 11.17%. The denominators remain uncertain. |
| [Aggregate comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC7708101/), Table 5, row 61, column 2 | 1/17 (7%) | 5.88% gives 6%, as in row 22. Against 0/12, two-sided Fisher P = 1 agrees with the table. Only aggregate Table 5 was used. |

The two cells in Table 3 refer to a secondary outcome. See the [two-year fieldwork check](../asthma-follow-up/fieldwork.md) and the [five-year follow-up](../asthma-follow-up/README.md) for the distinct definitions and denominators. Agreement with a reported test cannot determine which cell should change.

The [age-by-asthma interaction](../../fulltext/broad-review-205000/README.md) (BREV205000-165) is separate. Its row gives a smooth-term F statistic under a new heading. The screen applied the preceding coefficient rule. Wheeze alone, medication classes and combined respiratory labels are also outside this selection.

The [first](../../fulltext/broad-review-200000/README.md), [second](../../fulltext/broad-review-205000/README.md) and [third](../../fulltext/broad-review-210000/README.md) slices retain all original decisions. As of 29 December 2026, the checked PubMed records for these four articles had no linked correction or retraction, and only version 1 was listed. Later changes or unlinked updates are possible.

Run `python3 -B check.py` from this directory to verify selection, calculations and the CSV. Optionally add `--xml DIRECTORY` for local versioned XML files. The check hashes each source and restricts parsing of PMC7708101 to Table 5.
