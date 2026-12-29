# Broad full-text review, records 100,001–105,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 193 flags from 72 articles, including ten pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV100000-001 through BREV100000-193.

| Outcome | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|
| Numerical or table discrepancy | 48 | 34 | 35 | 117 |
| Column or scale mismatch in screening | 12 | 24 | 0 | 36 |
| Plausible denominator or rounding explanation | 4 | 7 | 29 | 40 |
| Unresolved | 0 | 0 | 0 | 0 |
| Total | 64 | 65 | 64 | 193 |

Of the 72 articles, 29 concern respiratory or allergy topics, 27 mention asthma incidentally and 16 are other broad matches. Sixty-one articles have at least one discrepancy. These counts describe the flagged sample and cannot estimate prevalence across the literature.

None of the 193 flags concerns asthma alone. [Table 1 of PMC9152855](https://pmc.ncbi.nlm.nih.gov/articles/PMC9152855/) groups asthma with other allergic diseases (38/65 printed as 37.4% versus 58.46%). In [Table 1 of PMC12147448](https://pmc.ncbi.nlm.nih.gov/articles/PMC12147448/), the flagged entry concerns oxygen support. The separate asthma row (XML row 16, column 2) also gives 4 patients as 28.4%. With 14 patients the fraction is 28.57%. This observation falls outside the flag count.

## Findings that affect reported claims

- [Unused medicines survey, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8447783/) prints `B = −0.923` (`exp(B) = 0.3973`) beside `OR = 2.517 (1.260–5.028)` (`exp(+0.923)`) for willingness to participate in a medicine return program. The abstract describes the factor as associated with people willing to participate, whereas the discussion says the odds are `2.5 times (p = 0.009) lower`. Table 2 gives a crude OR of `0.29779` (`824/1002` vs. `171/182`).
- [Gastrointestinal takotsubo review, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11914903/) prints intra-aortic balloon pump use as 6/45 (1.33%). The text describes lower use than the comparator at 2.59%. The counts give 13.33%, reversing that comparison. Pearson and continuity-corrected tests give P below 0.001. Two-sided Fisher gives 0.00142.
- [Pneumonia comorbidity index, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174718/) reports myocardial infarction as `b = 0.422, SE = 0.225, HR = 1.526, p = 0.000`, updating its score weight to `m-K-CCI = 3`. A normal Wald test gives `z = 1.876`, `p = 0.0607`. The text describes the updated weights as coming from predictors with `p < 0.05`.
- [COPD with Nocardia study, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12280267/) lists hemoptysis (`B = 0.689, SE = 0.495, Wald = 1.938, p = 0.049`, `OR = 1.992 [0.755–5.257]`) and hemoglobin (`B = 0.012, SE = 0.007, Wald = 3.316, p = 0.026`, `OR = 1.012 [0.999–1.026]`). Wald recalculation gives `p = 0.1640` for hemoptysis and `p = 0.0865` from `B/SE` (`0.0686` from `Wald = 3.316`) for hemoglobin. Both intervals cross `1.0`, yet the abstract and conclusion cite both as independent risk factors. Twelve other entries may use a reporting floor or omit the `<` sign before `p = 0.001`.
- [Dysphagia in Alzheimer’s disease, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11493600/) repeats the coefficient 2.442 in the t column for respiratory disease. Dividing by the standard error gives 2.817. At about 105 degrees of freedom, exchanging the respiratory and circulatory P values of 0.002 and 0.006 would fit both calculations. This changes which row meets the footnote’s 0.005 threshold. Both remain below 0.05.

## Alternative explanations, notices and versions

- [Biomarker tables in PMC10610888](https://pmc.ncbi.nlm.nih.gov/articles/PMC10610888/) (15 items) and [PMC11948391](https://pmc.ncbi.nlm.nih.gov/articles/PMC11948391/) (5 items) reflect the chemical symbol `P` for phosphorus misread as a P value.
- [Aortic aneurysm cohort, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11594746/) gives 428/1627 as 25.6%. The denominator 1672 in Table 3 would give 25.60%. Table 3 identifies the other 17 flagged percentages as Kaplan–Meier estimates, which can differ from crude fractions.
- In [the older adults survey](https://pmc.ncbi.nlm.nih.gov/articles/PMC12083042/), ten small percentage differences occur in groups whose printed percentages sum to 100%. Adjusting a category to reach that total is possible. Two other percentages differ by about ten points (45.9% versus 55.94% and 48.3% versus 58.24%).
- [PMC13894022](https://pmc.ncbi.nlm.nih.gov/articles/PMC13894022/) illustrates how rounding twice can affect a whole percentage. The fraction 10/29 gives 34.4828%, then 34.5%, then 35%. This also fits selected entries in [PMC12308177](https://pmc.ncbi.nlm.nih.gov/articles/PMC12308177/), [PMC11638122](https://pmc.ncbi.nlm.nih.gov/articles/PMC11638122/) and [PMC12460364](https://pmc.ncbi.nlm.nih.gov/articles/PMC12460364/).
- [PMC10714803, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10714803/) prints literal standard-width `1.0002` twice (and `0.4962` above), likely a trailing `2` issue where the same comparisons elsewhere print `1.000` and `0.496`. [PMC11950094, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11950094/) prints `b = 0.481, SE = 0.172, p = 0.453, HR = 1.138` (a hypothetical `b = 0.129` gives `exp = 1.13769` and Wald `p = 0.45325`).
- [RSV cohort, PMC7511798](https://pmc.ncbi.nlm.nih.gov/articles/PMC7511798/) prints `53/130 (42%)` versus `40.77%` for exclusive breastfeeding in Table 1. Its [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9005649/) addresses recurrent LRTI incidence on page e1321 and appendix page 3. The breastfeeding entry remains unexplained.
- [Nursing intervention paper, PMC9300328](https://pmc.ncbi.nlm.nih.gov/articles/PMC9300328/) is retracted ([PMC10551349](https://pmc.ncbi.nlm.nih.gov/articles/PMC10551349/), `10.1155/2023/9826875`, PMID 37811231). Its flagged Table 2 pair (`t = 0.059, p = 0.952` vs `t(84) p = 0.9531`) is separate from the retraction.
- [PMC9287536](https://pmc.ncbi.nlm.nih.gov/articles/PMC9287536/) is the only article with a second version in the [version catalog](../../discovery/pmc/versions.csv). The six tables agree across versions. The coefficient and interval in Table 5 may use different scales.

## Verification

Checked 28 December 2026 Eastern time. All 72 archived version 1 XML digests match the inventory. PubMed and Europe PMC matched all 72 articles, including 24 Europe PMC matches on retry. Crossref returned 41 records before an HTTP 429 response stopped requests, leaving 30 unqueried. Additional notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 100000 105000 broad-review-100000
```
