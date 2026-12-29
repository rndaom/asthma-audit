# Direct-Asthma Regression Audit — Set 5

Access date: `2026-12-28`

This directory holds a standalone replication of five `direct` PMC Open Access XML (`v1`) asthma studies flagged with `two_sided_bound` `t_pairs` checks during earlier screening batches (`review-12500`, `review-15000`, `review-17500`, `review-32500`, and `review-40000`). All checks recalculate statistics from the published summary tables and text only, without patient-level data or inference of intent.

## Files

- [check_direct_asthma_regression_5.py](./check_direct_asthma_regression_5.py) — standalone Python 3 standard-library script (`--out DIR`) using exact regularized incomplete beta distributions for Student *t*, Welch *t*, and ANOVA *F* tests, plus exact Pearson chi-square (*df* = 1, 2).
- [table_checks.csv](./table_checks.csv) — `14` rows (`6` baseline flags across `5` studies; plus `8` additional checks discovered in the same tables).
- [alternative_explanations.csv](./alternative_explanations.csv) — `6` structured hypothesis checks testing *df* shifts, Welch *t*-tests, and copied cells.
- [notices_and_citations.csv](./notices_and_citations.csv) — `40` rows (`5` target status/notice rows and `35` unique PubMed `citedin` records).

## Verified Input Snapshot

All five targets are sole `v1` records in `research/discovery/pmc/versions.csv` (`direct=Y`, `broad=Y`, absent from `current.csv`) and have `0` overlaps in `research/abstracts/` or `research/datasets/`. Local `.1.xml` copies match the SHA-256 checksums recorded in `research/fulltext/direct/files.csv`:

| Study | PMCID | PMID | DOI | Journal (Year) | Topic | Batch | Bytes | SHA-256 | Supplements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC4257759.1` | `25505548` | `10.1002/iid3.27` | *Immun Inflamm Dis* (2014) | Early life predictors of asthma age-of-onset | `review-32500` | `124,264` | `477f4d9690a1af17593271b39c77beb1baa3e5843ec536feafe351333e6d0bff` | `1` DOCX (Tables S1–S6, Figs S1–S2) |
| S2 | `PMC6074323.1` | `17143023` | `10.5144/0256-4947.2006.461` | *Ann Saudi Med* (2006) | Outcomes of severe asthma in the ICU | `review-40000` | `51,534` | `65b78b2ddedebe7802049c0ebc76ba0d04686e1b25ab00d506693bdcc713d317` | `0` |
| S3 | `PMC9020248.1` | `35465277` | `10.4103/tcmj.tcmj_74_21` | *Tzu-Chi Med J* (2022) | Oral health in children with asthma | `review-17500` | `73,198` | `9f7692e6930a9e17d42467bb4b96fa2807a14dbfd0d64ba6c44a612874a160f4` | `0` |
| S4 | `PMC9577550.1` | `36268011` | `10.3389/fimmu.2022.1024319` | *Front Immunol* (2022) | Rush immunotherapy plus anti-IgE in children | `review-15000` | `107,972` | `a79efcffa5a5e72199672041f43fe43dad5c463f42a489a13e907cc81d0a164f` | `0` |
| S5 | `PMC9936195.1` | `36818725` | `10.3389/fneur.2022.1065942` | *Front Neurol* (2023) | Asthma, brain connectivity, and cognitive decline | `review-12500` | `131,459` | `a4bd7f9e0cea8c578948a5c893d64e7c7c8e715980a530f50326930b0252f8fa` | `0` |

*Supplement verified (`2026-12-28`):* `PMC4257759.1` `iid30002-0141-sd1.docx` (HTTP 200, `1,605,889` B, `7` tables) contains supplementary background tables and figures (`Tables S1–S6`, `Figs S1–S2`); none change the main `Table 2` `t`/`P` findings.

## Summary of Table Findings

- **S1 `PMC4257759.1` (`PMID:25505548`, `1` baseline flag + `1` additional):**
  - `Table 2 r12` `Mother cigarettes/day (n=58)` (`REV32500-006`): printed `t=0.863, p=0.3119`; exact `p(|t|=0.863, df=56)=0.3918` (remains non-significant, corrected `P=1`).
  - Additional checks: `14/17` other `Table 2` rows match exact Student *t* *p*-values within `5%`, whereas `Carpet exposure` (`n=1002, t=5.152`) prints `p=6.2e-5` (exact `3.10e-07`) and `Direct father smoking` (`n=377, t=-4.148`) prints `p=2.6e-4` (exact `4.15e-05`). Both remain highly significant.

- **S2 `PMC6074323.1` (`PMID:17143023`, `1` baseline flag + `1` additional):**
  - `Table 2 r1` `Duration of asthma (n=38 vs 23)` (`REV40000-003`): printed `t=-0.67, P=0.463`; exact `p(|t|=0.67, df=59)=0.5055` (`pooled p=0.512`, `Welch p=0.508`; note `SBP` row below prints `P=0.46`).
  - Additional checks: `Table 2 r2` `Duration of attacks` prints `t=-0.52, P=0.762` (`p(|t|)=0.605`, `pooled=0.607`, `Welch=0.654`) and `r5` `pH` prints `t=10.13` (pooled `11.87`, both `P<0.0001`). All `7` other `Table 2` rows match pooled *t* closely, and all `6` `Table 1` categorical rows match Yates continuity-corrected `chi2(1)` to `2-3` decimals.

- **S3 `PMC9020248.1` (`PMID:35465277`, `1` baseline flag + `3` additional):**
  - `Table 6 r5` `CPI Score` (`MDI n=146 vs DPI n=54`, `REV17500-30`): printed `t=0.23, P=0.66`; exact `p(|t|=0.23, df=198)=0.818` (`M/SD p=0.811`), while printed `P=0.66` duplicates `Table 6` `DMF` row (`t=0.43, p=0.668`).
  - Additional checks: `CPI score` prints the identical ANOVA statistic **`F=12.69, P=0.001*`** across all three distinct groupings — `Table 3` (severity, `k=3`: recomputed `F=12.95`), `Table 4` (dose, `k=3`: `F=14.89`), and `Table 5` (duration, `k=4`: `F=17.71`). Multiple other ANOVA and *t*-test cells also diverge from printed means/SDs: `T3 def` (`27.11` vs `63.50`), `T4 def` (`38.77` vs `176.40`), `T4 DMF` (`93.8` vs `62.48`), `T5 DMF` (`65.50` vs `39.32`), `T1 DMFT` (`8.24` vs `7.43`), `T1 deft` (`6.38` vs `7.18`), `T6 DMF` (`0.43` vs `-1.18`), and `T7 def` (`2.14, P=0.02` vs `+5.75, p=3.37e-08`). None change the qualitative `alpha=0.05` calls.

- **S4 `PMC9577550.1` (`PMID:36268011`, `1` baseline flag + `2` additional):**
  - `Table 7 r1` `Cost/injection` (`RIT n=40 vs CIT n=70`, `REV15000-36`): printed `t=0.837, p=0.330`. Exact `p(|t|=0.837, df=108)=0.4044` and `pooled t=0.913 (p=0.363)`, whereas **Welch *t* (`t=0.978, df=98.2`) gives `p=0.3306`**, matching printed `p=0.330`.
  - Additional checks: `Table 2` `Baseline age` (`9.85±3.37, n=40` vs `8.4±2.40, n=81`) prints `t=1.653, p=0.103`, whereas both pooled (`t=2.723, p=0.0074`) and Welch (`t=2.434, df=59.2, p=0.0180`) *t*-tests cross `0.05`, indicating a baseline age imbalance. `Sex` (`x2=1.791` vs exact `0.787, p=0.375`) and `Diagnosis` (`x2=6.982` vs exact `3.395, p=0.183`) remain non-significant.

- **S5 `PMC9936195.1` (`PMID:36818725`, `2` baseline flags + `1` additional):**
  - `Table 1 r2` `Age` (`n=31 vs 31`, `REV12500-70`): printed `t=0.258, P=0.794`; exact `p(|t|=0.258, df=60)=0.7973` (`+0.0033` rounding gap; M/SD `t=0.213, p=0.832`).
  - `Table 1 r4` `BMI` (`SDs omitted`, `REV12500-71`): printed `t=0.15, P=0.821`; exact `p(|t|=0.15, df=60)=0.8813` (`+0.0603` gap; non-significant either way).
  - Additional check: `Table 1 r1` `Men/women` prints identical counts `17/14 vs 17/14` with `P=0.708` (`chi2(1)=0.000, p=1.000`). Note: symmetric peak intensities in `Table 2` (`dVMHC`) reflect voxel-mirrored homotopic pairs (`±x`).

## Notices and Citations

Queried `2026-12-28` across PubMed (`CommentsCorrections`, `citedin`), CrossRef (`updated-by`/`update-to`, `is-referenced-by-count`), and OpenAlex (`is_retracted`, `cited_by_count`):

- `0/5` targets have retractions, errata, or expressions of concern (`is_retracted=False` on all `5/5`).
- Citation counts (`PubMed citedin / CrossRef / OpenAlex`): `PMC4257759.1` `4 / 11 / 14`; `PMC6074323.1` `5 / 4 / 6`; `PMC9020248.1` `4 / 12 / 19`; `PMC9577550.1` `7 / 10 / 12`; `PMC9936195.1` `15 / 24 / 34`.
- All `35/35` unique PubMed `citedin` records were screened at abstract level (`0` hits), and `34/35` PMC OA S3 citing XMLs returned HTTP 200 and were scanned in full (`PMC13181030` succeeded on one retry after a transient connection reset; `PMC6451732` returned HTTP 404). `0/34` full-text citing XMLs and `0/1` abstract-only records reuse any flagged target numerical value.

## Limits

- Summary-level recalculations only; raw datasets were unavailable (notably `PMC9936195.1` omits `BMI` SDs).
- One PMC OA S3 citing XML request returned HTTP 404 (`PMC6451732`, citing `PMC4257759.1`) and was scanned at PubMed abstract level only. HTTP 404 reflects absence from the PMC OA S3 bucket and does not imply access restriction.
- Two `PMC9936195.1` citing XMLs (`PMC11685908`, `PMC12245930`) lacked DOI/PMID strings in their `<ref>` markup; their full body text was still scanned for flagged numerical values (`0` context hits).
- CrossRef/OpenAlex citations absent from PubMed `citedin` (`7/10` for `PMC4257759.1`, `1` OpenAlex for `PMC6074323.1`, `8/15` for `PMC9020248.1`, `3/5` for `PMC9577550.1`, `9/19` for `PMC9936195.1`) were not fetched.
- Findings describe internal numerical inconsistencies between printed values only and do not establish how the discrepancies arose.

## Reproduction

```bash
python3 -B check_direct_asthma_regression_5.py --out /tmp/dar5_check
```
