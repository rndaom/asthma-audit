# Broad full-text review, records 230,001–235,000

The [screening inventory](../broad/files.csv) covers 5,000 additional retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 133 flags in 64 articles, including 9 pairs of test statistics and P values. The [review table](adjudications.csv) gives one decision per flag. Table, row and cell numbers are one-based XML positions. Printed table labels can differ, and merged cells may change the visual column.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 66 | 25 | 11 | 102 |
| Plausible rounding or denominator explanation | 0 | 12 | 3 | 10 | 25 |
| Screening mismatch | 0 | 5 | 0 | 0 | 5 |
| Unresolved | 0 | 1 | 0 | 0 | 1 |
| Total | 0 | 84 | 28 | 21 | 133 |

The article counts in those four scope categories are 0, 41, 15, 8, respectively. At least one discrepancy appears in 56 articles. Multiple flags can refer to one row. Claim tags identify 9 flags bearing on primary claims and 14 on secondary claims. They do not measure the change in a fitted effect or establish a clinical consequence.

One flag (115) is withheld for privacy. It remains in the unresolved count as an administrative exclusion. The review makes no numerical judgment or claim-impact assignment for it. The table uses “no” for the absence of an assigned impact.

## Asthma and related labels

No flag measures the patient's own asthma status. Three related entries warrant separate treatment.

- **Family history (064).** In [an acute wheezing study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3065410/), Table 1, row 24 reports OR 1.38 for a relative with asthma, above the upper limit of 1.11. This is the same cell as [LB-0659](../listed-broad/README.md). With full group denominators, 45/128 versus the literal 2/92 gives a two-sided Fisher P of about 2.42 × 10⁻¹⁰. Using 26/92 to match 28% would give OR 1.376 and Fisher P = 0.3084. Neither reproduces 0.11. The Methods specify Fisher tests for categorical comparisons. The same hypothetical counts occur in the distinct general ward row, which cannot identify the intended family history entry.
- **Combined asthma or COPD (028).** [Table 1 of a pneumonia study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6469155/) gives 32/109 as 30%, versus 29.36% by division. The diagnoses cannot be separated. Version 2 repeats the entry in [LB-0654](../listed-broad/adjudications.csv).
- **Family atopy (008).** In [a prenatal supplementation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4689556/), XML table 4 gives 23/35 as 63%, versus 65.71%. Atopy in a family member is a broader measure.

## Reported associations

**[Cardiovascular events](https://pmc.ncbi.nlm.nih.gov/articles/PMC5987497/) (116–118).** Table 3, row 13 lists an unadjusted hazard ratio of 1.198 for high baseline sST2, below the interval 1.381–6.095. The Results give 2.317. The geometric center is 2.901. In adjusted row 19, HR 2.653, interval 1.041–6.764 and P = 0.041 agree closely on the log-Wald scale. The abstract and Results instead give 1.201–8.929 for that HR, centered at 3.275.

The related adjusted low beta-blocker dose result in row 20, the abstract and the Results is HR 1.904 (1.084–3.053), P = 0.035. The Results count 28 endpoints in 27 patients. For an unweighted Cox analysis with a unit binary predictor, each event contributes at most 1/4 to the diagonal information because the risk-set variance of a binary indicator cannot exceed 1/4. Adjusting for other coefficients cannot increase the information for this contrast. Even counting all 28 endpoints gives a conventional SE floor of 2/√28 ≈ 0.378.

Expanding both limits by half a final digit gives an upper SE of log(3.0535/1.0835)/(2 × 1.959964) ≈ 0.26431. That precision would require at least 58 events. With HR at most 1.9045, the smallest two-sided Wald P under the event bound is about 0.0883. This check assumes the same events, ordinary partial likelihood with untied events or Breslow or Efron handling of ties, information-based SEs and a symmetric 95% log-Wald interval. Different contrasts, weights, variance estimators or tests could change the check.

**[Oxygenation and hospital mortality](https://pmc.ncbi.nlm.nih.gov/articles/PMC7904458/) (123).** Table 3, row 20 reports a significant association for PaO₂/FiO₂ below 261. The displayed B = 0.516 and SE = 0.347 imply two-sided Wald P = 0.137 and an interval of 0.849–3.307. A hypothetical B = 0.5157 and SE = 0.247 would reproduce the reported HR 1.67, limits 1.03–2.72 and P = 0.037. This illustrates a possible digit error without establishing which entry changed.

**[Roadside exposure](https://pmc.ncbi.nlm.nih.gov/articles/PMC6388290/) (103–104).** Table 3, rows 3–4 associate C-reactive protein with season and particulate exposure. For season, 0.3462/0.0616 gives 5.620, matching the next row's statistic. For PM₂.₅, rounding permits a ratio from about 1.73 to 2.33, including the preceding row's 1.90. At 53 df a value of 1.899 gives two-sided P = 0.0630. Exchanging the two test-statistic and P pairs could explain the pattern and would change which association clears 0.05. The intended assignment is uncertain.

## Additional checks

- In [a pediatric sleep apnea study](https://pmc.ncbi.nlm.nih.gov/articles/PMC5585728/) (056–062), the abstract gives a correlation with mean arterial pressure of −1.06 and Table VI and Results give −1.33. A second correlation in Table VI is 1.04. All three exceed the possible absolute value for Pearson correlations. In Table VII, the five coefficient-to-SE ratios differ from their reported t statistics.
- In [the influenza study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8245597/) (070–071), Table 1 reports age 75 and over with OR 6.64 (2.85–1.55) and adjusted OR 6.95 (2.76–1.80). The latter interval recurs in the Results. A raw cross-product using the reference ages 15–49 gives (120 × 131)/(465 × 6) ≈ 5.634. The analysis includes hospital random intercepts, so this raw comparison need not reproduce either estimate. Both printed intervals are reversed and exclude their points even after reordering.
- In [the severe malaria study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7347120/) (074–075), Table 2 reports 13/57 as 5.3% twice. Against 2/32, the printed counts give two-sided Fisher P = 0.0741 versus the displayed P > 0.9995. Substituting three for 13 would give 5.3% and Fisher P = 1 but would break the total of 15. The embedded review correspondence discusses changes to the acidosis entries. The published table does not settle the conflict.

## Coverage and verification

Checked 29 December 2026, Eastern time. All 64 first-version hashes matched. The five screening mismatches concern a group label and a change of heading within a row. Eight cells match [listed-version decisions](../listed-broad/adjudications.csv) LB-0654–0659, LB-0662 and LB-0678. Count each cell once across versions.

Only the flagged aggregate tables were examined for PMC11459890 (XML tables 28 and 69), PMC12044665 (13 and 14), PMC6469155 (Table 1 in both versions) and PMC7328618 (Table 1). Four additional articles had identical table text across both versions. In PMC3065410, Table 1 matches and Table 2 differs only in blank rows. PubMed returned the 63 available identifiers. PMC11459890 lacked a PMID in the source. The [influenza correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC8511148/) concerns working group membership. One other record links comments outside this review. No linked retraction appeared in the returned records. Unlinked or later updates may exist.

From the repository root, verify the flag keys, locations and source references against the inventory.

```sh
python3 -B research/fulltext/verify_reviews.py broad 230000 235000 broad-review-230000
```
