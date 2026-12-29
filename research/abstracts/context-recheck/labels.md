# Ratio labels and signs in four asthma review abstracts

Checked 29 December 2026. A risk ratio (RR) or odds ratio (OR) cannot be negative. A difference can be negative and retain the units of the outcome. These selected comparisons check what the indexed abstracts report. The underlying analyses and the intended measures remain unverified.

## Three negative estimates

| Abstract | Outcome | Label and estimate | 95% interval |
|---|---|---:|---:|
| [Pediatric exacerbations](https://pubmed.ncbi.nlm.nih.gov/40577515/) | PRAM severity score | RR −0.24 | −0.54 to 0.06 |
| Same review | Hospital stay | RR −2.69 hours | −6.91 to 1.53 |
| [Secondhand smoke](https://pubmed.ncbi.nlm.nih.gov/26411971/) | FEV1/FVC | OR −3.34 | −5.35 to −1.33 |

Each estimate is the arithmetic midpoint of its limits. For the last row, dividing the interval width by 3.92 gives a standard error of 1.026. Testing a difference of zero gives a two-sided normal P of 0.00113, consistent with the printed 0.001. This check does not identify the units of that difference.

## Four lung function estimates

The [English abstract of a 2010 review](https://pubmed.ncbi.nlm.nih.gov/20886804/) uses OR for all four measures. The first interval extends below zero. All four estimates lie within 0.005 of their arithmetic midpoints. Using the same width calculation and a null of zero gives the following absolute Z values.

| Measure | Estimate (95% interval) | Reported Z | Approximate Z |
|---|---|---:|---:|
| FEV1 | 0.20 (−0.37 to 0.76) | 0.68 | 0.69 |
| Peak expiratory flow | 0.42 (0.22 to 0.62) | 4.06 | 4.12 |
| Forced vital capacity | 0.45 (0.17 to 0.72) | 3.22 | 3.21 |
| FEV1/FVC | 9.58 (8.14 to 11.02) | 13.03 | 13.04 |

The latter three intervals have positive limits. Symmetry alone cannot establish a labeling error for those rows.

## Two descending intervals

The [bronchial thermoplasty review](https://pubmed.ncbi.nlm.nih.gov/26383773/) gives weighted mean differences of 0.75 and 0.62 for FEV1 before and after bronchodilator use, with limits of 3.36 to 1.85 and 3.32 to 2.08. Both estimates fall below both printed limits. One possible reading assigns minus signs to each first limit and estimate. This gives midpoints of −0.755 and −0.62 and two-sided normal P values of 0.573 and 0.653 using the signed estimates. These match the reported 0.57 and 0.65 to two decimals. Reversing the signs and exchanging the limits preserves the P values, so the direction cannot be recovered from this check.

Run [labels.py](labels.py) with Python 3 to repeat the arithmetic. With the original direct pages, add `--cache .local/direct` from the repository root to check the page digests, labels and numbers. No correction links appeared in those four records. The thermoplasty record links two comments. This is a separate follow-up and leaves the original screen counts unchanged.
