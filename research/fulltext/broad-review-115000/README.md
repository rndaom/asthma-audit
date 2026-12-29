# Broad full-text review, records 115,001–120,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 172 flags from 67 articles, including 18 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV115000-001 through BREV115000-172.

| Outcome | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|
| Numerical or table discrepancy | 37 | 84 | 7 | 128 |
| Column or scale mismatch in screening | 10 | 15 | 0 | 25 |
| Plausible denominator or rounding explanation | 3 | 9 | 0 | 12 |
| Unresolved | 0 | 3 | 4 | 7 |
| Total | 50 | 111 | 11 | 172 |

Of the 67 articles, 19 concern respiratory or allergy topics, 43 mention asthma incidentally and 5 are other broad matches. None is a direct asthma study, and none of the flags concerns a clinical asthma variable. Fifty-seven articles have at least one discrepancy among the selected entries. These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- [COVID-19 inpatient mortality study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8039219/) reports hypoxia (`SpO2 <95%`) with an adjusted odds ratio of 4.630 and a reversed 95% interval of 1.934 to 1.111 (P = 0.001). The abstract repeats `4.630 (1.934 to 1.111)` verbatim. The symmetric upper bound for 4.630 from 1.934 is near 11.1, consistent with a dropped leading digit, though the table alone cannot establish the intended value.
- [*Mycoplasma pneumoniae* pneumonia nomogram study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9759542/) lists dizziness with β = 1.372, odds ratio 0.254 and 95% interval 1.101–16.971 (P = 0.012). The reported odds ratio agrees with exp(−1.372) after rounding. The geometric center of the interval is 4.323, above one like exp(1.372) ≈ 3.943. The abstract lists dizziness as an independent predictor.

## Alternative explanations, notices and versions

- [Pediatrics clerkship eTBL study, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7488879/) labels one educational session topic “Asthma”. It pairs t = −1.32 with P = 0.16, while any two-sided t test with `|t| <= 1.325` gives P ≥ 0.185. Both remain above 0.05.
- [Prenatal ultrasound in SARS-CoV-2 pregnancies, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10247147/) (10 flags) reports 92 pregnancies and 97 infants in Results. Rows 29–31 use 21 and 71 pregnancies, and the 10 flagged percentages in rows 35–39 match those pregnancy denominators while the displayed fractions print 23 and 74 infants. No repair is inferred from the table alone.
- [Respiratory virus coinfection study, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9150047/) prints `40/42 (48.8%)` vs `35/63 (46.7%)`. The counts 40/82 vs 35/63 reproduce the reported Pearson P = 0.418 exactly at 3 decimal places, but neither displayed fraction reproduces its percentage.
- [COPD Chronic Care Model study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12096703/) (10 flags) displays uncorrected 2×2 Pearson chi-square statistics under a column headed `t`, reproducing the printed P values to 3 decimal places.
- [COVID-19 smoking study, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9317071/) gives age P = 0.03, consistent with the reported Wald statistic of 4.75 on one degree of freedom. Taking B = −0.03 and SE = 0.13 literally gives P ≈ 0.82. A decimal shift in the standard error could account for the difference.
- [PMC10149766, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10149766/) prints t = −0.5 with P = 0.579; standard rounding (`|t| <= 0.55`) gives two-sided normal P >= 0.5823. [PMC11820001, Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC11820001/) prints Est = −0.98036 and OR = 0.3751705, outside 5-decimal coefficient rounding (`exp(-0.980365) = 0.3751741`); Table 6 row 4 (`Obesity`) implies SE ≈ 0.4047, which rounds to 0.405 rather than printed 0.404.
- Seven items remain unresolved: four in [PMC11698317](https://pmc.ncbi.nlm.nih.gov/articles/PMC11698317/) (Table 6, same-sign coefficients whose confidence-interval midpoints divided by interval-implied standard errors match the printed P values, consistent with unlabeled standardized β alongside unstandardized intervals) and three in [PMC10526309](https://pmc.ncbi.nlm.nih.gov/articles/PMC10526309/) (BCa bootstrap intervals with sample-size and one- versus two-sided P ambiguities).
- In [PMC10897984](https://pmc.ncbi.nlm.nih.gov/articles/PMC10897984/), a mix of odds ratios and log-odds limits accounts for much of the pattern in Table 3. The benzene interval in row 6 still misses the log estimate. In [PMC8896424](https://pmc.ncbi.nlm.nih.gov/articles/PMC8896424/) and [PMC9869565](https://pmc.ncbi.nlm.nih.gov/articles/PMC9869565/), standardized coefficients appear beside standard errors or intervals on another scale.
- Double rounding or zero-padding could explain flagged percentages in [PMC11617972](https://pmc.ncbi.nlm.nih.gov/articles/PMC11617972/) (2 rows), [PMC9098850](https://pmc.ncbi.nlm.nih.gov/articles/PMC9098850/) (4 rows), [PMC8283638](https://pmc.ncbi.nlm.nih.gov/articles/PMC8283638/) (1 row), [PMC10619082](https://pmc.ncbi.nlm.nih.gov/articles/PMC10619082/) (1 row) and [PMC10922868](https://pmc.ncbi.nlm.nih.gov/articles/PMC10922868/) (`11/695 = 1.58273%` printed as `1.60%`, 1-decimal rounding zero-padded to 2 decimals).
- One Hindawi article is retracted (2 rows recorded separately from the retraction notice): [PMC9013568](https://pmc.ncbi.nlm.nih.gov/articles/PMC9013568/) ([PMC10371644](https://pmc.ncbi.nlm.nih.gov/articles/PMC10371644/), PMID 37502091). Four articles have errata verified not to alter the flagged tables: [PMC8589509](https://pmc.ncbi.nlm.nih.gov/articles/PMC8589509/) ([PMC12958028](https://pmc.ncbi.nlm.nih.gov/articles/PMC12958028/), eosinophil units to cells/µL), [PMC8995697](https://pmc.ncbi.nlm.nih.gov/articles/PMC8995697/) ([PMC11837167](https://pmc.ncbi.nlm.nih.gov/articles/PMC11837167/), author affiliation only), [PMC10637207](https://pmc.ncbi.nlm.nih.gov/articles/PMC10637207/) ([PMC10960532](https://pmc.ncbi.nlm.nih.gov/articles/PMC10960532/), author affiliations only) and [PMC10839432](https://pmc.ncbi.nlm.nih.gov/articles/PMC10839432/) ([PMC12352458](https://pmc.ncbi.nlm.nih.gov/articles/PMC12352458/), conflicts of interest only).
- Four articles have a second version in the [version catalog](../../discovery/pmc/versions.csv): [PMC10151248](https://pmc.ncbi.nlm.nih.gov/articles/PMC10151248/), [PMC7882518](https://pmc.ncbi.nlm.nih.gov/articles/PMC7882518/), [PMC9150047](https://pmc.ncbi.nlm.nih.gov/articles/PMC9150047/) and [PMC9792933](https://pmc.ncbi.nlm.nih.gov/articles/PMC9792933/). All flagged table rows are identical between versions 1 and 2.

## Verification

Checked 28 December 2026 Eastern time. All 67 archived version 1 XML digests match the inventory. PubMed and Europe PMC returned records for all 67 articles. Crossref was not queried during this run because of an active rate-limit window. Additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 115000 120000 broad-review-115000
```
