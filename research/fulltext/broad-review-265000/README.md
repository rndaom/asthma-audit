# Broad full-text review, records 265,001–270,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 180 flags in 52 articles, including 10 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 54 | 29 | 10 | 93 |
| Plausible rounding or denominator explanation | 0 | 14 | 3 | 0 | 17 |
| Screening mismatch | 0 | 42 | 28 | 0 | 70 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 110 | 60 | 10 | 180 |

The article counts in those four scope categories are 0, 28, 19, 5, respectively. At least one discrepancy appears in 42 articles. Multiple flags can refer to one row. Claim tags identify 7 flags bearing on primary claims and 11 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

**Retraction.** The [retraction notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC3880712/) for the [article in flag 180](https://pmc.ncbi.nlm.nih.gov/articles/PMC3623473/) states that its findings are unreliable. Its one flag remains in the tally for coverage only.

## Asthma and other respiratory comparisons

One flag concerns an asthma diagnosis. In the [echocardiography comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC6051461/) (102, Table 1 row 15), 7/203 gives 3.4483%, which rounds directly to 3.4% or via 3.45% to the displayed 3.5%. Against 11/305, Pearson χ² = 0.00893 gives P = 0.92470, matching 0.925. The table footnote specifies chi-square unless otherwise indicated. The same two-step calculation fits row 11 (101). Neither the rounding path nor any clinical difference is established.

In the [pulmonary hypertension study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368323/) (131–138), the abstract and Results describe differences in left atrial diameter, fractional shortening and NT-proBNP. Methods specifies t tests. The following checks assume two independent complete groups of 51 and 71, displayed SDs and two-sided tests. The second P column uses the printed t with 120 degrees of freedom. The last two columns use the means and SDs.

| Table 2 row | Printed t | Printed P | P from t | Pooled P | Welch P |
|---|---:|---:|---:|---:|---:|
| 4, left atrial diameter | 1.53 | 0.038 | 0.1286 | 0.1236 | 0.1442 |
| 9, fractional shortening | −0.456 | 0.038 | 0.6492 | 0.6149 | 0.6437 |
| 11, NT-proBNP | 1.519 | 0.046 | 0.1314 | 0.1274 | 0.1487 |

Results says significant univariate indicators entered regression. For left atrial diameter, Table 3 row 5 and Results give OR 0.806 (0.646–1.005), P = 0.045. The reported Wald χ² of 3.675 gives P = 0.05523 on one degree of freedom. Even using 0.2165/0.1125 at the edge of the rounding ranges for |B| and SE gives two-sided normal P above 0.0542. This affects the stated evidence for the independent association. The separate mortality comparison is reproducible from Table 4 row 5, with 17/51 versus 12/71 deaths giving Pearson P = 0.03546. Table 5 row 2 gives Wald χ² = 4.24, consistent with P = 0.039. Missing observations, different tests or other analyses could change these comparisons. No refit is possible from the summaries alone.

In the [severity comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC7649871/) (110), 34/146 versus 3/36 in Table 1 row 95 gives Pearson P = 0.04584, matching 0.046. The complementary counts in row 96 give 112/146 (76.7%) and 33/36 (91.7%). Results instead reports 100.0% versus 76.7%. In the [pediatric score study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3753259/) (174–176), the neurological row gives 8/123 and 100/638, or 6.5% and 15.7%, reversing the order of the displayed 17.9% and 11.8%. Two-sided Fisher P = 0.00687 agrees with 0.007. For the lower airway row the 46.4% could absorb a 0.1-point residual after independently rounding all ten category shares over 123. Row 11 also gives 82 overall versus 11+90.

In the [diagnostic yield comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC6335717/) (173), Table 6 row 18 gives 62/63 (84.9%) versus 557/615 (90.6%). Two-sided Fisher P is 0.03282. Using 73 as in row 17 gives 84.9% and P = 0.14693. Neither calculation reproduces 0.2014. The denominator matters for the reported comparison of probe sizes, and the intended counts remain uncertain.

## How the columns were interpreted

- In the [association table](https://pmc.ncbi.nlm.nih.gov/articles/PMC5847615/) (001–028), all 28 reported ratios fit control odds divided by case odds from the frequency columns, allowing half a last digit of rounding. All 28 two-sided normal P values from the coefficient and SE agree at three significant digits. Methods describes adjustment for sex and five principal components. This supports separate crude ratios and fitted coefficients. The table does not fully specify orientation or adjustment for each column.
- In the [mortality regression](https://pmc.ncbi.nlm.nih.gov/articles/PMC5644040/) (035–036), Table 5 pairs odds ratios 25.64 and 41.66 with intervals entirely below one. Using reciprocal points and retaining the printed upper limits 0.586 and 0.692 would give lower limits 0.002596 and 0.000833 by log symmetry, with P about 0.019 and 0.030. This is compatible with a reversed contrast for the points alone. The abstract names both factors. The intended contrasts are unresolved.
- In the [functional outcome table](https://pmc.ncbi.nlm.nih.gov/articles/PMC5216442/) (062–100), the slash separates yes and no. All 39 percentages match the first count divided by the sum. In the [rehabilitation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6501222/) (129), 8/18 and 2/29 likewise give 8/26 and 2/31 from the group totals, matching 31% and 6% with Pearson P = 0.0162.
- In the [proceedings table](https://pmc.ncbi.nlm.nih.gov/articles/PMC10063205/) (125–127, XML Table 41), neither the three B/SE ratios nor the separate Wald statistics reproduce the displayed probabilities under conventional one-degree-of-freedom tests. In row 4 the ratio 2.048 and limits 1.078–3.891 instead give log-Wald P about 0.029. That check does not identify the correct coefficient.
- In the [COPD cohorts](https://pmc.ncbi.nlm.nih.gov/articles/PMC6207379/) (165–167), Table 1 row 16 gives 60/271 versus 22/69, reproducing Pearson P = 0.0912 but giving 31.9% for the latter versus 20.3%. Table 4 row 15 gives 237/1353 (14.9%). Adding subgroup sizes gives 1590, with 237/1590 = 14.91%. Row 18 similarly permits 74/1166 = 6.3465%, which could reach 6.4% by rounding twice. In both Table 4 examples the alternative denominator minus the numerator equals the printed denominator. The rest of the table does not establish a uniform convention.

## Sources and versions

All 52 version 1 XML hashes matched. PubMed returned 51 records on 29 December 2026. The proceedings for 125–127 lacked a PMID. Besides the retraction, three notices concerned an [affiliation](https://pmc.ncbi.nlm.nih.gov/articles/PMC6109998/) (154–155), a [name](https://pmc.ncbi.nlm.nih.gov/articles/PMC4531438/) (150) and an [ethics statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC6148099/) (060–061). None specified a change to the flagged entries. Two comments link to the article in 101–102. Unlinked or later changes remain possible.

For 047, 101–102, 116, 125–127 and 169–170, checks were restricted to the flagged aggregate tables. Versions 1 and 2 match ignoring whitespace for the isolated tables in 047 and 169–170. All tables matched for the other three articles with two versions. The [listed review](../listed-broad/adjudications.csv) includes the same decisions for 037–042 (LB-0872–0877), 047 (LB-0881), 103–104 (LB-0882–0883), 169–170 (LB-0899–0900) and 179 (LB-0902). Count each shared entry once.

Verify the flag keys and source references from the repository root.

    python3 -B research/fulltext/verify_reviews.py broad 265000 270000 broad-review-265000
