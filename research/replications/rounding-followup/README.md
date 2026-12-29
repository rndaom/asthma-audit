# Can rounding explain 26 unresolved table entries?

The [item-by-item checks](dispositions.csv) cover 20 papers. The 17 frozen [direct reviews](../../fulltext/) through review-40000 had 40 indeterminate entries. Removing the [three paired measurements](../paired-asthma-scores/) and [11 medication percentages](../steroid-denominators/) leaves 15 direct asthma, nine adjacent and two broader entries. The original decisions remain unchanged.

## Where the discrepancy matters most

[Extended Salford Lung Study, Table 1](https://doi.org/10.1186/s12931-025-03199-5) says counts were rounded to the nearest five. Even allowing each integer count to move independently by two, **both prescription percentages exceed the maximum**.

| Short-acting bronchodilator prescriptions | Printed | From counts | Possible range |
|---|---:|---:|---:|
| Overall | 395/450 (90.8%) | 87.78% | 86.95–88.62% |
| One to three exacerbations | 185/220 (88.1%) | 84.09% | 82.43–85.78% |

Denominators of 435 and 210 reproduce the printed percentages. In the same row, 55/65 is labeled 91.7%, which 55/60 would reproduce. Using 60 and 210 with the remaining subgroup denominators gives 60 + 210 + 85 + 80 = 435. Different availability of prescription data could explain this pattern. The table does not identify those denominators. The descriptive differences are 3.02 and 4.01 percentage points. This comparison cannot establish which counts were used elsewhere.

## Other entries

* **14 percentages.** Eleven reproduce by rounding first to one extra decimal and then to the displayed precision, with ties away from zero. [LTRA use](https://doi.org/10.1186/s13223-026-01024-2) gives 20/(20 + 7) = 74.074%, compatible with truncation to 74.0%. The [food allergy](https://doi.org/10.1038/s41598-022-20924-y) and [stage III](https://doi.org/10.1038/s41533-022-00293-9) entries require upward rounding among the rules tested.
* **Eight transformations.** A coefficient divided by its standard error fits after two rounding steps. For all seven odds ratios, exponentiating the full nearest-rounding interval of the coefficient misses the printed ratio's rounding interval. Six allow truncation of one or both values. For example, 0.4089 truncates to 0.408 while its exponential rounds to 1.51. The [weighted mode in Table 2](https://doi.org/10.1097/MD.0000000000048171) still misses. Even exp(0.5185) exceeds 1.6795, above the entire range for 1.678. None of the seven comparisons reverses direction relative to one.
* **Two t tests.** Even the normal two-sided tail at the largest rounded magnitude exceeds the printed P interval. Truncating a t statistic of 0.266 could explain [0.26 and P = 0.790](https://doi.org/10.1177/27534030241274764). Truncation cannot reconcile the [age comparison](https://doi.org/10.3389/fneur.2022.1065942). Neither discrepancy approaches the 0.05 threshold. The item file also tests pooled and Welch calculations assuming the full groups and allowing rounding of means and SDs. Missing measurements or paired analyses could change those calculations.

A numerical fit identifies a possible reporting convention. It cannot establish the original method, correct the inputs or validate the underlying analyses.

## Reproduction and sources

Run `python -B check.py` in this directory to rebuild and compare the CSV offline. Use `--print-csv` to inspect the calculation or `--xml DIRECTORY` to check the original XML digests and cells. Table, row and column positions follow the frozen reviews, starting at one.

Checked version 1 XML and PDFs for all 20 articles on 29 December 2026 UTC. The CSV links to each article, XML file and notice search. Europe PMC linked notices and Crossref update searches returned no linked correction for these papers that day. [One preprint link](https://europepmc.org/article/MED/36180514) was present. Later or unlinked corrections remain possible. The checks use published aggregates only.
