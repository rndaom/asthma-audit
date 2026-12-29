# Broad full-text review, records 110,001–115,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 217 flags from 70 articles, including twenty-three pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV110000-001 through BREV110000-217.

| Outcome | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|
| Numerical or table discrepancy | 45 | 42 | 65 | 152 |
| Column or scale mismatch in screening | 2 | 9 | 26 | 37 |
| Plausible denominator or rounding explanation | 0 | 5 | 1 | 6 |
| Unresolved | 22 | 0 | 0 | 22 |
| Total | 69 | 56 | 92 | 217 |

Of the 70 articles, 17 concern respiratory or allergy topics, 22 mention asthma incidentally and 31 are other broad matches. None is a direct asthma study, and none flags an asthma-only variable cell. Sixty articles have at least one discrepancy among the selected entries. These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- [Postoperative hemodynamic study, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11660611/) gives an adjusted odds ratio of 2.5 for gynaecological procedures, with a 95% interval of 0.034–2.34 and P = 0.0021. The interval excludes its own estimate and includes 1. The conclusion names these procedures as a predictor. The table cannot establish which number needs correction.
- [Atrial fibrillation study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12096997/) lists dementia among predictors of correct dosing. The odds ratio is 0.94 (0.83–1.07), with P below 0.001. A symmetric log-Wald calculation from the estimate and interval width gives P around 0.34. The abstract repeats the estimate and describes an association with incorrect dosing. Reversing the outcome would leave the interval spanning 1.
- [Air pollution and COVID-19 study, Tables 5–6](https://pmc.ncbi.nlm.nih.gov/articles/PMC10099915/) lists three t statistics with P values below the two-sided normal lower bound. Two pairs fall on opposite sides of 0.05 when comparing the reported P with the lower bound. Versions 1 and 2 contain the same table rows.

## Alternative explanations, notices and versions

- [Overweight and allergic diseases, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7831245/) labels B as “Standard regression.” In eight entries across rows 5, 15, 16 and 19, B and the log odds ratio have opposite signs. Rescaling alone cannot change the sign for a fixed comparison. **We left 22 other flags unresolved** because the coefficient and standard error scales are unclear. For example, row 10 in the second analysis gives P = 0.029. Dividing log(0.23) by 0.66 gives a two-sided normal P near 0.026. Dividing −0.44 by 0.66 gives P near 0.505.
- [COPD and cardiovascular disease, PMC11571095](https://pmc.ncbi.nlm.nih.gov/articles/PMC11571095/) (12 items) describes multiple linear regression in Methods alongside an `OR (95% CI)` column header admitting negative values, leaving scale ambiguity explicit.
- In [PMC12014749](https://pmc.ncbi.nlm.nih.gov/articles/PMC12014749/) all 11 flagged products of t and standard error agree with the midpoint of the confidence interval within rounding, suggesting a scale difference. [PMC9982414](https://pmc.ncbi.nlm.nih.gov/articles/PMC9982414/) gives separate columns for B and standardized beta.
- In [PMC12050252](https://pmc.ncbi.nlm.nih.gov/articles/PMC12050252/), the three interstitial findings sum to 1,616. That denominator fits the printed percentages after rounding, but the total minus missing observations gives 2,099 − 129 = 1,970.
- [PMC6070776, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6070776/) labels p as providers in a sample-size column. Row 33 refers to a pediatric asthma trial. The entry p = 899 triggered the probability screen. The [trial abstract](https://pubmed.ncbi.nlm.nih.gov/25664620/) counts 1,187 randomized children. These units cannot be assumed equivalent.
- Five Hindawi articles are retracted (23 rows recorded separately from the retraction notices): [PMC9288322](https://pmc.ncbi.nlm.nih.gov/articles/PMC9288322/) ([PMC10830259](https://pmc.ncbi.nlm.nih.gov/articles/PMC10830259/)), [PMC9300318](https://pmc.ncbi.nlm.nih.gov/articles/PMC9300318/) ([PMC10551501](https://pmc.ncbi.nlm.nih.gov/articles/PMC10551501/)), [PMC9314174](https://pmc.ncbi.nlm.nih.gov/articles/PMC9314174/) ([PMC10567335](https://pmc.ncbi.nlm.nih.gov/articles/PMC10567335/)), [PMC9338844](https://pmc.ncbi.nlm.nih.gov/articles/PMC9338844/) ([PMC10769764](https://pmc.ncbi.nlm.nih.gov/articles/PMC10769764/)) and [PMC9534713](https://pmc.ncbi.nlm.nih.gov/articles/PMC9534713/) ([PMC10307405](https://pmc.ncbi.nlm.nih.gov/articles/PMC10307405/)). [PMC11465599](https://pmc.ncbi.nlm.nih.gov/articles/PMC11465599/) has a [corrigendum](https://pmc.ncbi.nlm.nih.gov/articles/PMC11532929/) that updates the funding acknowledgment and leaves Table 2 unchanged. [PMC7317265](https://pmc.ncbi.nlm.nih.gov/articles/PMC7317265/) has one PubMed `CommentIn` letter (PMID 33306170).
- Four articles have a second version in the [version catalog](../../discovery/pmc/versions.csv): [PMC9982414](https://pmc.ncbi.nlm.nih.gov/articles/PMC9982414/), [PMC10099915](https://pmc.ncbi.nlm.nih.gov/articles/PMC10099915/), [PMC8813572](https://pmc.ncbi.nlm.nih.gov/articles/PMC8813572/) and [PMC10089670](https://pmc.ncbi.nlm.nih.gov/articles/PMC10089670/). All table rows are identical between versions 1 and 2.

## Verification

Checked 28 December 2026 Eastern time. All 70 archived version 1 XML digests match the inventory. PubMed and Europe PMC returned records for all 70 articles. Crossref returned 35 of 69 DOI records before rate limiting stopped further requests (1 HTTP 429 and 33 skipped). Additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 110000 115000 broad-review-110000
```
