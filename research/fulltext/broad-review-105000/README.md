# Broad full-text review, records 105,001–110,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 171 flags from 66 articles, including five pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV105000-001 through BREV105000-171.

| Outcome | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|
| Numerical or table discrepancy | 59 | 55 | 29 | 143 |
| Column or scale mismatch in screening | 9 | 2 | 5 | 16 |
| Plausible denominator or rounding explanation | 4 | 8 | 0 | 12 |
| Unresolved | 0 | 0 | 0 | 0 |
| Total | 72 | 65 | 34 | 171 |

Of the 66 articles, 28 concern respiratory or allergy topics, 25 mention asthma incidentally and 13 are other broad matches. None is a direct asthma study, and none flags an asthma-only variable cell. [PMC6977093](https://pmc.ncbi.nlm.nih.gov/articles/PMC6977093/) lists asthma as a keyword, but its flagged cell is one-year sinusitis antibiotic recurrence (`13/33`, `40%` vs. `39.39%`). One composite row in [Table 1 of PMC8260236](https://pmc.ncbi.nlm.nih.gov/articles/PMC8260236/) combines asthma and COPD (`184/379` printed as `49.0%` vs. `48.55%`, rounding to whole `49%`). Fifty-eight articles have at least one discrepancy among the selected entries. These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- [EOS3/EOS0 survival study, Tables 4–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11406659/) prints `EOS3` progression-free survival as `B = 0.786, SE = 0.770, Wald = 1.044, P = 0.037, HR = 2.196 (0.486–9.923)` and `EOS0` overall survival as `B = −1.307, SE = 1.433, Wald = 0.831, P = 0.032, HR = 0.271 (0.016–4.493)`. Conventional Wald tests give `p = 0.307` and `p = 0.362`, and both intervals span `1.0`. Both findings appear as primary claims in the abstract.
- [LRTI pathogen study, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11766147/) reports `HsCRP` (`B = 0.101, SE = 0.175, Wald = 10.336, P = 0.024`) and `Lymphocyte` (`B = 0.267, SE = 0.165, Wald = 12.606, P = 0.015`). Dividing `B` by `SE` gives `p = 0.56384` and `0.10562`, whereas `Wald` gives `0.00130` and `0.00038`. Three further rows (`WBC`, `NE`, `Platelet count`) show mismatched P values and odds ratios outside their intervals and are cited in the abstract.
- [Hospital mortality model, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12350036/) prints `2.15 (1.46–1.78), p < 0.001` for `SHR T3` in Model 2, repeated verbatim in the results text for the primary endpoint.
- [Geriatric nurses linear regression, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12034196/) prints `t = −1.840, P = 0.047` for death education training. Assuming 345 residual degrees of freedom, a two-sided t test gives `p = 0.06663` (normal `0.06577`), crossing `0.05` while cited in the abstract, discussion and conclusion.
- [Pulmonary TB with COPD, Tables 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9423120/) accounts for 16 discrepancies, including `Lung cave` (`β = 1.039, SE = 0.278, Wald = 4.379, P = 0.027, OR = 2.351 [1.542–5.876]`, vs. `(β/SE)^2 = 13.968`, `p = 0.000186`, `exp(β) = 2.826`) and `malnutrition` (`B = −0.091, SE = 0.503` vs. `OR = 2.219, P = 0.031`).
- [Urinary albumin regression, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC12590722/) prints `t = 2.527, p = 0.002` in men (`n = 240`, two-sided `p = 0.0122` assuming 235 residual degrees of freedom for four predictors and an intercept), quoted directly in the results text.

## Alternative explanations, notices and versions

- [Table 3 of PMC10523203](https://pmc.ncbi.nlm.nih.gov/articles/PMC10523203/) (8 items) swaps the `Wald` and `SE` column headers for 13 coefficient rows through row 17, reconciling the printed P values and odds ratios.
- [Table 3 of PMC9133894](https://pmc.ncbi.nlm.nih.gov/articles/PMC9133894/) (9 items) stores lower 95% bounds in column 6 (`Exp(B)/95% CI`), accounting for seven screening mismatches alongside two possibly omitted `<` signs before `p = 0.0001`.
- [PMC12671643, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12671643/) prints frailty as `58/189 (30.5%)` versus `62/313 (19.8%)` (summing `120` vs. stated `119`; Pearson `p = 0.00562`, Yates `p = 0.00779` vs. printed `0.009`; a hypothetical `57/187` vs. `62/313` gives `30.48%`/`19.81%` and Yates `p = 0.00924`).
- [PMC12329254](https://pmc.ncbi.nlm.nih.gov/articles/PMC12329254/) accounts for 14 items (four compatible with two-step rounding and ten confirmed discrepancies), [PMC11835086](https://pmc.ncbi.nlm.nih.gov/articles/PMC11835086/) for eight (seven possibly omitted `<` signs before `.001` and one constant row `W = 8.476` implying `p = 0.00360`), and [PMC13584348](https://pmc.ncbi.nlm.nih.gov/articles/PMC13584348/) for six `p = 2.0000` values.
- Four articles have a second version in the [version catalog](../../discovery/pmc/versions.csv): [PMC9521559](https://pmc.ncbi.nlm.nih.gov/articles/PMC9521559/), [PMC9933808](https://pmc.ncbi.nlm.nih.gov/articles/PMC9933808/), [PMC10264896](https://pmc.ncbi.nlm.nih.gov/articles/PMC10264896/) and [PMC10202064](https://pmc.ncbi.nlm.nih.gov/articles/PMC10202064/). All table rows are identical between versions 1 and 2. No linked erratum, correction or retraction was found; PMC9521559 has two PubMed `CommentIn` letters (PMIDs 36273045 and 36884110).

## Verification

Checked 28 December 2026 Eastern time. All 66 archived version 1 XML digests match the inventory. PubMed and Europe PMC returned records for all 65 articles carrying XML PMIDs plus PMC12671643 (PMID 43203063 matched by DOI and title). Crossref returned 12 of 66 before rate limiting stopped further requests (1 HTTP 429 and 53 skipped). Additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 105000 110000 broad-review-105000
```
