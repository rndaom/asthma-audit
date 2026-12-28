# Static Arithmetic Checks on 32 Unchecked Supplement Files

Offline static checks on the 32 cached supplementary spreadsheets from `../batch4000/` and `../batch6000/` that have no rows in `batch4000/checks.csv` or `batch6000/checks.csv`.

## Scope and Reconciliation

- `../batch4000/digests.csv` lists **45** files; `../batch4000/checks.csv` covers **36** unique items (including item `440`, `PMC11982639`, recorded with `rule=static_parse`), leaving **9** files.
- `../batch6000/digests.csv` lists **58** files; `../batch6000/checks.csv` covers **35** unique items (including item `229`, `PMC7984952`, recorded with `rule=static_parse`), leaving **23** files.
- Total audited here: **9 + 23 = 32** files (29 legacy `.xls` BIFF8 and 3 `.xlsx`, 1 sheet each, every SHA-256 verified against `digests.csv`).
- All parsing uses `../content/static_cells.py` in offline mode with zero formula evaluation, zero macro execution, and zero network requests. Items `440` and `229` are outside this 32-file residual set (both have `static_parse` entries in their batch `checks.csv` and separate analyses in `../../replications/korean-supplements/`).

## Summary Counts

| Metric | Count |
| --- | ---: |
| Target files audited | 32 |
| `checkable` | 28 |
| `checkable_partial` | 2 |
| `non_checkable` | 2 |
| Total checks in `checks.csv` | 1,677 |
| `pass` | 1,618 |
| `info` (parametric benchmarks without exact test/N) | 20 |
| `flag` (mirrored 1:1 in `flags.csv`) | 39 |
| Files with >=1 flag | 8 (6 PMCIDs) |
| Flag severity (`high` / `moderate` / `minor`) | 25 / 4 / 10 |

## Verified Discrepancies (39 flags across 8 files)

All discrepancies describe arithmetic or label mismatches observable in static cached tables; none imply intent.

### 1. `batch6000` item `351` — `PMC8569021` (`aair-13-945-s001.xls`, 23 flags: 22 `high`, 1 `minor`)
- **All 11 years (2002–2012), columns `J4:J14` and `K4:K14` (`canister_mean_ge_bin_lower_bound_overall` / `users`):** Row bin counts (`0, 1, 2, 3–6, 7–12, ≥13`) sum exactly to `N` and all 66 bin percentages match `n/N`. However, every printed value labeled `"Mean Number of SABA canisters in overall asthmatic patients"` (`J4:J14`) and `"Mean Number of SABA use among the patients who used SABA"` (`K4:K14`) falls strictly below the mathematical lower bound implied by the row's own canister bins (assigning `3–6→3`, `7–12→7`, `≥13→13`): e.g. 2002 overall `0.15` vs `≥0.221`, 2002 users `2.05` vs `≥2.968` (`−0.918`). Across all 11 years, the printed means and SDs match averaging the **ordinal bin codes `{0, 1, 2, 3, 4, 5}`** (overall) and **`{1, 2, 3, 4, 5}`** (users) — e.g. 2002 overall `0.152 ± 0.648` vs printed `0.15 ± 0.65`, 2002 users `2.047 ± 1.332` vs printed `2.05 ± 1.33`.
- **2010 overall SD (`J12`, `minor`):** Printed `0.17 ± 0.67` duplicates the 2009 cell (`J11`) verbatim; the computed ordinal-code `0–5` SD for 2010 is `0.683` (`diff = −0.013`), whereas all other 10 years match ordinal-code SD within `≤0.005`.

### 2. `batch6000` item `398` — `PMC8914610` (`aair-14-220-s003.xls`, 3 `high` flags)
- **Follow-up.** [The model and rounding check](../../replications/emergency-rates/README.md) found that the published regression method offers a plausible explanation. These three flags are conditional on interpreting the figures as raw means. They should be excluded from confirmed error totals.
- **Arithmetic mean check.** All 36 percentage checks, 14 subgroup count sums, and 4 hospitalization-duration bounds pass. Three `"per person-year, mean ± SE"` rows report a Total mean strictly below *both* its `≥3` and `<3` subgroup means, which cannot arise under any positive subgroup person-time weights:
  - `D21,F21,H21` (Asthma-related ER visits, Inhaled): Total `0.04 ± 0.00` vs `≥3` `0.11 ± 0.02` (`n=1,198`) and `<3` `0.09 ± 0.27` (`n=8,785`; implied `<3` SD `= 25.31`; `n`-weighted mean `0.092`).
  - `E21,G21,I21` (Asthma-related ER visits, Oral): Total `0.06 ± 0.02` vs `≥3` `0.12 ± 0.04` (`n=3,386`) and `<3` `0.22 ± 0.50` (`n=24,499`; implied `<3` SD `= 78.26`; `n`-weighted mean `0.208`).
  - `E24,G24,I24` (Asthma-related hospitalizations, Oral): Total `0.21 ± 0.05` vs `≥3` `0.47 ± 0.10` and `<3` `0.31 ± 0.16` (implied `<3` SD `= 25.04`; `n`-weighted mean `0.329`).
- The aggregate subgroup and event counts reconcile. The exact calculations behind the reported rates remain unavailable.

### 3. `batch6000` item `148` — `PMC7373267` (`pmed.1003145.s006.xlsx`, 5 flags: 3 `moderate`, 2 `minor`)
- **`C5:E5` through `C9:E9` (`printed_pct_vs_raw_n_over_N`):** For 5 of 7 drugs, printed escalation percentages differ from raw `Escalated N / Total N` by `−2.18` to `+1.03` pp:
  - `ICS: inhaler dose` (`C5:E5`): `1,760 / 6,182 = 28.470%` vs printed `29.5%` (`+1.030` pp, `moderate`).
  - `LABA` (`C6:E6`): `464 / 4,078 = 11.378%` vs printed `11.0%` (`−0.378` pp, `minor`).
  - `LTRA` (`C7:E7`): `375 / 1,751 = 21.416%` vs printed `20.5%` (`−0.916` pp, `moderate`).
  - `Theophylline` (`C8:E8`): `375 / 605 = 61.983%` vs printed `59.8%` (`−2.183` pp, `moderate`).
  - `LAMA` (`C9:E9`): `157 / 663 = 23.680%` vs printed `23.2%` (`−0.480` pp, `minor`).
- Every printed 95% CI matches the Wald interval around the *printed* percentage (`p_printed ± 1.96·SE(p_printed)`) within `≤0.10` pp, and raw `n/N` falls inside every printed 95% CI. Both `LTRA` and `Theophylline` print `Escalated, N = 375` (implied counts at printed %: `359` and `362`). Cached `xml_meta` labels this table `"Percentage of patients that escalated in the outcome year following stepdown"`; censoring-adjusted/weighted rates or a count mismatch cannot be distinguished from the static table alone.

### 4. `batch6000` item `206` — `PMC7840863` (`aair-13-330-s003.xls`, 2 flags: 1 `moderate`, 1 `minor`)
- Cross-checking the `EDN` responder/non-responder block (`n=9` + `n=5` = `14` of `15` patients) against `item=204` (`s001`, `n=15`) recovers the exact 15th patient across 6 of 8 columns (`FeNO`, `FEV1`, `BMI`, `Age`, `Onset age`, `Duration`) with `|x_var − x_mean| ≤ 0.05` and all values inside reported `s001` ranges. Two columns do not reconcile:
  - **`C4:C5 vs s001!B14:C14` (`Eosinophil count`, `moderate`):** Naive subtraction yields `x_15 = 103.90` cells/µL (below `s001` minimum `204`) and `SS_15 − SS_14 = −27,696.4 < 0`. However, all 6 `s003` eosinophil cells match integer multiples of `100` cells/µL (sums `8,000, 2,600, 7,600, 2,200, 4,900, 4,900`; `(n−1)·SD²/10,000 = 156.86, 18.80, 166.20, 29.00, 16.00, 198.83`), pointing to nearest-`100` rounding in `s003` versus unrounded `204` in `s001`.
  - **`D4:D5 vs s001!B15:C15` (`Serum EDN`, `minor`):** `x_mean = 58.20` (rounding range `[57.65, 58.75]`, overlapping `s001` minimum `58.60`), while `x_var = 50.20` (rounding range `[47.75, 52.54]`), `5.1–11.0` ng/mL below `x_mean` and below `58.60`.

### 5. `batch6000` item `428` — `PMC9066077` (`apa-12-e21-s003.xls`, 2 `minor` flags)
- **`B6:D6` and `B6,D6,E6,G6` (`DM`, `Matched control`):** Printed `n = 97`, `N = 512`, `% = 18.75%`. Raw `97 / 512 = 18.9453%` (`diff = −0.1953` pp), and exact 1:4 matching against the case row (`24 / 128 = 18.75%`) gives `4 × 24 = 96` (`96 / 512 = 18.7500%`), consistent with a 1-unit count typo (`97` instead of `96`). All other 179 percentage checks, 19 matching-ratio checks, and all 18 categorical + 10 continuous cross-table ACO case identities across `s001–s005` pass.

### 6. `batch6000` item `399` — `PMC8914610` (`aair-14-220-s004.xls`, 1 `minor` flag)
- **`C16:C21` (`Specialty of physician at index date`):** Six categories sum to `1,054,677` vs header `N = 1,054,707` (`diff = −30`, `0.0028%`), consistent with 30 missing/unclassified records or a transcription difference. Age, Insurance, and Setting sums each equal `1,054,707`, and all 18 percentages pass.

### 7. `batch4000` item `435` — `PMC11982639` (`aair-17-196-s002.xls`, 1 `minor` flag)
- **`A5:B5` (`Redundant or irrelevant index (35)`):** Lists **42** comma-separated entries (41 unique; `hemoptysis` appears twice) and repeats **6** medications verbatim from `R06` (`LABA, LAMA, omalizumab, leukotriene modifiers, antibiotics, anti-fungal medicine`). Subtracting `1` duplicate and `6` overlaps with `R06` yields `42 − 1 − 6 = 35`. Note `R04` (`Data missing>15% (12)`) equals 12 when `G test (β-1,3-D-glucan)` is kept intact and `serum specific IgE` plus its 8 listed allergens count as 1 variable group.

### 8. `batch4000` item `436` — `PMC11982639` (`aair-17-196-s003.xls`, 2 `minor` flags)
- **`C4:C21` and `G4:G21` (`highest_loading_marker_matches_max_abs`):** All 18 variables have loadings in `[−1, 1]` and communalities `h² ≤ 0.9609`. Two columns carry the `†` marker (`"Variable with the highest loading"`) on a cell smaller in magnitude than another entry in the same column: Component 2 marks `C19 Eosinophils (%) = +0.612†` rather than `C6 Neutrophils (%) = −0.657`, and Component 6 marks `G16 Monocyte (%)* = +0.443†` rather than `G20 BMI (kg/m²) = +0.545`.

## Non-Checkable and Partially Checkable Files

- **`non_checkable` (2 files):**
  - `batch4000` item `457` (`PMC12117489`, `aair-17-349-s001.xls`): External air-quality guideline threshold table (Korean `Good/Moderate/Bad/Very bad` and WHO 2021 limits for PM10, PM2.5, NO2, SO2, O3, CO across 1-h/8-h/24-h averaging periods). Contains policy thresholds only — no study observations, counts, totals, percentages, CIs, or P-values.
  - `batch6000` item `14` (`PMC6761076`, `aair-11-818-s001.xls`): Qualitative study-characteristics table (17 studies; `Author/year`, diagnostic criteria symbols `①–⑨`/ICD-9 `493`/questionnaire, `Exposure duration` with 7 `N/A` or blank, `Covariates/confounders` free text). No counts, totals, percentages, CIs, or P-values. (Minor editorial duplication in `R20`: `"bronchodilator induced reversibility or bronchodilator induced reversibility"`.)
- **`checkable_partial` (2 files):**
  - `batch4000` item `436` (`PMC11982639`, `aair-17-196-s003.xls`): Orthogonal factor loading matrix only; bounds, communalities, and `†` markers checked, but raw correlation matrix and eigenvalues are absent.
  - `batch6000` item `519` (`PMC9523419`, `aair-14-565-s005.xls`): `2 × 4` biomarker summary (`InTotal IgE` — label typo for `ln Total IgE` — and `Eosinophil (%)`) with no group `n`s in the sheet. All 3 eosinophil `%` values quoted in cached `PMC9523419.1.xml` prose match verbatim (`3.8% ± 2.9%`, `5.2% ± 3.5%`, `5.5% ± 5.6%`). Exact age-7 lab-assayed group `n`s are absent from both the sheet and main XML; Welch `t` tests using Table 1 cohort `n`s (`1,168 / 109 / 189 / 113`) are recorded as `info` benchmarks only.

## Coverage Limits

- Passing static consistency checks on aggregate cells establishes only internal arithmetic consistency under the specific rules listed in `checks.csv`; it does not validate raw participant-level data, analytic code, selection criteria, or unpublished adjustments.
- Main-article XML was cached locally for only 1 of the 16 unique PMCIDs (`PMC9523419.1.xml`); the other 15 PMCIDs have cached `xml_meta` JSON (title, journal, year, abstract, supplement captions) only.
- Small-`n` non-parametric tests (e.g. Kruskal-Wallis/Mann-Whitney in `PMC10079522` `s002`/`s003` and `PMC7840863` `s003`, Wilcoxon signed-rank in `PMC7455863` `app8`) cannot be reproduced exactly from summary means/SDs alone.
- `PMC9066077` `s001–s005` list `BMI` (`~2.8`) and `SBP` (`~2.8`) as small values consistent with ordinal category codes; the codebooks are not in the cached `.xls` files.

## Files

- `check_nulls.py` — Pure Python 3 stdlib script (imports `../content/static_cells.py`, zero network calls).
- `inventory_32.csv` — 32 rows (12 columns), SHA-256 `3d323a6abec3`.
- `checks.csv` — 1,677 rows (12 columns), SHA-256 `8ea83b2ef94a`.
- `flags.csv` — 39 rows (12 columns), SHA-256 `b191f987db58`.
- `.gitignore` — Ignores `__pycache__/`.

## Reproduction

```bash
python3 -B check_nulls.py
python3 -B check_nulls.py --out /path/to/temp_dir
```
