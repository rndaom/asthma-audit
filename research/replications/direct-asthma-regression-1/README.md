# Direct-Asthma Regression Audit — Set 1

Access date: `2026-12-28`

This directory holds a standalone replication of five `direct` PMC Open Access XML (`v1`) asthma studies flagged during earlier screening batches (`review-7500`, `review-10000`, `review-22500`, and `review-30000`). All checks recalculate statistics from the published summary tables, text, and public supplements only, without patient-level data or inference of intent.

## Files

- [check_direct_asthma_regression_1.py](./check_direct_asthma_regression_1.py) — standalone Python 3 standard-library script (`--out DIR`) using exact regularized incomplete beta distributions for Student *t*, Welch *t*, and ANOVA *F* tests, plus exact Pearson chi-square (*df* = 1), Wald *z*, and 2×2 odds ratio/CI calculations.
- [table_checks.csv](./table_checks.csv) — `29` rows (`13` baseline flags: `10` confirmed discrepancies and `3` benign omitted `<` symbols; plus `16` additional checks discovered in the same tables and supplements).
- [alternative_explanations.csv](./alternative_explanations.csv) — `9` structured hypothesis checks testing ordinary arithmetic, rounding, coding, or transcription explanations.
- [notices_and_citations.csv](./notices_and_citations.csv) — `68` rows (`5` target status/notice rows and `63` unique PubMed `citedin` records).

## Verified Input Snapshot

All five targets are sole `v1` records in `research/discovery/pmc/versions.csv` (`direct=Y`, `broad=Y`, absent from `current.csv`) and have `0` overlaps in `research/abstracts/` or `research/datasets/`. Local `.1.xml` copies match the SHA-256 checksums recorded in `research/fulltext/direct/files.csv`:

| Study | PMCID | PMID | DOI | Journal (Year) | Topic | Batch | Bytes | SHA-256 | Supplements |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC11406832.1` | `39285415` | `10.1186/s12890-024-03266-5` | *BMC Pulm Med* (2024) | Serum Rac1 and pediatric asthma | `review-7500` | `106,134` | `bc1909e0db8383b09b1c571d025f1328414e187e3f5365f12e0b1ce1814340d5` | `1` JPG editing certificate (no data) |
| S2 | `PMC4935459.1` | `27277384` | `10.3892/ijmm.2016.2634` | *Int J Mol Med* (2016) | miRNA regulation in dust mite-induced asthma | `review-30000` | `111,044` | `7253fb1e1a8c4a557f694f966e36cb20e9976e1ecf7ec406cbcd3a74f74a22f0` | `0` |
| S3 | `PMC7313451.1` | `32512940` | `10.3390/ijerph17114010` | *IJERPH* (2020) | Air pollution, weather, and asthma ER visits | `review-22500` | `145,407` | `d149b113df70391ca7e29daadb19c6cca1c80d7fb6f0accded64a608ed4d37ec` | `1` PDF (Tables S1–S4, 3 pp) |
| S4 | `PMC4899882.1` | `27279354` | `10.1038/npjpcrm.2016.27` | *NPJ Prim Care Respir Med* (2016) | GP utilisation by education in COPD/asthma | `review-30000` | `118,280` | `b6adb3c6aeebf3e2634514c01401047f7f9ba2f98e4ec01c392355511c898676` | `0` |
| S5 | `PMC10676224.1` | `38022750` | `10.2147/JAA.S429981` | *J Asthma Allergy* (2023) | IL-4 (C590T) polymorphism and asthma severity | `review-10000` | `97,056` | `47468127919b65e2bc43a3410132e6bd8e66feb67ac941ffa599a6f8ce6af48e` | `0` |

*Supplements verified (`2026-12-28`):* `PMC11406832.1` `12890_2024_3266_MOESM1_ESM.jpg` (HTTP 200, `1,128,025` B) is an English-language editing certificate containing no data tables. `PMC7313451.1` `ijerph-17-04010-s001.pdf` (HTTP 200, `347,370` B, `3` pp) contains Supplementary Tables `S1–S4` and Figure `S1`.

## Summary of Table Findings

- **S1 `PMC11406832.1` (`PMID:39285415`, `5` baseline flags + `4` additional):**
  - `3/5` baseline flags in `Table 5` (`REV7500-38` to `REV7500-40`) are benign omitted `<` symbols: `IL-5` (`W=14.704`, exact `P=1.26e-04`), `IL-6` (`W=14.461`, exact `P=1.43e-04`), and `IL-33` (`W=15.336`, exact `P=9.00e-05`), each printed as `P=0.001`.
  - `Table 5 r9` `PEF` (`REV7500-41`): printed `b=-1.802, SE=0.921, W=3.811, P=0.040, OR=0.172 (0.035-0.972)`. Recomputed `exp(b)=0.165`, `(b/SE)^2=3.828` (`p=0.0504`), `p(W=3.811)=0.0509`, and `CI=[0.027-1.003]` (spans `1.0`). Abstract and Results group PEF among `P<0.05` protective factors.
  - `Table 5 r10` `MMEF` (`REV7500-42`): printed `b=-0.112, SE=0.042, W=5.915, P=0.014, OR=0.893 (0.725-0.968)`. Recomputed `exp(b)=0.894`, `(b/SE)^2=7.111`, and `CI=[0.823-0.971]` (remains significant either way).
  - Additional checks: `Table 1` `TNF-alpha` prints `t=1.723, P<0.001` (missing `-` and leading `1` from pooled `t=-11.723, p=2.99e-21`; all 8 other `Table 1` rows match to 3 decimals); `Table 3` `IL-33` prints `F=16.89` vs exact `F(2,76)=14.89` (`p=3.50e-06`; all 17 other `Table 2/3` ANOVA rows match within `0.05`); `Table 4` prints unit/cutoff errors (`X6 FVC >=80.33 L`, `X7 FEV1/FVC >=0.10` duplicating `X1 Rac1`); `Table 5` `FVC` prints `CI 0.115-1.725` spanning `1.0` despite `P=0.024` (recomputed `[0.097-0.849]`) and `Rac1` prints `0.125~0.774` vs `[0.130-0.923]`.

- **S2 `PMC4935459.1` (`PMID:27277384`, `2` baseline flags + `5` additional):**
  - Baseline `Table VII` (`n=62` vs `62`, `df=122`): `IL-13` (`REV30000-010`) prints `t=1.528, p=0.109` vs `p(t)=0.129` and M/SD `t=-1.719 (p=0.088)`; `IL-10` (`REV30000-011`) prints `t=2.598, p=0.006` vs `p(t)=0.011` and M/SD `t=-3.358 (p=0.001)`.
  - Additional `Table VII` checks: all `7/7` rows disagree across printed `t`, printed `p`, and M/SD `t`, including `IL-4` (`t=6.920, p=0.623` vs `p(t)=2.25e-10`, M/SD `t=-0.624, p=0.534`), `IL-6` (`t=10.717, p=0.918` vs `p(t)=2.73e-19`, M/SD `t=0.362, p=0.718`; Asthma SD `18.79` equals Control mean `18.79`), `gamma-IFN` (`t=8.178` vs M/SD `-5.544`), `TNF-alpha` (`t=6.767, p=0.045` vs M/SD `-5.829, p=4.67e-08`), and `IL-12` (`t=2.898, p=0.007` vs M/SD `-9.993, p=1.52e-17`). Neither Welch nor one-sided *t*-tests reconcile `Table VII`.
  - Additional `Table I` check: footnote and Results state no significant difference in sex and age (`chi2=0.667, p=0.414`), which tests sex only; printed age (`6.05±2.15` vs `7.83±3.30`) yields `t=-3.559, p=5.32e-04`.
  - Additional `Table V` check: although the header specifies `n=12` vs `12` (`df=22`), `9/10` rows yield implied `t_crit=2.097-2.104`, matching `t_0.025(df=18)=2.101` (`n=10` per group), and `miR-4312` (`t=0.999`) gives `p=0.3310` at `df=18` (printed `0.331`). `miR-513a-5p` prints Control `2.288±.02565` (consistent with decimal typo for `±0.2565`), and `miR-126-3p` prints `t=-24.619` vs CI-implied `-10.54`.

- **S3 `PMC7313451.1` (`PMID:32512940`, `2` baseline flags + `2` additional):**
  - `Table 5 r14` `12-17y Male O3` (`REV22500-012`): `1.011 (0.997-1.005), p=0.123` (OR exceeds upper bound `1.005`).
  - `Table 5 r15` `12-17y Male PM10` (`REV22500-013`): `0.998 (0.990-0.123), p=0.550` (reversed CI; `0.123` duplicates the `O3` row `p`-value directly above).
  - Additional checks: `Table 5 r20` `12-17y Male Relative humidity` prints `1.007 (0.990-1.0.24)` (extra dot typo for `1.024`). Supplementary PDF `Table S2` totals match exactly (`25,379` ER visits: `14,383` male, `10,996` female), `Table S3` ANOVA `F`-values match within `0.8`, and `Table S4` has `0/24` ORs outside printed 95% CIs.

- **S4 `PMC4899882.1` (`PMID:27279354`, `2` baseline flags + `2` additional):**
  - `Table 4 r11` `Asthma >=60y med-low quartile` (`REV30000-008`): `2.03*** (1.72-1.39)` (reversed CI; log-symmetric upper bound `2.03^2/1.72 = 2.396`, consistent with digit typo `1.39` for `2.39`).
  - `Table 4 r19` `COPD >=60y GP list size/100` (`REV30000-009`): `0.99** (1.01-1.03)` (OR below CI and conflicts with `** p<0.01` direction; geometric midpoint `1.020`).
  - Additional checks: `Table 4 r4` `Asthma 40-59y Low education` prints `0.97-1-13` (en-dash replacing decimal in `1.13`); `Table 1` vs `Table 2` `COPD >=60y` Basic education `N` sums differ by `4` patients (`18,391+5,566=23,957` vs `23,961`; all other `5` sums match exactly).

- **S5 `PMC10676224.1` (`PMID:38022750`, `2` baseline flags + `3` additional):**
  - `Table 4 r5` `Female-Sex` (`REV10000-29`): printed `2.01 (0.4609, 1.8166), p=0.052` — exact verbatim copy of `Table 4 r9` `CT+TT` CI `(0.4609, 1.8166)` (`OR=0.92, p=0.80`).
  - `Table 4 r6` `Child-onset` (`REV10000-30`): printed `2.36 (0.2226, 1.0189), p=0.052`. Reciprocal `1/2.36 = 0.424` lies inside `(0.2226, 1.0189)` (`geom=0.476`), consistent with inverted reference group (`Table 3` shows `Adult-onset` higher in severe asthma: `76.11%` vs `60.78%`, `p=0.015`). Both `OR=2.01` and `OR=2.36` are cited in the Abstract and Results as `p=0.05` risk factors for severe asthma.
  - Additional `Table 2` allele checks (all `6` allele cells disagree with exact 2×2 recomputations, while genotype rows match): `P1` (`Mild vs Control`) exact `OR=2.217 (1.470-3.345), p=1.26e-04` vs printed `C: 3.56 (1.94-6.51) p=0.001*`, `T: 2.35 (1.30-3.54) p=0.002*`; `P2` (`Severe vs Control`) exact `OR=1.354 (0.891-2.057), p=0.155` vs printed `C: 2.48 (1.08-4.10) p=0.04`, `T: 1.49 (0.95-2.32) p=0.12`; `P3` (`Mild vs Severe`) exact `OR=1.637 (1.091-2.458), p=0.017` vs printed `C: 1.76 (0.460-1.372) p=0.003*` (OR outside CI, CI spans `1.0`, and exact `p=0.017` fails the paper's Bonferroni threshold `p<=0.01`) and `T: 3.41 (1.75-6.69) p<0.001*`.

## Notices and Citations

Queried `2026-12-28` across PubMed (`CommentsCorrections`, `citedin`), CrossRef (`updated-by`/`update-to`, `is-referenced-by-count`), and OpenAlex (`is_retracted`, `cited_by_count`):

- `0/5` targets have retractions, errata, or expressions of concern (`is_retracted=False` on all `5/5`).
- Citation counts (`PubMed citedin / CrossRef / OpenAlex`): `PMC11406832.1` `2 / 4 / 4`; `PMC4935459.1` `34 / 48 / 60`; `PMC7313451.1` `12 / 27 / 36`; `PMC4899882.1` `9 / 12 / 18`; `PMC10676224.1` `6 / 5 / 6`.
- All `63` unique PubMed `citedin` records were screened at abstract level, and `40/43` targeted PMC OA S3 citing XMLs returned HTTP 200 and were scanned in full (`1/2` for `PMC11406832.1`, `13/14` review/MA PMCIDs for `PMC4935459.1`, `12/12` for `PMC7313451.1`, `8/9` for `PMC4899882.1`, and `6/6` for `PMC10676224.1`). All `40/40` fetched XMLs matched the target reference; `0/40` full texts and `0/23` abstract-only records reuse any flagged target numerical value.

## Limits

- Summary-level recalculations only; raw datasets were unavailable, so unprinted exclusions, transformations, or model specifications cannot be ruled out.
- Three PMC OA S3 citing XML requests returned HTTP 404 (`PMC13687695`, `PMC6348592`, `PMC11075343`); these three were scanned at PubMed abstract level only. HTTP 404 reflects absence from the PMC OA S3 bucket and does not imply access restriction.
- For `PMC4935459.1`, S3 XML downloads prioritized all `14` review/meta-analysis citing PMCIDs (`13` HTTP 200, `1` HTTP 404); the remaining `17` non-review PMCIDs and `3` PubMed-only PMIDs without PMCIDs (`PMID:39754769`, `PMID:34239066`, `PMID:32152961`) were scanned at abstract level only.
- CrossRef/OpenAlex citations absent from PubMed `citedin` (`2` for `PMC11406832.1`, `14/26` for `PMC4935459.1`, `15/24` for `PMC7313451.1`, `3/9` for `PMC4899882.1`) were not fetched.
- Findings describe internal numerical inconsistencies between printed values only and do not establish how the discrepancies arose.

## Reproduction

```bash
python3 -B check_direct_asthma_regression_1.py --out /tmp/dar1_check
```
