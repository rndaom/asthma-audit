# Repeated flags across article versions

At the [220,000 first-version cutoff](../broad/reviewed.csv) and the [28,800 additional file cutoff](../listed-broad/README.md#files-27601-to-28800), **228 flags from later versions match 223 first-version flags in 85 articles**. Adding the two flag totals would count some entries twice and others three times.

For example, [LB-0547](../listed-broad/adjudications.csv#L548) and [BREV215000-098](../broad-review-215000/README.md#asthma-and-the-version-overlap) refer to the same baseline asthma percentage, 4/28 printed as 15%, in two versions of one paper. The [7/27 asthma entry](../listed-broad/README.md#files-27601-to-28800) has no first-version flag in this comparison. An absent match does not establish that a cell changed.

## How the entries match

We compared the public review ledgers and excluded withheld entries. Of 745 listed flags, 744 were eligible for matching, across 316 PMCIDs. For the 85 PMCIDs with flags in both ledgers, 223 listed entries match on PMCID, table, row, column, rule and the recorded numbers. Five more have different row positions but match on the other fields and on the subject of the row.

| Listed entry | First-version entry | Listed row → first row | Subject |
|---|---|---:|---|
| LB-0009 | BREV20000-242 | 7 → 8 | Class 1 obesity, ages 65–74 |
| LB-0206 | BREV120000-120 | 18 → 32 | Mild or moderate severity |
| LB-0207 | BREV120000-121 | 19 → 33 | Severe illness |
| LB-0208 | BREV120000-118 | 24 → 20 | Normal C-reactive protein |
| LB-0209 | BREV120000-119 | 32 → 28 | Systemic steroid |

Row numbers alone can give a false match. LB-0209 and BREV120000-120 both point to Table 2, row 32, column 3, but one concerns steroid use and the other severity. The recorded numbers and labels distinguish them.

In PMC9618401 four first-version flags recur in both versions 2 and 3. In PMC7794051 one flag recurs in both. These five extra links explain why 228 links point to 223 distinct first-version entries.

## Where the judgments differ

The grid counts links. Rows use the listed review's verdict and columns use the first-version review's verdict.

| Listed / first version | Discrepancy | Plausible explanation | Parsing mismatch | Unresolved |
|---|---:|---:|---:|---:|
| Discrepancy | 125 | 0 | 16 | 0 |
| Plausible explanation | 9 | 38 | 0 | 0 |
| Parsing mismatch | 1 | 0 | 34 | 0 |
| Unresolved | 1 | 1 | 1 | 2 |

The verdicts agree on 199 links and differ on 29 across eight papers. Sixteen differences come from one table in PMC10273095. [Both reviews](../broad-review-95000/adjudications.csv#L28) identify [interchanged headings](../listed-broad/adjudications.csv#L112) for correlations and P values. The first review classified the resulting flags as column mismatches. The second classified the printed headings as a table discrepancy. These 16 differences reflect one interpretation of the layout shared by both reviews.

Other differences include whether truncation or mixed decimal precision is a sufficient explanation. The comparison preserves each decision. It cannot establish a correction between versions, the number of distinct errors, or the impact on a paper's conclusions.

Run [check.py](check.py) with Python 3 to reproduce the grid from the published ledgers. Add `--csv` to list the paired identifiers, row positions and verdicts. The check uses the five row mappings above and stops at the stated cutoffs.
