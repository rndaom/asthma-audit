# Exacerbation counts and a rank-sum cutoff

29 December 2026 · [Supplementary Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9066086.1/apa-12-e13-s001.xls) · [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/) · [Offline calculation](check.py)

Cell F12 reports **p < 0.0001** for the number of exacerbations. Under the assumptions below, the two-sided normal approximation gives p at least **0.0001327**. The conventional exact upper tail alone is at least **0.0004794**. The published summaries therefore do not support that cutoff under either calculation. These bounds do not recover the p value or establish which side of 0.05 it falls on.

The [earlier comparison](../README.md) examined the binary threshold in F13. Here the test concerns the counts in F12. Row 13 supplies a constraint on those counts.

## Which comparison?

The sheet labels column B as receiving neither of the two interventions (92), C as biologics (9) and D as bronchial thermoplasty (6). Its caption reverses the order of the abbreviations for the comparison group in comparison B. We read column F as comparing B with D. The Methods describe counts in the year before evaluation and a Wilcoxon rank-sum test.

| S1 entry | Neither (B) | Biologics (C) | Thermoplasty (D) |
|---|---:|---:|---:|
| Row 12, median exacerbations | 0 | 4 | 1 |
| Row 13, at least two | 6 | 7 | 3 |
| Row 15, at least one admission | 1 | 4 | 3 |

Assume independent, unweighted groups, complete observations for the same people across each pair of rows, the same one-year event definitions, nonnegative integer counts, and the ordinary median obtained by averaging the two middle counts for even groups. In D, half the group had at least two exacerbations. A median of exactly one then requires the lower half to be tied at zero. A different median convention, truncation or rounding of a nonintegral rate could break this constraint. Ordinary rounding of a half-integer median to nearest with ties upward or to even still excludes 1.5 from a displayed 1.

## Bounds from the summaries

Give the six-person group one point per pair for a higher count and half for a tie. Its three high counts beat at least 86 controls each. Its lower half can tie at most 86 controls each. Thus the Mann–Whitney statistic U lies between 258 and 405, at most 129 from its null mean of 276.

* **Normal approximation.** Tying all 89 counts below two and all nine at or above two minimizes rank variance because replacing ranks by their group means cannot increase the sum of squared deviations. The tie-adjusted null standard deviation is at least √(6 × 92 × 89 × 9 / (4 × 97)) = 33.757. Thus |z| ≤ 3.822. The calculation uses the unrounded bound. A conventional continuity correction toward the mean increases the p bound.
* **Exact permutation.** Let r be the midrank of zero, at most 45. The observed rank sum is at most 96 + 97 + 98 + 3r. Every assignment to the six-person group containing at least four of the nine high counts scores at least 4 × 90 + 2r, strictly higher. These assignments alone account for 504,714 of 1,052,618,392 equally likely label selections. The bound applies to the inclusive upper tail and to conventional two-sided tests using absolute distance from the null mean or twice the smaller tail. For the latter, the lower tail is also large enough. At least 47 controls have zero counts by the median of zero, raising the lower bound on U to 258 + 1.5 × 47 = 328.5. Since U is nonnegative with mean 276, the probability of falling below 328.5 is at least 1 − 276/328.5.

Pooling the biologics group with the 92 controls instead gives 13 of 101 at or above two. The same bounds are 0.003808 for the two-sided normal approximation and 0.004348 for the exact upper tail. A one-sided normal test for the original comparison is not excluded. The article does not specify the exact tail or tie convention. A different comparison, missing observations or a different test would require separate verification.

## Two checks on interpretation

**Admissions.** F14 also prints p < 0.0001. Under the same assumptions, the row 15 counts permit that result with a tie-adjusted normal approximation. The inclusive exact upper tail is at least 0.0001314 because permutations retaining the same three positive positions and any three zeros tie the observed sum, and selecting all four positives exceeds it. Thus the choice of test matters.

**Spread.** The S1 and Table 1 footnotes say “median (range)” while the Methods describe interquartile ranges. The control entry of 0 (0–0) in B12 cannot give the full minimum and maximum when B13 counts six with at least two events. A middle-half interval can accommodate those counts. The rank bounds use the medians and threshold counts only.

Run `python3 -B check.py` here. Optional `--workbook FILE` and `--article FILE` arguments check the retained spreadsheet and Europe PMC XML against fixed hashes. No individual observations are required.
