# Direct-Asthma Regression Audit — Set 3

Access date: `2026-12-28`

This directory holds a standalone replication of five `direct` PMC Open Access XML (`v1`) asthma studies flagged during earlier screening batches (`review-2500`, `review-5000`, `review-15000`, `review-27500`, and `review-37500`). All checks recalculate statistics from the published summary tables and text only, without patient-level data or inference of intent.

## Files

- [check_direct_asthma_regression_3.py](./check_direct_asthma_regression_3.py) — standalone Python 3 standard-library script (`--out DIR`) using exact regularized incomplete beta distributions for Student *t* and Pearson *r* tests, plus exact Pearson and Yates chi-square (*df* = 1) and Wald *z* tests.
- [table_checks.csv](./table_checks.csv) — `13` rows (`5` baseline flags, all confirmed; plus `8` additional checks discovered in the same tables).
- [alternative_explanations.csv](./alternative_explanations.csv) — `7` structured hypothesis checks testing ordinary rounding, continuity-correction, decimal-shift, or transcription explanations.
- [notices_and_citations.csv](./notices_and_citations.csv) — `29` rows (`5` target status/notice rows and `24` unique PubMed `citedin` records).

## Verified Input Snapshot

All five targets are sole `v1` records in `research/discovery/pmc/versions.csv` (`direct=Y`, `broad=Y`, absent from `current.csv`) and have `0` overlaps in `research/abstracts/` or `research/datasets/`. Local `.1.xml` copies match the SHA-256 checksums recorded in `research/fulltext/direct/files.csv`:

| Study | PMCID | PMID | DOI | Journal (Year) | Topic | Batch | Bytes | SHA-256 | Supplements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC3150333.1` | `21829614` | `10.1371/journal.pone.0022319` | *PLoS ONE* (2011) | Serum IgE reactivity profiling in asthma | `review-37500` | `124,385` | `54f269be43d28ad38cc4d47c032eb77b0ea3b469b5a560c8b83c0194eb25dba6` | `13` legacy `.doc` files (not parsed) |
| S2 | `PMC10710229.1` | `38075186` | `10.4103/ayu.AYU_311_20` | *Ayu* (2022) | Kantakari Avaleha RCT in bronchial asthma | `review-15000` | `117,154` | `e9e5fb893df576575104bbf9ef3e7f8652d2db76d53946b3cc13c46d30348b83` | `0` |
| S3 | `PMC5772657.1` | `29399078` | `10.3892/etm.2017.5436` | *Exp Ther Med* (2018) | Vitamin D levels and therapy in pediatric asthma | `review-27500` | `61,051` | `02a890c9a83eca40609ba444e5212d3b40c85596947f9a064acd2cb4a0e3bb30` | `0` |
| S4 | `PMC12704180.1` | `41403414` | `10.1183/23120541.00435-2025` | *ERJ Open Res* (2025) | Breathomics in controlled asthma | `review-2500` | `84,060` | `40701820d6f4bdc551e52f011633caa8d7fb9248cdf1f4b8eef0af54967f2573` | `0` |
| S5 | `PMC12275991.1` | `40688461` | `10.2147/IJGM.S530736` | *Int J Gen Med* (2025) | Risk factors for pediatric asthma attacks | `review-5000` | `99,957` | `b0a5f1930d9efed19fc6dd5e55df2938e36ffbcbdeffa4609a638525792b1997` | `0` |

## Summary of Table Findings

- **S1 `PMC3150333.1` (`PMID:21829614`, `1` baseline flag):**
  - `Table 3 r34` `Derp 1 (X904 - score 1)` (`REV37500-002`): printed `B=0.530, SE=0.217, W=5.984, p=0.003, OR=1.699 (1.11-2.60)`. Exact `p(W=5.984)=0.0144` and `(B/SE)^2=5.965` (`p=0.0146`), while `exp(B)=1.699` matches. All `26` other rows of `Table 3` match cleanly. Remains significant (`p<0.05`).

- **S2 `PMC10710229.1` (`PMID:38075186`, `1` baseline flag + `3` additional):**
  - `Table 13 r1` `Respiratory rate` (`REV15000-93`): printed `3.438±0.320 (n=32)` vs `2.973±0.224 (n=34)`, `t=-0.224, P=0.230`. Exact `p(|t|=0.224, df=64)=0.8235`, whereas pooled M/SEM gives `t=+1.202, p=0.2338`, matching printed `P=0.230` (note `Table 8` lists Group B change as `3.23±0.18`, giving `t=+0.581, p=0.563`).
  - Additional checks: `Table 10 r1` `Breathlessness` prints Group B `SEM=0.19` and `t=-0.88`, while `Table 3` reports `SEM=0.0962` (`~0.10`), which yields `t=-0.87`; `Table 10 r3` `Wheezing` (`t=+0.33` vs `-0.37`) and `Table 12 r1` `ACQ` (`t=-1.29` vs `+1.296`) invert the sign of `(Group A - Group B)`; `Table 11` `Night awakening` prints `SD=0.10` with `CV=32.61%` (consistent with `SD=1.00`), and `Hoarseness`/`Congestion` Group B means (`3.45`, `5.36`) disagree with `Table 10` (`2.71`, `3.00`).

- **S3 `PMC5772657.1` (`PMID:29399078`, `1` baseline flag + `4` additional):**
  - `Table IV` `FVC (L)` (`REV27500-014`): `2.35±0.73` vs `2.69±0.87` (`n=48` vs `48`), printed `t=1.933, P=0.041`. Exact `p(t=1.933, df=94)=0.0562` (crosses `0.05`), whereas pooled M/SD yields `t=-2.074, p=0.0408`, matching printed `P=0.041`.
  - Additional checks:
    - `Table I`: `Allergy` (`31/48` vs `33/48`) prints `chi2=0.001, P=0.998` (exact `chi2=0.188, p=0.665`); `MP` (`16/48` vs `18/48`) prints `chi2=0.047, P=0.827` (exact `chi2=0.182, p=0.670`).
    - `Table III` correlations (`n=96`, `df=94`): all `6/6` rows disagree with exact `r`-to-`p` values (`p<=5.77e-04` for every `|r|>=0.345`). Notably, `FEV1` (`P=0.103`) and `IgE` (`P=0.024`) print the identical correlation `r=-0.568` with two different *P* values, and `FVC` prints `r=0.601, P=0.214` (exact `p=9.55e-11`).
    - `Table V` post-treatment cytokines: `Control` and `Observation` row labels are inverted relative to Results prose for all `4/4` cytokines (`IL-2`, `IFN-gamma`, `IL-4`, `IL-6`).
    - `Table VI` 6-month outcomes: `Control` and `Observation` row labels are inverted relative to Results prose (`Control`: `44/48` controlled, `4/48` recurrence, `3/48` re-hospitalization; `Observation`: `35/48`, `14/48`, `11/48`). Printed `P` values (`0.032, 0.018, 0.042`) match Yates continuity-corrected `chi2(1)` (`4.575, 5.538, 4.098`; `p=0.0324, 0.0186, 0.0429`), whereas the printed `chi2` values (`59.54, 58.73, 59.82`) are roughly `10-15×` too large.

- **S4 `PMC12704180.1` (`PMID:41403414`, `1` baseline flag + `1` additional):**
  - `Table 4 r2` `Age range` (`REV2500-83`): printed `Estimate=-0.010, se=0.016, z=-6.159, p<0.001`. `Estimate/se=-0.625` (`p=0.532`), whereas `z*se=-0.0985` suggests a `10×` decimal shift (`-0.010` vs `~-0.099`). All `5` other `Table 4` rows match `Estimate/se==z` within `0.025`.
  - Additional check: `Table 4 r4` `Pack-year index` reports a positive coefficient (`+0.069, z=+4.084, exp=1.071`), whereas `Table 3 r6` reports adjusted `OR=0.9 (0.9-0.9), p<0.001` (protective; asthma mean `7.5` vs control `17.4`), while `Propanoic acid` (`exp(-1.492)=0.225` vs `T3 OR=0.2`) and `Nonanoic acid` (`exp(0.960)=2.612` vs `T3 OR=4.5`) retain matching directions.

- **S5 `PMC12275991.1` (`PMID:40688461`, `1` baseline flag):**
  - `Table 4 r13` `Influenza B virus infection` (`REV5000-39`): printed `B=0.515, SE=0.255, W=3.401, p=0.061, OR=1.362 (0.906-2.309)`. Recomputed `exp(B)=1.674`, `(B/SE)^2=4.079` (`p=0.0434`, crossing `0.05`), `p(W=3.401)=0.0652`, `exp(B±1.96*SE)=[1.015-2.759]`, and `geom(0.906, 2.309)=1.446`. All `22` other rows across `Tables 4` and `5` match cleanly; `Influenza B` is excluded from multivariate `Table 5`.

## Notices, Citations, and Confirmed Propagation

Queried `2026-12-28` across PubMed (`CommentsCorrections`, `citedin`), CrossRef (`updated-by`/`update-to`, `is-referenced-by-count`), and OpenAlex (`is_retracted`, `cited_by_count`):

- `0/5` targets have retractions, errata, or expressions of concern (`is_retracted=False` on all `5/5`).
- Citation counts (`PubMed citedin / CrossRef / OpenAlex`): `PMC3150333.1` `6 / 15 / 21`; `PMC10710229.1` `0 / 1 / 6`; `PMC5772657.1` `12 / 10 / 33`; `PMC12704180.1` `2 / 4 / 5`; `PMC12275991.1` `4 / 5 / 5`.
- All `24/24` unique PubMed `citedin` records were screened at abstract level (`0` abstract hits), and `21/24` PMC OA S3 citing XMLs returned HTTP 200 and were scanned in full (`4/6` for `PMC3150333.1`, `12/12` for `PMC5772657.1`, `1/2` for `PMC12704180.1`, `4/4` for `PMC12275991.1`; `PMC9378376` succeeded on a single retry after a transient connection reset).
- **Confirmed downstream propagation (`PMC6781357.1`, `PMID:31590675`, `10.1186/s12931-019-1072-4`, *Respir Res* 2019, "Meta-analysis of vitamin D and lung function in patients with asthma"):** extracts `PMC5772657.1` (`Kang, Q. 2018 [6]`) into `Table 1` with `FEV1 r=-0.568` (which duplicates `IgE r=-0.568` in `PMC5772657.1` `Table III`), `FVC r=0.601`, `FEV1/FVC r=0.345`, and age `6.56 ± 1.38` (the `Observation` subgroup mean rather than the full `n=96`). The review's Results section states: *"Eight studies explored vitamin D and FVC with the pooled r = 0.33 (95% CI = 0.04–0.61, p = 0.03) and heterogeneity I2 = 93% (p < 0.001). Three outliers [6, 30, 42] were removed, resulting in a pooled r = 0.17 (95% CI = 0.00 to 0.34, p = 0.05), I2 = 60% (p = 0.06)."*
- None of the other `20/21` inspected full-text XMLs or `3/3` abstract-only records reuse any flagged numerical value (`PMC7724425` contains `0.041` in its own regression table).

## Limits

- Summary-level recalculations only; raw datasets were unavailable.
- `PMC3150333.1` lists `13` legacy Word `.doc` supplementary files (`pone.0022319.s001.doc`–`s013.doc`), including univariate GEE `Table S9`; these binary `.doc` files were not parsed.
- Three PMC OA S3 citing XML requests returned HTTP 404 (`PMC10814376`, `PMC4778093`, `PMC13580980`); these were scanned at PubMed abstract level only. HTTP 404 reflects absence from the PMC OA S3 bucket and does not imply access restriction.
- CrossRef/OpenAlex citations absent from PubMed `citedin` (`9/15` for `PMC3150333.1`, `1/6` for `PMC10710229.1`, `21` OpenAlex for `PMC5772657.1`, `2/3` for `PMC12704180.1`, `1` for `PMC12275991.1`) were not fetched.
- Forest-plot figures in `PMC6781357.1` are image files outside the JATS XML, so inclusion of `[6]` in pooled `r` estimates relies on the text statement for `FVC` and `Table 1`.
- Findings describe internal numerical inconsistencies between printed values only and do not establish how the discrepancies arose.

## Reproduction

```bash
python3 -B check_direct_asthma_regression_3.py --out /tmp/dar3_check
```
