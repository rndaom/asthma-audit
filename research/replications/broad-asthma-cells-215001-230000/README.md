# Asthma variables in broad records 215,001–230,000

The [evidence table](evidence.csv) adds one standalone asthma cell from 509 flags in 195 articles. [BREV215000-098](../../fulltext/broad-review-215000/adjudications.csv) in version 1 and [LB-0547](../../fulltext/listed-broad/adjudications.csv) in version 2 refer to the same baseline entry. Counting it once alongside the [previous reviews](../broad-asthma-cells-200001-215000/README.md) gives 45 flags in 40 articles through record 230,000. Of these, 31 are numerical or table discrepancies, six have plausible explanations and eight arise from screening mismatches.

## Baseline asthma in a COVID-19 diagnostic study

[Printed Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9083481/) is XML table 2. The asthma row (15, cell 4) gives 4/28 as 15%, versus 14.29% by division. The footnote compares two groups with COVID-19, those with a positive RT-PCR and those diagnosed clinically or radiologically after a negative RT-PCR. The [listed-version review](../../fulltext/listed-broad/README.md) also records the mismatch between 61/459 overall and the three groups totaling 81/458.

| Basis for the two-group comparison | Pearson P without continuity correction | Two-sided Fisher P |
|---|---:|---:|
| Printed counts of 31/187 and 4/28 | 0.75933 | 1 |
| All 740 possible pairs of fractions rounding to the printed 16% and 15% | At least 0.82556 | 1 |

Neither check reproduces the printed P of 0.385. The second calculation allows positive denominators up to the group sizes of 192 and 30. Nearest whole-percent rounding permits 185 fractions for the first group and four for the second (2/13, 3/20, 4/26, 4/27). These alternatives test the percentages independently of the printed counts.

For comparison, two-sided Fisher tests reproduce the P values in rows 12, 16 and 17 to three decimals. Rows 13 and 14 give 1 versus 0.999. Row 18 gives 0.60956 versus 0.609. The article does not identify the test for the asthma row. Neither the intended counts nor a consequence for diagnostic accuracy can be inferred. Both versions have the same row, with no correction or retraction linked in the PubMed record checked on 29 December 2026. Other updates may exist.

[BREV220000-147](../../fulltext/broad-review-220000/README.md) concerns treatment for infant wheeze and stays separate. The [last slice](../../fulltext/broad-review-225000/README.md) adds no standalone asthma flag.

Run `python3 -B check.py` here to verify the selection, calculations and CSV. Add `--xml DIRECTORY` to check both local versioned XML files against their recorded hashes and table entries.
