# Broad full-text review, records 250,001–255,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 113 flags in 48 articles, including 4 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 34 | 32 | 6 | 72 |
| Plausible rounding or denominator explanation | 0 | 12 | 1 | 20 | 33 |
| Screening mismatch | 0 | 8 | 0 | 0 | 8 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 54 | 33 | 26 | 113 |

The article counts in those four scope categories are 0, 28, 15, 5, respectively. At least one discrepancy appears in 39 articles. Multiple flags can refer to one row. Claim tags identify 7 flags bearing on primary claims and 14 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

No flag isolates a clinical asthma variable. The combined COPD or asthma entry in [Table 1, row 37](https://pmc.ncbi.nlm.nih.gov/articles/PMC7533468/) (099) has 11/135 = 8.1481%, which gives 8.2% after rounding through 8.15%. It is the same cell as LB-0779.

## Estimates and uncertainty

- **Sepsis (007–008).** In the [perforation cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC6024714/), Table 4 pairs SOFA >2 with 1.647 (1.218–1.226). Table 5 and Results pair septic shock with 8.6 (1.420–4.803). Neither point lies inside its limits. The abstract identifies both predictors. For 95% log-Wald intervals, expanding each endpoint by half its last place gives maximum implied standard errors below 0.001879 and 0.310986, respectively. If Table 4 reports an exponentiated logistic coefficient for a unit binary variable among at most 51 people, the SE is at least 4/√51 = 0.5601. For a binary shock indicator in an ordinary time-to-first-death Cox analysis confined to the 16 SIRS-negative cases, even allowing 16 deaths gives an SE of at least 0.50. Results reports five deaths within 30 days in this group. The table labels both estimates RR. Other scales, populations or interval methods may change the precision checks.
- **COPD and vascular outcomes (010–011).** [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7154487/) labels the Cox analysis univariate. Death has HR 2.17 (1.34–3.38), P = 0.86, and stroke or TIA has HR 1.11 (0.26–3.24), P = 0.002. Exchanging P values would restore the direction of the significance comparisons. It would still leave the geometric midpoints below 2.134 and 0.928 even after rounding allowances. If Table 3's 20 + 3 stroke or TIA cases supply at most 23 events, HR ≤ 1.115 near the displayed estimate gives two-sided Wald P ≥ 0.794. The multivariable mortality result in the text (2.17, P = 0.0023) and the log-rank comparison (P = 0.0007) are distinct. This discrepancy does not negate the observed mortality difference.

These bounds assume unweighted conventional fits, unit binary coding and information-based uncertainty. Each event contributes at most 1/4 information in Cox partial likelihood with untied events or Breslow or Efron ties. With an intercept, logistic information for a binary coefficient is at most n/16 because the maximum Bernoulli weight and the maximum predictor variance are each 1/4. The bounds need not apply to robust SEs, penalized fits or unrelated tests.

## Scale and direction

- **Heart disease and COPD (056–058).** [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6276822/) may pair standardized slopes with intervals on the original scale. For rows 18 and 24, using the unadjusted interval midpoints as raw slopes and the outcome SDs from Table 2 implies plausible binary predictor SDs of 0.327 and 0.389. Row 23 reports 0.17 (0.30–6.00) for new heart disease. If the same 346 patients supply the 2012 CAT scores (SD 9.0, Table 2 row 24) and the unadjusted regression, at most 58 have new disease (Table 1). The indicator SD is at most √(58 × 288 / (346 × 345)) = 0.3741. With a symmetric raw interval and rounding allowances the standardized slope is at most 3.155 × 0.3741 / 8.95 < 0.132, short of 0.165. A different analysis sample or scale could matter. Separately, the abstract exchanges the heart disease and new heart disease labels for the first adjusted CAT estimates and intervals in rows 23–24. Both intervals exclude zero there and both include zero after further adjustment.
- **Pain and sleep (101–110).** In [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5436560/), all eight odds ratios fit exp(−B) after rounding allowances. Table 5 follows this convention for row 3 and exp(B) for rows 4–9. Each row admits coefficients and SEs within the displayed precision that also reproduce its Wald limits and P value in that direction. Results quotes the ratios 2.248, 2.253 and 1.596. The unexplained contrast direction prevents reading the signs directly from the ratios. It does not establish which coding was intended. Table 7 row 4 has a separate decimal-place discrepancy.
- **Vascular events (044–048).** In [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC4309091/), row 5 gives HR 1.03, B = 0.0372 and P = 0.59. Results gives 1.09 with the same P. Rows 15, 17 and 19 repeat in Table 6 rows 3, 5 and 7 with matching coefficients, SEs and limits but HR 1.09 instead of 1.08 and P values 0.09 and 0.03 instead of 0.90 and 0.34. For the last pair, B = 0.0998 and SE = 0.0470 give nominal P = 0.03372. This calculation makes no multiplicity adjustment. In Table 6, 214 of 215 hazard ratios match nearest rounding of exp(B) from the displayed B. The exception is row 258, where even exp(−0.19235) exceeds 0.825.

## Corrections and coverage

The [survey correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9254044/) describes rerunning analyses after a weighting correction. It reports changes to findings about confidence in information security. All 49 rows of corrected Table 2 match the text of [Table 2 in the retrieved article](https://pmc.ncbi.nlm.nih.gov/articles/PMC5473948/) (017–019). In rows 28–31 and 34, all five parenthesized entries under Beta (SE) equal the log lower limit to two decimals, including three negative values. The preceding numbers equal ln(upper/lower) divided by (2 × 2.01) to two decimals. This suggests displaced columns without identifying the original coefficient output.

Results cites Table 2 but gives odds ratios of 3.74 for the highest income group, 2.55 for at least two chronic conditions and 3.81 for the youngest age group, compared with 3.17, 1.88 and 3.23 in rows 31, 5 and 14. The income threshold wording also differs (> versus ≥). All six intervals remain above one. These comparisons concern the retrieved text and corrected table only.

All 48 version 1 XML hashes matched. PubMed returned 48 records on 29 December 2026, with eight comment links across two records, three linked corrections and no linked retractions. The other corrections concern [ethics and text](https://pmc.ncbi.nlm.nih.gov/articles/PMC4900240/) and [contributor information](https://pmc.ncbi.nlm.nih.gov/articles/PMC4728748/). Unlinked or later changes remain possible.

Version 2 table text matches for [PMC8724752](https://pmc.ncbi.nlm.nih.gov/articles/PMC8724752/) and, ignoring whitespace, [PMC7533468](https://pmc.ncbi.nlm.nih.gov/articles/PMC7533468/). The 12 overlaps with [LB-0748 and LB-0769–0779](../listed-broad/adjudications.csv) have matching verdicts and should count once across versions. Review was limited to the flagged aggregate table for [PMC3035198](https://pmc.ncbi.nlm.nih.gov/articles/PMC3035198/) (Table 2, version 1 only, version 2 metadata only), [PMC3049340](https://pmc.ncbi.nlm.nih.gov/articles/PMC3049340/) (Table 4), [PMC6030741](https://pmc.ncbi.nlm.nih.gov/articles/PMC6030741/) (Table 2) and [PMC9330938](https://pmc.ncbi.nlm.nih.gov/articles/PMC9330938/) (Table 3). Decisions for these four articles address arithmetic and layout within those tables only.

Verify the flag keys and source references from the repository root.

    python3 -B research/fulltext/verify_reviews.py broad 250000 255000 broad-review-250000
