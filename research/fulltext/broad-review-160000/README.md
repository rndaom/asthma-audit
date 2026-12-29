# Broad full-text review, records 160,001–165,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. In this slice the [candidate list](../broad/candidates.csv) contains 221 flags from 66 articles, including 11 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV160000-001 through BREV160000-221.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 80 | 53 | 8 | 141 |
| Column or scale mismatch in screening | 0 | 26 | 11 | 12 | 49 |
| Plausible denominator or rounding explanation | 0 | 7 | 19 | 5 | 31 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 113 | 83 | 25 | 221 |

Of the 66 articles, none is primarily a direct human asthma study, 32 concern respiratory or allergy topics, 25 mention asthma incidentally in the XML text and 9 are other broad matches with no asthma mention. Fifty-nine articles have at least one discrepancy among the selected entries. Three flagged rows concern an asthma variable (summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (2 flags):**
  - [PMC8584302, Table 6 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8584302/) (BREV160000-057, `Age < 35`): prints `Sig. = 0.01` and `95% CI [0.89, 22.27]`. For this age stratum `Wald = 3.30` gives `p = 0.069`. The abstract lists age among the strongest predictors without specifying this cutoff. This comparison alone cannot establish the overall age effect.
  - [PMC7809217, Table 4 row 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7809217/) (BREV160000-088, `D-dimer`): prints `OR = 0.99` outside `95% CI [1.06, 4.57]` alongside `B = 0.793` (`exp(B) = 2.21, p = 0.03*`). The abstract reports a difference in D-dimer levels. The inconsistency affects the adjusted estimate and does not settle the separate comparison of means.
- **Secondary claims (5 flags):**
  - [PMC11123355, Table 2 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11123355/) (BREV160000-075, `Symptoms severity`): prints `OR = 1.16` (matching `Coefficient = 1.16`) outside `95% CI [1.19, 8.56]` (`exp(1.16) = 3.19`).
  - [PMC10573968, Table 7 row 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10573968/) (BREV160000-131, `High Risk in-hospital mortality`): Table 7 and abstract Results report `20.38%`, while the printed fraction `120/628` equals `19.11%`.
  - [PMC10243539, Table 5 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10243539/) (BREV160000-164, `Gray scale`): prints `OR = 1.48 (0.346–1.65), P = 0.0001*` (interval includes `1.0`, `GM = 0.756`); `OR = 1.48` is repeated in the abstract.
  - [PMC8695844, Table 3 row 23](https://pmc.ncbi.nlm.nih.gov/articles/PMC8695844/) (BREV160000-215, `Other mental disorder >= 1`): prints `B = 0.45` (`exp(2B) = 2.46`) alongside `OR = 3.97 (1.13–13.96)` cited in the abstract.
  - [PMC10001768, Table 1 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10001768/) (BREV160000-220, `Anxiety`): prints `OR = 2.43` outside `95% CI 1.06–1.39` (`GM = 1.214`); `OR = 2.43` is cited in the abstract.

## Asthma-variable flags in non-asthma papers

- [PMC8647447, Table 1 row 23](https://pmc.ncbi.nlm.nih.gov/articles/PMC8647447/) (BREV160000-067, `Asthma`): prints `44/8957 (0.51%)` vs approximately `0.4912%`. Across all eight flagged comorbidity percentages (`066–073`), values match `n/8,597` to two decimal places (`44/8,597 = 0.5118%`; `8,597` transposes digits of `8,957`, though intent or cause cannot be established from the table alone).
- [PMC6391925, Table 4 row 15](https://pmc.ncbi.nlm.nih.gov/articles/PMC6391925/) (BREV160000-104, `Asthma`, High ratio `N = 51`): prints `8/51 (11.9%)` vs approximately `15.69%`; Table 4 counts sum to `8 + 4 + 0 = 12` of 112 (10.71%), matching Table 1 (`12/112 [10.7%]`).
- [PMC9361025, Table 2 row 11](https://pmc.ncbi.nlm.nih.gov/articles/PMC9361025/) (BREV160000-149, `Asthma`, Survivors `n = 49`): prints `0/49 (2.0%)` vs exact `0.0%` (`Non-survivors 0/12`, `p` blank; adjacent rows `CHF`, `Stroke`, `Cancer` and `Dementia` each print `1/49 [2.0%]`). Zero mentions of asthma appear in prose or the abstract outside Tables 2–3.

## Alternative explanations, notices and versions

- **Column and scale mismatches (49 flags):**
  - [PMC9699204](https://pmc.ncbi.nlm.nih.gov/articles/PMC9699204/) (21 flags, `007–027`): row `P` is pyrene (ng/mL), not a statistical P value.
  - [PMC10541310](https://pmc.ncbi.nlm.nih.gov/articles/PMC10541310/) (10 flags, `044–053`): `R rms::summary.rms` interquartile-range-scaled `OR`s (`ln(OR)/Coef` matches Table 1 IQR across all rows).
  - [PMC9121533](https://pmc.ncbi.nlm.nih.gov/articles/PMC9121533/) (10 flags): standardized `β` paired with the CI for unstandardized `b` (unchanged in version 2).
  - [PMC6332868](https://pmc.ncbi.nlm.nih.gov/articles/PMC6332868/) (3 flags): Weibull shape parameter `p` parsed as a P value.
  - [PMC7710861](https://pmc.ncbi.nlm.nih.gov/articles/PMC7710861/) (2 flags): percentages shifted into the P-value column position.
  - [PMC10258482, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10258482/) (2 flags, `157–158`): subheader directly above both rows reads `Wald χ2`; `χ²(1) = 0.25 → p = 0.617` (`0.62`) and `0.53 → p = 0.467` (`0.47`).
  - [PMC10096748, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10096748/) (1 flag, `168`): phosphorus emission wavelength (`231.67 nm`) parsed as a P value.
- **Denominator, coding, truncation and rounding explanations (31 flags):**
  - **Sum-to-zero effects coding (15 flags):** [PMC8695844, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8695844/) (`201–217` excl. `213`/`215`); 15 of 16 `beta_exp` rows match `PARAM=EFFECT` coding `exp(B_i − B_ref)` within rounding.
  - **Possible reporting floor at `0.001` (4 flags):** [PMC9706883, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9706883/) (`184–187`); software output unavailable to confirm.
  - **Dual 2-decimal truncation (3 flags):** [PMC8660054, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8660054/) (`137–139`, `|t| = 0.3099, 1.3799, 0.6499` at `df = 1000` yield `0.7567, 0.1679, 0.5159`, truncating to `0.75, 0.16, 0.51`; rows `135, 136, 140` fail dual truncation).
  - **Two-step `ROUND_HALF_UP` (9 flags):** [PMC7228874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7228874/) (4), [PMC7668027](https://pmc.ncbi.nlm.nih.gov/articles/PMC7668027/) (2), [PMC6001799](https://pmc.ncbi.nlm.nih.gov/articles/PMC6001799/) (1), [PMC10107490](https://pmc.ncbi.nlm.nih.gov/articles/PMC10107490/) (1) and [PMC10746755](https://pmc.ncbi.nlm.nih.gov/articles/PMC10746755/) (1).
- **Other notable discrepancies:** [PMC8575739, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8575739/) (`061–062`: `β` and `t` possibly duplicate `95% CI LB` and `UB` across rows 14–20; `B/SE` from rounded values yields `3.037 [p = 0.004]` and `2.053 [p = 0.047]`), [PMC10573968](https://pmc.ncbi.nlm.nih.gov/articles/PMC10573968/) (16 confirmed), [PMC9760025](https://pmc.ncbi.nlm.nih.gov/articles/PMC9760025/) (10 confirmed, header `231/99/32` vs implied `233/102/33`), [PMC8647447](https://pmc.ncbi.nlm.nih.gov/articles/PMC8647447/) (10 confirmed), [PMC10107490](https://pmc.ncbi.nlm.nih.gov/articles/PMC10107490/) (5 confirmed, incl. `0/124 [1%]` and `0/118 [1%]`), [PMC7228874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7228874/) (5 confirmed, incl. `8/13 [61.6%]` vs `61.5385%`), [PMC10082839](https://pmc.ncbi.nlm.nih.gov/articles/PMC10082839/) (`079`, `P = 2.320`), [PMC10763218](https://pmc.ncbi.nlm.nih.gov/articles/PMC10763218/) (`091`, `P = 1.653`), [PMC10290857](https://pmc.ncbi.nlm.nih.gov/articles/PMC10290857/) (`106`, `S.E = 0.21` vs `SE_CI = 1.204`) and [PMC11055058](https://pmc.ncbi.nlm.nih.gov/articles/PMC11055058/) (`1437/1867 [67.5%]` matching header `N = 2129`).
- **Erratum and comment (2 articles via PubMed; no retractions or expressions of concern):**
  - **Erratum (1 article):** [PMC8660054](https://pmc.ncbi.nlm.nih.gov/articles/PMC8660054/) (PMID 34638016, [PMC9744101](https://pmc.ncbi.nlm.nih.gov/articles/PMC9744101/), PMID 36270119, *J Psychosom Res* 2022 Dec;163:111051) — author names corrected only; Table 3 unchanged.
  - **Comment only (1 article):** [PMC8460530](https://pmc.ncbi.nlm.nih.gov/articles/PMC8460530/) (PMID 34584962, *BMJ Open Ophthalmol*): linked `CommentIn` PMID 36727347 (*Indian J Ophthalmol* 2023 Feb;71(2):502–503).
  - **Missing PMID (1 article):** [PMC9361025](https://pmc.ncbi.nlm.nih.gov/articles/PMC9361025/) (`149`) has no PMID in the XML header and was not queried in PubMed.
- **Second versions (3 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC7668027](https://pmc.ncbi.nlm.nih.gov/articles/PMC7668027/), [PMC9111167](https://pmc.ncbi.nlm.nih.gov/articles/PMC9111167/) and [PMC9121533](https://pmc.ncbi.nlm.nih.gov/articles/PMC9121533/) are table-identical between versions 1 and 2; all flagged values persist unchanged.

## Verification

Checked 29 December 2026 Eastern time against export `c30fc5ba2577ed1184c15b307684097f99dc8d89`. All 66 archived version 1 XML digests match the inventory. PubMed returned records for all 65 articles carrying a PMID in the XML header. Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 160000 165000 broad-review-160000
```
