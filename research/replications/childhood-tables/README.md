# Childhood asthma and rhinitis tables

Both articles have tables in the [direct file inventory](../../fulltext/direct/files.csv) but no automated numerical comparisons there. These checks use the first archived XML version of each article. Neither PMID (31388755 or 24074336) had a linked correction in the PubMed records checked on 29 December 2026.

## Adjusted odds ratios at age nine

In [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6733816/#Tab2), current asthma counts of 8/95, 0/48 and 4/68 reproduce the reported 8%, 0% and 6%. All 15 percentages in the asthma section agree to whole percentages.

[Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6733816/#Tab3) reports **0.36 with a 95% interval of 0.53 to 8.45** for rhinitis from May to August in the first comparison. The estimate falls below the lower limit even allowing for rounding. Neither the correct estimate nor its interval can be recovered from that row.

A separate check asks whether each adjusted odds ratio, interval and P value could come from the same two-sided normal Wald calculation. Six of 31 numerical entries fall outside conservative limits under this assumption. Comparison numbers run from left to right across the three pairs of columns.

| Outcome | Comparison | Printed OR (95% CI) | Printed P | Bounds on Wald P, approximately |
|---|---:|---|---:|---:|
| Asthma ever | 3 | 0.91 (0.29–2.84) | 0.911 | 0.863–0.880 |
| Rhinitis in the past year | 1 | 4.41 (0.38–50.7) | 0.402 | 0.233–0.236 |
| May to August | 1 | 0.36 (0.53–8.45) | 0.528 | 0.141–0.155 |
| May to August | 3 | 0.27 (0.03–2.30) | 0.427 | 0.213–0.263 |
| All year | 3 | 2.36 (0.34–16.2) | 0.762 | 0.380–0.387 |
| Hay fever ever | 2 | 0.20 (0.01–0.64) | 0.020 | 0.087–0.201 |

Only the hay fever row changes sides of 0.05 under this diagnostic. Its interval also fails a separate check for log symmetry. Even the largest product of the two limits after rounding, 0.015 × 0.645, is below the smallest squared estimate, 0.195². The table notes sparse cells. Other tests or interval constructions can give different results. The bounds do not supply replacement P values.

## A category count exceeds the group size

In [Table 1 of a separate cohort study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3814422/#tbl1), the three maternal vitamin D categories sum to 5,513 in the analysis sample, matching the column total. In the other column, 41 + 815 + 3,018 gives 3,874 against a displayed denominator of 2,203. The last count alone exceeds that denominator. One possible set of counts for the printed percentages of 6.4%, 32.3% and 61.3% is 141, 712 and 1,350. The table cannot establish which values were used.

The asthma row uses its own denominators. The analysis sample gives 576/4,648 = 12.39%. The comparison column gives 393/3,290 = 11.9453%, compatible with the printed 12.0% if rounded first to 11.95% and then to one decimal with ties up.

## Reproduction

Run [check.py](check.py) with Python 3.10 or later. For the full 31-entry screen and count checks, pass a directory containing [PMC6733816.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC6733816.1/PMC6733816.1.xml) and [PMC3814422.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC3814422.1/PMC3814422.1.xml). The script verifies both file hashes and counts rows from the first header.

For an interval from L to U the check uses SE = log(U/L)/3.92. It varies each printed number independently by half its last displayed unit, then compares the two-sided normal tail range for |log(OR)|/SE with the rounding range for P. This allows more combinations than a single fitted estimate and standard error would permit. Passing this screen cannot validate a fitted regression.
