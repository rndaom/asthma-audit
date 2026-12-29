# Broad full-text review, records 165,001–170,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 382 flags for these records from 71 articles, including 30 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV165000-001 through BREV165000-382.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 57 | 111 | 50 | 218 |
| Column or scale mismatch in screening | 0 | 8 | 121 | 2 | 131 |
| Plausible denominator or rounding explanation | 0 | 16 | 7 | 10 | 33 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 81 | 239 | 62 | 382 |

Of the 71 articles, none is primarily a direct human asthma study, 24 concern respiratory or allergy topics, 30 mention asthma incidentally in the XML text and 17 are other broad matches with no asthma mention. Fifty-six articles have at least one discrepancy among the selected entries. One flagged row concerns an explicit asthma variable and one concerns a composite respiratory-disease variable that includes asthma (summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (11 flags across 3 articles):**
  - [PMC8677390, Table 2 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8677390/) (BREV165000-003, `Previous history of diabetes`): prints `β = -1.005` (`exp(β) = 0.366`), `SE = 0.610`, `OR = 5.127 ± 1.91` and `p = 0.032` vs Wald `p = 0.09945`, reversing direction and significance for a main recurrence factor.
  - [PMC9464025, Table 2 rows 7 and 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC9464025/) (BREV165000-065, -066, `Time of stay in CCU >8d`; BREV165000-071, -072, `Secondary thoracotomy`): row 7 prints `OR = 1.198` (`CI 0.912–2.694` spans `1.0`), `exp(b) = 2.186`, `Wald = 2.438` (`p = 0.1184`) vs `P = 0.031` and `(b/SE)² = 16.08` (`p = 6.07e-5`); row 10 prints `OR = 21.680` vs `exp(b) = 8.706`, `b/SE = 1.435` (`p = 0.151`) vs `P = 0.040` and `Wald = 4.131` (`p = 0.0421`). Both factors are listed in the abstract conclusion as independent risk factors.
  - [PMC9869208, Table 2 rows 2, 4 and 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC9869208/) (BREV165000-367–372, `Age >60`, `Lower limb edema`, `COPD`): conditional on `β` and `SE` being the intended estimates, all three predictors selected into the 6-factor SJT VTE Risk Assessment Model fail `β/SE` and cross `P = 0.05` (`Z = 1.680 [p = 0.0930]` vs `2.036 [0.042]`; `Z = 0.914 [p = 0.3607]` vs `1.979 [0.048]`; `Z = 1.322 [p = 0.1860]` vs `2.042 [0.041]`).
- **Secondary claims (17 flags across 6 articles):**
  - [PMC8677390, Table 2 row 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8677390/) (BREV165000-002, `Hypertriglyceridemia`): prints `OR = 5.411 ± 1.91` and `p = 0.017`, whereas `β/SE` implies `p = 0.00690` (same direction and significance).
  - [PMC9464025, Table 2 rows 3–6, 8 and 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC9464025/) (BREV165000-058–064, -067–070): all six remaining abstract-cited independent risk factors show mutually incompatible `b`, `SE`, `Wald χ²`, `P`, `OR` and `95% CI` values while remaining positive in direction.
  - [PMC8553946, Table 2 row 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8553946/) (BREV165000-214, `Male gender`): prints `OR 1.32 (1.03, 1.12)`, placing `1.32` outside its own CI; the abstract names male gender among top predictors.
  - [PMC5975624, Table 2 row 37](https://pmc.ncbi.nlm.nih.gov/articles/PMC5975624/) (BREV165000-352, `Peripheral vascular disease`): prints `aHR 1.299 (1.155, 1.462), P = 0.809` (Wald `p = 0.00001`); Results prose classifies it as non-significant.
  - [PMC8837892, Table 2 rows 2 and 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC8837892/) (BREV165000-355, `Albumin`; BREV165000-357, `Bilirubin Total`): row 2 prints `HR 0.49 (0.27–0.46), P = 0.01` while abstract and Results state elevated albumin increases death risk despite `HR < 1`; row 6 prints `HR 1.17 (0.65–2.10), P = 0.001` (Wald `p = 0.603`) while abstract and Results claim a mortality association.
  - [PMC9808930, Table 5 row 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC9808930/) (BREV165000-360, `Partially/totally dependent vs independent`): prints `OR 2.214 (1.379–3.553), P = 0.5465` (Wald `p = 0.00100`); the abstract includes preoperative functional status among initial associations before omitting it from the reported multivariate predictors.

## Asthma-variable flags in non-asthma papers

- [PMC5440400, Table 3 row 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC5440400/) (BREV165000-138, `Asthma`): prints `B = -0.029`, `SE = 0.019`, `t = -1.669`, `P = 0.096`. Across 3-decimal rounding of `B` and `SE`, `|B/SE|` lies in `[1.462, 1.595]` (`|B/SE| = 1.526`), excluding printed `|t| = 1.669`. Flagged `COPD` in row 10 (BREV165000-139) is counted separately.
- [PMC8403916, Table 2 row 9](https://pmc.ncbi.nlm.nih.gov/articles/PMC8403916/) (BREV165000-223, composite `Respiratory disease` including asthma, COPD, bronchiectasis or other chronic pulmonary disease): Non-First Nations `zFEV1 >= 0` prints `40/76 (54%)` vs approximately `52.63%` (`53%`).

## Alternative explanations, notices and versions

- **Column and scale mismatches (131 flags):**
  - [PMC10854742](https://pmc.ncbi.nlm.nih.gov/articles/PMC10854742/) (118 flags): Table 3 has no P-value column (`AE %`, `HR`, `PCR`, `COR` and `95% CI` columns).
  - [PMC6900406](https://pmc.ncbi.nlm.nih.gov/articles/PMC6900406/) (7 flags, `040–046`): `Estimate`/`SE` columns parsed as `(t, p)`.
  - [PMC11051209](https://pmc.ncbi.nlm.nih.gov/articles/PMC11051209/) (2 flags, `216–217`): row `P` is serum phosphorus (`MEAN 4.99, STD 1.59`), not a P value.
  - [PMC8356616, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8356616/) (2 flags, `381–382`): column subheader reads `X2` (Pearson chi-square), not `t`; conditionally, neither count pair matches standard Pearson `χ²` (`94,64` vs `72,33` gives `χ² = 2.233, p = 0.1351` vs printed `0.17/0.086`; `16,66` vs `21,56` gives `χ² = 1.339, p = 0.2471` vs printed `0.33/0.16`).
  - [PMC8396839](https://pmc.ncbi.nlm.nih.gov/articles/PMC8396839/) (1 flag, `049`): row label `p` is parasomnias, triggering a P-range check on `r = -0.15`.
  - [PMC8809927](https://pmc.ncbi.nlm.nih.gov/articles/PMC8809927/) (1 flag, `001`): `pos/neg` cell `4/11` out of `N = 15`.
- **Denominator, rounding and one-tailed test explanations (33 flags):**
  - **Two-step `ROUND_HALF_UP` (17 flags):** [PMC7312213](https://pmc.ncbi.nlm.nih.gov/articles/PMC7312213/) (10 of 18 flags match 2-step rounding; 8 fail), [PMC6689269](https://pmc.ncbi.nlm.nih.gov/articles/PMC6689269/) (3), [PMC8371417](https://pmc.ncbi.nlm.nih.gov/articles/PMC8371417/) (2, `1655/2851 = 58.0498% → 58.05% → 58.1%` and `218/850 = 25.6471% → 25.65% → 25.7%`), [PMC8011720](https://pmc.ncbi.nlm.nih.gov/articles/PMC8011720/) (1) and [PMC8828141](https://pmc.ncbi.nlm.nih.gov/articles/PMC8828141/) (1).
  - **One-tailed testing (12 flags):** [PMC11088247](https://pmc.ncbi.nlm.nih.gov/articles/PMC11088247/) (10 flags, `156–165`: all 10 SmartPLS v3.3.5 bootstrap paths match one-tailed `p` within `0.00038`; one-tailed vs two-tailed is not stated in Methods or table notes), [PMC8461538](https://pmc.ncbi.nlm.nih.gov/articles/PMC8461538/) (1 flag, `215`: Table 3 footnote `a` states `"single queue"` and footnote `b` gives `t_{0.01;499} = 2.333843952`, yielding one-tailed `p = 0.00854` vs two-tailed `0.01708`; note `499` vs `4999` label) and [PMC8790620](https://pmc.ncbi.nlm.nih.gov/articles/PMC8790620/) (1 flag, `182`: Welch `t = 1.53547` [`df = 13.61`, `n = 26, 10`] gives one-tailed `p = 0.07379` vs printed `0.074`; Welch/one-tailed is not explicitly stated in Section 2.4).
  - **Two-decimal truncation of `B` and `SE` (2 flags):** [PMC9573712](https://pmc.ncbi.nlm.nih.gov/articles/PMC9573712/) (2 flags, `376–377`).
  - **Largest-remainder rounding to 100% (2 flags):** [PMC7232717](https://pmc.ncbi.nlm.nih.gov/articles/PMC7232717/) (2 flags, `177–178`).
- **Other notable discrepancies:** [PMC8854987](https://pmc.ncbi.nlm.nih.gov/articles/PMC8854987/) (55 confirmed; 46 of 55 are exact integer multiples of `1.11`, e.g., `25/36 → 69.93% = 1.11 × 63`), [PMC10440609](https://pmc.ncbi.nlm.nih.gov/articles/PMC10440609/) (21 confirmed; 12 would be compatible with `β` after reversing the sign on the upper CI bound), [PMC5440400](https://pmc.ncbi.nlm.nih.gov/articles/PMC5440400/) (14 confirmed; for `BREV165000-149` `Stage II`, `t = 1.608` yields two-sided `p = 0.1078` while `P = 0.054` would fit one-tailed testing though surrounding rows suggest two-tailed), [PMC9869208](https://pmc.ncbi.nlm.nih.gov/articles/PMC9869208/) (9 confirmed), [PMC7312213](https://pmc.ncbi.nlm.nih.gov/articles/PMC7312213/) (8 confirmed), [PMC9541353](https://pmc.ncbi.nlm.nih.gov/articles/PMC9541353/) (7 confirmed), [PMC10850222](https://pmc.ncbi.nlm.nih.gov/articles/PMC10850222/) (`128–129`, `p = 10.000` and `9 [243%]`), [PMC9909761](https://pmc.ncbi.nlm.nih.gov/articles/PMC9909761/) (`185`, `p = 1.328`), [PMC10257324](https://pmc.ncbi.nlm.nih.gov/articles/PMC10257324/) (`380`, `B = 2.103` vs `ln(7.482) = 2.0127`) and [PMC6479180](https://pmc.ncbi.nlm.nih.gov/articles/PMC6479180/) (`378`, `MD 130.41 [114.62, 46.20]`).
- **Retraction, erratum and comments (6 articles via PubMed; no expressions of concern):**
  - **Retraction (1 article):** [PMC8759897](https://pmc.ncbi.nlm.nih.gov/articles/PMC8759897/) (PMID 35035855, `345–347`, *J Healthc Eng* 2022): linked `RetractionIn` PMID 37799665 ([PMC10550491](https://pmc.ncbi.nlm.nih.gov/articles/PMC10550491/), *J Healthc Eng* 2023 Sep 27;2023:9785980).
  - **Erratum (1 article):** [PMC8371417](https://pmc.ncbi.nlm.nih.gov/articles/PMC8371417/) (PMID 34406504, `037–038`, *Eur J Pediatr* 2021): linked `ErratumIn` PMID 34491410 ([PMC8422833](https://pmc.ncbi.nlm.nih.gov/articles/PMC8422833/), *Eur J Pediatr* 2022 Mar;181(3):1243–1244) replaces Table 4; all 13 data rows match between the archived version 1 XML and the correction. The age headings use different dash characters. Also linked `CommentIn` PMID 34505208.
  - **Comments only (4 articles):** [PMC6689269](https://pmc.ncbi.nlm.nih.gov/articles/PMC6689269/) (PMID 30685457, `CommentIn` PMIDs 31228475, 31563342, 31563343), [PMC7312213](https://pmc.ncbi.nlm.nih.gov/articles/PMC7312213/) (PMID 31634398, `CommentIn` PMID 31626690), [PMC7231450](https://pmc.ncbi.nlm.nih.gov/articles/PMC7231450/) (PMID 31988266, `CommentIn` `doi:10.1136/thoraxjnl-2020-214660`, no PMID) and [PMC9541353](https://pmc.ncbi.nlm.nih.gov/articles/PMC9541353/) (PMID 35960649, `CommentIn` PMID 36718909).
- **Second versions:** None of the 71 articles has a second version in [versions.csv](../../discovery/pmc/versions.csv).

## Verification

Checked 29 December 2026 Eastern time against export `1c0e313299ba0774271e9e294c094abaa17045c6`. All 71 archived version 1 XML digests match the inventory. PubMed returned records for all 71 articles (no missing PMIDs). Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 165000 170000 broad-review-165000
```
