# Asthma variables in broad records 230,001–245,000

The [evidence table](evidence.csv) adds three flags on one baseline row. All three percentages agree with the counts. Together with the [earlier reviews](../broad-asthma-cells-215001-230000/README.md), the broad series now has 48 standalone asthma flags in 41 articles. The totals are 31 numerical or table discrepancies, six plausible explanations and 11 screening mismatches.

## Diagnosed asthma in three occupational groups

[BREV240000-066 through -068](../../fulltext/broad-review-240000/adjudications.csv) refer to [Table 1, row 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC6035487/). The slash separates counts of “no” and “yes” responses. The screen treated the second count as a denominator.

| Group | Group size | Missing history | No / yes | Calculated | Printed |
|---|---:|---:|---:|---:|---:|
| Conventional asphalt workers | 116 | 2 | 106 / 8 | 8/114 = 7.02% | 7% |
| Crumb rubber modified asphalt workers | 51 | 7 | 41 / 3 | 3/44 = 6.82% | 7% |
| Controls | 100 | 0 | 87 / 13 | 13/100 = 13.00% | 13% |

The footnote explains the nine missing histories and permits chi-square or Fisher tests. Using respondents in all three groups gives Pearson χ² = 2.64775 on two degrees of freedom and P = 0.26610, matching 0.27 when rounded. A two-sided exact test gives P = 0.31663. It conditions on the three response totals and 24 positive responses, summing probabilities no greater than the observed table’s probability. This comparison checks table arithmetic only.

The [three batches](../../fulltext/broad/reviewed.csv) contain 339 flags in 150 articles. One flag was withheld and unassessed. Of the remaining 338, [BREV230000-028 and -064](../../fulltext/broad-review-230000/README.md) concern a combined asthma/COPD category and a relative’s asthma, respectively. Both fall outside the standalone definition. [Records 235,001–240,000](../../fulltext/broad-review-235000/README.md) add no standalone asthma flags.

The PubMed record for the occupational study had no linked correction or retraction on 29 December 2026. Only version 1 was listed. Other updates may exist.

Run `python3 -B check.py` here to verify the reviewed labels, counts, calculations and CSV. Add `--xml DIRECTORY` to check the local version 1 XML hash, headings, cells and footnote.
