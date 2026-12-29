# Which denominator fits the reported steroid percentages?

Two asthma studies report counts alongside percentages for oral corticosteroids (OCSs). In **11 rows**, keeping the first printed count and reducing the denominator for missing observations cannot reproduce the percentage. The two tables differ in how much the surrounding evidence can resolve.

## SoMOSA

[Djukanović et al. (2024)](https://doi.org/10.1164/rccm.202310-1730OC) give the visit count in column two of [Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11348961.1/PMC11348961.1.pdf). The footnote describes maintenance OCS use relative to all participants still assessed at the visit. Column seven gives two counts separated by a slash, then a percentage. The column heading does not separately define the second count.

The last column below asks which integer count, if any, would produce the displayed percentage at the visit n. These counts illustrate the discrepancies. The correct values remain unknown.

| Response grouping | Visit | n | Printed counts | Printed % | First count / n | Count implied by % |
|---|---|---:|---:|---:|---:|---:|
| Early responders | Baseline | 121 | 41/41 | 33.1 | 33.88% | 40 |
| | 16 weeks | 121 | 41/41 | 32.2 | 33.88% | 39 |
| | 52 weeks | 113 | 31/39 | 30.6 | 27.43% | None |
| Early nonresponders | Baseline | 70 | 34/34 | 48.6 | 48.57% | 34 |
| | 16 weeks | 70 | 34/34 | 47.1 | 48.57% | 33 |
| | 52 weeks | 60 | 25/29 | 40.0 | 41.67% | 24 |
| Exacerbation responders | Baseline | 120 | 38/38 | 31.7 | 31.67% | 38 |
| | 16 weeks | 120 | 38/38 | 30.0 | 31.67% | 36 |
| | 52 weeks | 120 | 29/38 | 30.0 | 24.17% | 36 |
| Exacerbation nonresponders | Baseline | 49 | 26/26 | 53.1 | 53.06% | 26 |
| | 16 weeks | 49 | 26/26 | 51.0 | 53.06% | 25 |
| | 52 weeks | 49 | 24/26 | 51.0 | 48.98% | 25 |

Three baseline entries reproduce using the visit n. Reading the slash as division would incorrectly flag those three. For the other nine, neither count divided by n works. Nor does the literal fraction, or the first count over **any** integer denominator between that count and n, allowing half a unit in the last decimal. In particular, at n = 113, 34 and 35 give 30.09% and 30.97%, straddling 30.6%.

Using the original group sizes instead of the visit n gives another possible interpretation. At 52 weeks the early percentages match 37/121 and 28/70. This requires changing both printed first counts as well as the denominators. At 16 weeks all four fractions repeat baseline, while the percentages imply one or two fewer users per group.

### The same visit under two groupings

Figure 1 shows 173 participants at 52 weeks. Four lacked an exacerbation response assessment, leaving 169. The early groups total 113 + 60 = 173, and the exacerbation groups total 120 + 49 = 169.

* The first counts give 56 maintenance users across the early groups and 53 across the exacerbation groups. The difference could fit within the four omitted participants.
* The printed exacerbation percentages imply 36 + 25 = **61** users at the stated group sizes. The early percentages allow at most **58**. Even the upper rounding edges give only 0.3065 × 113 and 0.4005 × 60, limiting the counts to 34 and 24. Reducing the early denominators cannot increase this ceiling.

Both sets of percentages therefore cannot describe the same binary status at the stated denominators. The 52-week exacerbation percentages repeat the 16-week values despite changes to the counts. A separate exposure definition, a different set of evaluable participants or a displaced column could matter. The second counts could refer to a subgroup such as people using maintenance therapy at entry. These alternatives require the original tabulation.

The difference affects estimates of maintenance use. The separate dose-response analysis splits 65 assessed participants into 37 and 28. It measures dose reduction, a different outcome from current use. These discrepancies do not establish a change in the 37/65 response result.

## U-BIOPRED

[Reinke et al. (2022)](https://doi.org/10.1183/13993003.01733-2021) describe 305 participants at follow-up. The last two columns of [Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9245194.1/PMC9245194.1.pdf) divide them into 225 non-smokers and 80 current or former smokers with severe asthma.

| Last column | Printed | From the fraction | Denominator matching the percentage |
|---|---:|---:|---:|
| Prescribed OCS | 28/80 (32.9%) | 35.0% | 85 |
| Prednisolone detected in urine | 24/80 (28.2%) | 30.0% | 85 |

For each numerator **85 is the only integer denominator** from the numerator through 305 that rounds to the printed percentage. It exceeds the group size. The adjacent prescription entry begins with 85 in 85/225, a possible source of the number. A different analysis population could also account for it.

All ten other explicit fractions in the same column reproduce with 80. The leukotriene modifier row even prints 28/80 as 35%. Changing the header to 85 would conflict with the stated total and these comparisons. Using the displayed counts raises the descriptive percentages by 2.1 and 1.8 percentage points. The separate confirmed-use and confirmed-nonuse categories have additional criteria and their fractions, 12/80 and 40/80, reproduce. These checks cannot determine which counts entered later analyses.

## Sources and reproduction

Checked both PDFs and the [SoMOSA XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC11348961.1/PMC11348961.1.xml) and [U-BIOPRED XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC9245194.1/PMC9245194.1.xml) on 29 December 2026 UTC. The SoMOSA publisher supplement link returned HTTP 403. This comparison uses the main reports only. No participant records were consulted.

* SoMOSA [Europe PMC](https://europepmc.org/article/MED/38635834) links an editorial. Neither that record nor the [Crossref update query](https://api.crossref.org/works?filter=updates:10.1164/rccm.202310-1730OC) identified a correction.
* U-BIOPRED had no linked correction in [Europe PMC](https://europepmc.org/article/MED/34824054) or the [Crossref update query](https://api.crossref.org/works?filter=updates%3A10.1183%2F13993003.01733-2021&rows=1).

Run `python -B check.py` here, optionally appending the two version 1 XML paths in study order to verify digests and literal cells. The script uses one-based XML row numbers for [REV7500-68 through 79](../../fulltext/review-7500/adjudications.csv) and [REV15000-94 and 95](../../fulltext/review-15000/adjudications.csv).
