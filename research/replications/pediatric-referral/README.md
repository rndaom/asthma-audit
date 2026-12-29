# Prior hospitalization and referral after a pediatric asthma visit

[Kannikeswaran et al.](https://pubmed.ncbi.nlm.nih.gov/37847783/) report 140 referrals to a community agency among 2,262 children evaluated in a pediatric emergency department. In [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10939958/#T2), the coefficient for any prior hospitalization implies an association the authors explicitly describe as absent. **Changing the coefficient alone cannot reconcile the row under ordinary log-Wald reporting.** The fitted result remains uncertain. The discrepancy leaves the observed referral fraction, 6.2%, unchanged.

## Two readings of the hospitalization row

The [initial checks](../../fulltext/listed-direct/adjudications.csv) flagged the hospitalization and adolescent P values at LD-0007 and LD-0006. Here we test whether one underlying coefficient and standard error could produce *all* fields of each of the [11 comparisons](estimates.csv) after rounding.

| Table 2, row 26 | Adjusted odds ratio | 95% interval | Two-sided P |
|---|---:|---:|---:|
| As printed | 1.34 | 0.77–2.30 | 0.29 |
| From the printed coefficient 0.91 and SE 0.28 | 2.484 | 1.435–4.301 | 0.00115 |
| Example with coefficient 0.2895 and SE 0.278 | 1.336 | 0.7746–2.3034 | 0.29771 |

The last line is illustrative. Its odds ratio, limits and SE round to the published numbers, but its P rounds to 0.30. Allowing **any** coefficient while holding the rounded ratio, limits and SE fixed gives P from 0.296818 to 0.299789. A value rounding to 0.29 cannot exceed 0.295. Simply combining the log of the displayed ratio with an SE inferred from the interval width overlooks the requirement that both endpoints also round correctly. Reversing the comparison cannot reconcile the magnitudes either.

At the most favorable interval endpoints, 0.775 and 2.305, the two-sided normal test uses z = 1.959964 × log(0.775 × 2.305) / log(2.305 / 0.775) = 1.043. Moving either endpoint down lowers z in this range. Thus even the interval alone sets a lower bound on P above 0.295.

The Results identify only age and at least three prior visits as significant predictors. The Discussion explicitly includes previous hospitalizations among the variables without a detected association. The only bold numerical rows in Table 2 are the two age comparisons and the higher visit category. These clues favor the interpretation consistent with an interval crossing one. Truncation could explain a P printed as 0.29 in the example, while a different test or interval method could change the rounding check. None establishes the actual fitted coefficient.

## Age and previous visits

- The Methods specify ages 2–18. Results exclude 105 children under two. The Table 2 reference label of 1–5 could cover the eligible ages 2–5 without implying that one-year-olds were included.
- For ages 6–12 the printed fields are compatible. For ages 13–18 the coefficient, SE, ratio of 10.61 and interval of 6.53–17.24 together imply a Wald P below 2 × 10⁻²¹. The abstract, Results and Table 2 all give 0.001. Reporting a threshold of P < 0.001 would preserve the direction and significance.
- For at least three prior visits, the compatible P range is 0.04559–0.04825. The Results give 0.047, which rounds to the 0.05 shown in the table and abstract. All nine comparisons outside the adolescent and hospitalization rows pass the joint rounding check.

## What the group summaries can establish

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10939958/#T1) reports admission **counts**, while the regression uses **any versus none**. The Study Procedures section states that 61% had no previous admission. The following mathematical examples all reproduce that percentage and each reported admission mean and sample SD, including 1.7 (2.2) for referrals and 1.1 (2.2) for both the other group and the full sample.

| Illustrative frequencies by number of admissions | 0 | 1 | 4 | 5 | 9 | Crude odds ratio |
|---|---:|---:|---:|---:|---:|---:|
| Fixed total | 1,380 | 531 | 54 | 212 | 85 | |
| Referred, example A | 85 | 3 | 25 | 27 | 0 | 1.013 |
| Referred, example B | 76 | 18 | 10 | 36 | 0 | 1.342 |
| Referred, example C | 56 | 43 | 30 | 6 | 5 | 2.489 |

Subtract each example separately from the total to obtain its comparison group. Even the crude binary association varies with identical printed summaries. These aggregate examples cannot recover the adjusted analysis or identify the original distribution.

Two other Table 1 checks limit reconstruction. With 140 and 2,122 observations, prior emergency visit means of 6.5 and 3.1 imply a combined mean between 3.260 and 3.361 after allowing for rounding. The printed 3.5 would require at least 3.45. Different denominators or observation periods could change that test. For previous controller medication the two “yes” counts sum to 998, against 1,264 overall. The non-referred counts sum to 2,123, one above the header.

The following year's emergency visits are a separate outcome. For visit counts from zero through four, illustrative frequencies of (112, 0, 2, 25, 1) and (1540, 33, 14, 535, 0) reproduce the two printed means and SDs. A pooled two-sample test gives |t| = 1.70005 and P = 0.08926, compatible with the abstract and Results. This establishes compatibility only.

## Versions and subsequent use

Checked 29 December 2026 UTC. The [archive catalog](../../discovery/pmc/versions.csv) and [current index](../../discovery/pmc/current.csv) list only version 319, NIHMS1940523. The [archived XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC10939958.319/PMC10939958.319.xml) contains two tables and no figures. The indexed [manuscript PDF, page 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC10939958/pdf/nihms-1940523.pdf#page=10) repeats both flagged rows. Its Table 1 also repeats the controller and prior visit totals. The [publisher abstract](https://doi.org/10.1080/02770903.2023.2272796) and PubMed repeat the age estimates. Direct publisher access returned HTTP 403, so the typeset regression table remains unverified. PubMed, [Europe PMC](https://europepmc.org/article/MED/37847783) and Crossref metadata showed no linked correction. Unindexed changes remain possible.

[Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/37847783/citations?format=json) returned one citing trial. The PubMed cited-in query returned none, but [the trial's PubMed record](https://pubmed.ncbi.nlm.nih.gov/42478126/) lists the study at reference 33. The trial abstract reports a separate intervention in children aged 5–11 and gives neither disputed estimate. Without access to the citing passage, numerical reuse remains unresolved.

## Reproduction

Run `python -B check.py --out replay.csv` in this directory and compare the result with [estimates.csv](estimates.csv). Add `--xml PATH` with the archived article XML to verify its digest, the regression fields and the selected group summaries.

Each printed field receives half a unit on either side of its last decimal place. Taking logs of the odds ratio and limits gives linear constraints on the coefficient and SE under a normal 95% interval. The code intersects those constraints and evaluates two-sided P at the feasible polygon's vertices. SE stays positive and the coefficient retains one sign in each row, so the extreme coefficient-to-SE ratios occur at vertices. Blank joint limits mean that the other printed fields already conflict before testing P. The last two columns repeat the calculation without constraining the printed coefficient.
