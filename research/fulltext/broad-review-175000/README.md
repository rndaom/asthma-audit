# Broad full-text review, records 175,001–180,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. In this slice the [candidate list](../broad/candidates.csv) contains 116 flags from 53 articles, including 10 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV175000-001 through BREV175000-116.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 25 | 49 | 23 | 97 |
| Column or scale mismatch in screening | 0 | 6 | 6 | 0 | 12 |
| Plausible denominator or rounding explanation | 0 | 2 | 2 | 3 | 7 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 33 | 57 | 26 | 116 |

Of the 53 articles, none is primarily a direct human asthma study, 17 concern respiratory or allergy topics, 24 mention asthma incidentally in the XML text and 12 are other broad matches with no asthma mention. Forty-six articles have at least one discrepancy among the selected entries. None of the flagged rows concerns an explicit clinical asthma variable (one composite respiratory-disease row including `Asthma/COPD` is summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (2 flags in 1 article):**
  - [PMC9601624, Table 2 row 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC9601624/) (BREV175000-114, -116, `Food Environment Index`, `N = 3,003, df = 2,996`): prints `B = -0.09`, `SE = 0.017`, `t = 0.02`, `p = 0.092`, whereas `B/SE = -5.294` (`p < 1e-6`) and `p2(0.02, 2996) = 0.9840` (`p1 = 0.4920`). The abstract cites food security (`p < 0.001`) and Results explicitly calls `food environment index` statistically significant (`p < 0.05`).
- **Secondary claims (20 flags across 7 articles):**
  - [PMC7251847, Tables 5 and 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7251847/) (BREV175000-004–008, -010–011): the abstract lists reflux frequency, DeMeester score and LES pressure for both groups; `006` and `011` cross `P = 0.05` and `005` `B/SE` yields `p ≈ 0.087`.
  - [PMC6391813, Table 4 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC6391813/) (BREV175000-022, `Smoking status`): prints `beta = -0.705 (0.342)`, `OR = 2.025 (1.036–3.956), P = 0.039*` (`exp(-0.705) = 0.494`; `exp(+0.705) = 2.02385` rounds to `2.024`, whereas joint reversed-sign witness `beta = +0.70540, SE = 0.34175` yields `OR = 2.024656 [1.036210–3.955986], p = 0.039010`). Table 3 (`13/95` vs `64/291`) yields crude OR `0.5623` (reciprocal `1.7784`). Results and Discussion clarify `"2.025 times lesser odds"`, whereas the abstract cites `smokers (OR = 2.025, 95% CI = 1.036 to 3.956, P = 0.039)` for appropriate home MMP without `"lesser odds"`; adjusted covariates (`age`, `disease type`) preclude recovering the actual fit.
  - [PMC9408740](https://pmc.ncbi.nlm.nih.gov/articles/PMC9408740/) (BREV175000-034, `Gender, male`): named among 3 independent RAP risk factors in the Conclusion.
  - [PMC9245175, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9245175/) (BREV175000-038–041): Results repeats all 4 factors as causes of postoperative delirium with the same conflicting `OR` and `P` values.
  - [PMC10682132, Table 2 rows 11–14](https://pmc.ncbi.nlm.nih.gov/articles/PMC10682132/) (BREV175000-044, -047, -048, `CRP`, `NEUT%`, `Prealbumin`): named in the abstract model; `log(OR)/sqrt(Wald)` (`0.05805`, `0.21468`, `0.23209`, `0.10348`) reproduces all printed `SE` and Wald `P` values while the `B` column is inconsistent (intended values not inferred).
  - [PMC7879107, Tables 4a and 4b (XML Tables 5 and 6)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7879107/) (BREV175000-069–071): Results repeats both tables with secondary direction reversals relative to printed counts (`OR = 1.8254` [Woolf upper `4.0731`] and `1.0173` from printed counts vs printed `0.76` and `0.77`). Hypothetical reconstructions `15/37 vs 36/76` (`40.5%/47.4%`, `OR = 0.7576 [0.3418–1.6791]`, Pearson `p = 0.4937`) and `23/36 vs 53/76` (`63.9%/69.7%`, `OR = 0.7678 [0.3322–1.7747]`, `p = 0.5360`, summing to `112` vs stated `113`) remain hypothetical; for `n <= 58`, `23/36` is the only fraction rounding to `63.9%`.
  - [PMC9297270, Table 1 row 19](https://pmc.ncbi.nlm.nih.gov/articles/PMC9297270/) (BREV175000-091, `Arterial hypertension`): prints `3/12 (43%)` vs exact `25.0%`; `43%` is repeated in both German and English abstracts and body prose (`3/7 = 42.86%` is an arithmetic comparison only; actual `N = 7` is not inferred).

## Composite respiratory row

- [PMC8860370, Table 1 row 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC8860370/) (BREV175000-026, composite `Respiratory diseases`, directly above `Asthma/COPD` in row 7): prints `86/282 (31%)`; exact `30.4965% → 30.50% → 31%` matches two-step `ROUND_HALF_UP` (unchanged in version 2).

## Alternative explanations, notices and versions

- **Column and scale mismatches (12 flags):**
  - [PMC7590739](https://pmc.ncbi.nlm.nih.gov/articles/PMC7590739/) (5 flags, `062–066`): phosphorus column/row label `P` parsed as a P value in a correlation matrix.
  - [PMC6183692, Table 6 rows 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6183692/) (2 flags, `017–018`): standardized simple-slope `β` (`t/sqrt(61 + t²) = 0.25665, 0.25503`, `df = 61`, `n = 38 + 25 = 63`) paired with unstandardized `SE`.
  - [PMC8895770, Table 3 rows 6–7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8895770/) (2 flags, `023–024`): categorical counts recompute exact Pearson `χ²(1) = 0.318770 (p = 0.57235)` and `0.000786 (p = 0.97764)` under a mislabeled `'t'` header.
  - [PMC6519827](https://pmc.ncbi.nlm.nih.gov/articles/PMC6519827/) (2 flags, `058–059`): `Male/Female` splits (`42/36 [53.85%]` and `83/54 [60.58%]`).
  - [PMC9330157, Table 2 row 16](https://pmc.ncbi.nlm.nih.gov/articles/PMC9330157/) (1 flag, `096`): standardized `β = -0.05` paired with unstandardized `B` 95% CI `(-0.03, 0.01)`; Table 1 SDs (`Age = 15.43`, `Healthy eater = 0.90`, `fruit/veg = 2.46`) reconcile the scales (`Age` raw `b = -0.00797`, `±0.020 → [-0.028, 0.012]`; `Healthy eater` M1 `0.84 × 0.90/2.46 = 0.3073 ~ 0.31`, M3 `0.87 × 0.90/2.46 = 0.3183 ~ 0.32`).
- **Denominator, rounding and truncation explanations (7 flags):**
  - **Complement sum-to-100.00% balancing (3 flags):** [PMC9408740](https://pmc.ncbi.nlm.nih.gov/articles/PMC9408740/) (`031–033`).
  - **Two-step `ROUND_HALF_UP` (3 flags):** [PMC8860370](https://pmc.ncbi.nlm.nih.gov/articles/PMC8860370/) (`026`), [PMC10157588](https://pmc.ncbi.nlm.nih.gov/articles/PMC10157588/) (`098`, unchanged in version 2) and [PMC4449208](https://pmc.ncbi.nlm.nih.gov/articles/PMC4449208/) (`112`).
  - **SE truncation (1 flag):** [PMC8845111, Table 2 row 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC8845111/) (`052`, `SE = 0.09589 → 0.09` gives `-0.63/0.09589 = -6.57` and 95% CI `[-0.818, -0.442] → [-0.82, -0.44]`, consistent with Table 2 row 7).
- **Other notable discrepancies:** [PMC10739485](https://pmc.ncbi.nlm.nih.gov/articles/PMC10739485/) (`015`, hypothetical `10/28 vs 8/58` gives `OR = 3.4722 [1.1856–10.1688], p = 0.0192`, `N = 86` vs `85`), [PMC9589861](https://pmc.ncbi.nlm.nih.gov/articles/PMC9589861/) (`021`, hypothetical `12/96 [12.5%]` vs `5/136` gives `OR = 3.74286 [1.27276–11.00678], p = 0.01108`), [PMC8632353](https://pmc.ncbi.nlm.nih.gov/articles/PMC8632353/) (`030`, flipping sign puts `-0.21` inside `[-0.29, 0.03]` but off-center relative to midpoint `-0.130`), [PMC11001317](https://pmc.ncbi.nlm.nih.gov/articles/PMC11001317/) (`076–077`, hypothetical `11/72 vs 16/148` reproduces `%` and Pearson `p = 0.3434` vs `0.3841`), [PMC9297270](https://pmc.ncbi.nlm.nih.gov/articles/PMC9297270/) (`085–090`, `n/11` arithmetic comparison without assuming hemodialysis disjoint from CKD stages; `092`, `2/12 [29%]`, body `29%`, actual `N = 7` not inferred), [PMC9331121](https://pmc.ncbi.nlm.nih.gov/articles/PMC9331121/) (`093`, `aOR = 43.24` appears in the Discussion, with 43.2 in Results [not XML abstract] and aligns with CI geometric mean `43.211` rather than `B = 4.177`), [PMC10057067](https://pmc.ncbi.nlm.nih.gov/articles/PMC10057067/) (`094`, Fisher exact `3/25 vs 0/110 = 0.005736` supports counts vs printed `82.8%`), [PMC8614613](https://pmc.ncbi.nlm.nih.gov/articles/PMC8614613/) (`099`, `ln(GM) = 1.8986`), [PMC4991730](https://pmc.ncbi.nlm.nih.gov/articles/PMC4991730/) (`100–103`, one-sided `df = 47` yields `0.002860, 0.099631, 0.318847, 0.484528` vs `0.002, 0.098, 0.325, 0.484`, partial rather than exact), [PMC10817678](https://pmc.ncbi.nlm.nih.gov/articles/PMC10817678/) (`107`, hypothetical `13/46 vs 17/75` gives `p = 0.4891` vs `0.1354`; `109`, `45/48 vs 68/84` gives `p = 0.0439`, while `43/46` fits `93.5%` but `p = 0.0532`), [PMC9194926](https://pmc.ncbi.nlm.nih.gov/articles/PMC9194926/) (`061`, positive sign restoration plausible only) and [PMC10609753](https://pmc.ncbi.nlm.nih.gov/articles/PMC10609753/) (`080–082`, `p = 912, 920, 850`; hypothetical `0.912, 0.920, 0.850`).
- **Erratum and comments (2 articles via PubMed; no retractions or expressions of concern):**
  - **Erratum (1 article):** [PMC8895770](https://pmc.ncbi.nlm.nih.gov/articles/PMC8895770/) (PMID 35246194, `023–024`, *J Orthop Surg Res* 2022): linked `ErratumIn` PMID 35614496 ([PMC9131670](https://pmc.ncbi.nlm.nih.gov/articles/PMC9131670/), *J Orthop Surg Res* 2022 May 25;17(1):288, `doi:10.1186/s13018-022-03164-8`) updates baseline Methods and Results counts to `n = 37` PRF vs `n = 626` control (matching Table 3 headers).
  - **Comments only (1 article):** [PMC9408740](https://pmc.ncbi.nlm.nih.gov/articles/PMC9408740/) (PMID 35259860, `031–034`, `CommentIn` PMIDs 35946261, 36073573).
- **Second versions (4 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC10157588](https://pmc.ncbi.nlm.nih.gov/articles/PMC10157588/), [PMC10374757](https://pmc.ncbi.nlm.nih.gov/articles/PMC10374757/) and [PMC8860370](https://pmc.ncbi.nlm.nih.gov/articles/PMC8860370/) are table-identical between versions 1 and 2; [PMC8449284](https://pmc.ncbi.nlm.nih.gov/articles/PMC8449284/) has zero non-whitespace row differences across all 6 tables (raw diffs in Tables 1, 3 and 4 reflect footnote-superscript spacing only; Table 6 is identical).

## Verification

Checked 29 December 2026 Eastern time against export `6e4b3038ee6c57c8c163af07b7ba9afc0227d872`. All 53 archived version 1 XML digests match the inventory. PubMed returned records for all 53 articles (no missing PMIDs). Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 175000 180000 broad-review-175000
```
