# `batch12000` Supplement Arithmetic Review

Static offline verification of the remaining **601** table keys (`228` unique PMCIDs across `239` unique S3 prefixes; `11` PMCIDs have two versions) from `../objects.csv` (`3,611` unique keys total minus the `3,010` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, and `batch10000`).

## Scope and Triage (`status.csv`, 601 rows)

- All **239/239** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Triage is content- and safety-first (no arbitrary 150 KB cutoff), while enforcing static reader limits (`<= 5,000,000` B compressed/uncompressed, `<= 200` zip entries, zero VBA/macros, zero formula evaluation, zero IPD/omics/vague captions).
- Extensions across 601 keys: `.xlsx` **521**, `.xls` **51**, `.csv` **29** (`0` macro-enabled extensions).

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 388 |
| `skip_vague_caption` | 137 |
| `selected_safe_aggregate` | 22 |
| `skip_risky_or_individual_data_cue` | 17 |
| `skip_topic_unclear` | 15 |
| `skip_oversized` (`> 5,000,000` B static cap) | 12 |
| `skip_no_aggregate_cue` | 10 |
| **Total** | **601** |

## Retrieved Workbooks (`digests.csv`, 22/22 HTTP `200`, byte-verified, 808,451 B)

All **22** selected strictly aggregate clinical/epidemiologic/meta-analysis workbooks (`7` unique PMCIDs) passed zip-entry, uncompressed-size, encryption, and macro guards (`1` worksheet per file, `0` formula cells/records across all 22 workbooks) and parsed cleanly via `../content/static_cells.py` (`0` parse limits; `0` parsed without comparisons).

## Check Summary (`checks.csv`: 60 rule rows, 2,513 comparisons; `flags.csv`: 27 flags)

Severity counts: **7** `high`, **8** `moderate`, **10** `minor`, **2** `note`.

| Item | PMCID | File | Comparisons | Flags |
| ---: | --- | --- | ---: | ---: |
| 36 | `PMC10186125` | `aair-15-348-s001.xls` | 72 | 2 |
| 37 | `PMC10186125` | `aair-15-348-s002.xls` | 137 | 3 |
| 38 | `PMC10186125` | `aair-15-348-s003.xls` | 24 | 0 |
| 44 | `PMC10243630` | `pmed.1004176.s002.xlsx` | 472 | 0 |
| 45 | `PMC10243630` | `pmed.1004176.s003.xlsx` | 392 | 0 |
| 46 | `PMC10243630` | `pmed.1004176.s004.xlsx` | 88 | 0 |
| 69 | `PMC10359642` | `aair-15-437-s002.xls` | 68 | 0 |
| 70 | `PMC10359642` | `aair-15-437-s003.xls` | 6 | 0 |
| 71 | `PMC10359642` | `aair-15-437-s004.xls` | 136 | 1 |
| 72 | `PMC10359642` | `aair-15-437-s005.xls` | 60 | 0 |
| 80 | `PMC10442585` | `aoem-35-e26-s003.xls` | 132 | 0 |
| 81 | `PMC10442585` | `aoem-35-e26-s004.xls` | 112 | 0 |
| 82 | `PMC10442585` | `aoem-35-e26-s005.xls` | 76 | 1 |
| 83 | `PMC10442585` | `aoem-35-e26-s006.xls` | 20 | 1 |
| 84 | `PMC10442585` | `aoem-35-e26-s007.xls` | 205 | 1 |
| 296 | `PMC8563101` | `apa-11-e42-s001.xls` | 80 | 17 |
| 297 | `PMC8563101` | `apa-11-e42-s002.xls` | 16 | 0 |
| 529 | `PMC9709680` | `aair-14-730-s001.xls` | 16 | 0 |
| 530 | `PMC9709680` | `aair-14-730-s002.xls` | 5 | 0 |
| 585 | `PMC9880296` | `aair-15-55-s001.xls` | 288 | 1 |
| 586 | `PMC9880296` | `aair-15-55-s002.xls` | 96 | 0 |
| 587 | `PMC9880296` | `aair-15-55-s003.xls` | 12 | 0 |

## Verified Findings (27 flags across 8 files; no inference of intent)

All cell coordinates are true 1-based Excel coordinates (`R{row}C{col}`) from `static_cells.py`.

### 1. `item 296` — `PMC8563101` (`apa-11-e42-s001.xls`; 4 `high`, 6 `moderate`, 7 `minor`)
- **`gm_ratio_consistency` (`R14C6`–`R23C6`, `SCCA2`, 10 flags):** Column `C6` is labeled `"Difference in geometric means"`. For `SCCA1` (`R4C6`–`R13C6`), all 10 entries match the geometric mean ratio `10^|C3|` within `±0.09` (ratio `C6 / 10^|C3|` = `0.98–1.05×`). For `SCCA2` (`R14C6`–`R23C6`), all 10 entries diverge from `10^|C3|`:
  - `R17C6` (`Healthy vs. AD 2`, `high`): printed `34.4` vs `10^1.38 = 23.99` (`+10.41`, `1.43×`)
  - `R20C6` (`BA vs. AD 2`, `high`): printed `31.2` vs `10^1.32 = 20.89` (`+10.31`, `1.49×`)
  - `R22C6` (`AR vs. AD 2`, `high`): printed `33.2` vs `10^1.36 = 22.91` (`+10.29`, `1.45×`)
  - `R23C6` (`AD 1 vs. AD 2`, `high`): printed `20.0` vs `10^1.14 = 13.80` (`+6.20`, `1.45×`)
  - `R14C6`–`R16C6`, `R18C6`–`R19C6`, `R21C6` (`moderate`): printed `1.5, 1.3, 2.1, 1.0, 2.0, 2.1` vs `1.17, 1.05, 1.74, 1.12, 1.51, 1.70`
- **`gm_ratio_transitivity` (`SCCA2`, 7 `minor` flags):** `C6` also breaks multiplicative transitivity (`1.22–1.43×`, e.g., `Healthy->BA->AD 1`: `1.5 × 2.0 = 3.00` vs direct `2.10`; `Healthy->AD 1->AD 2`: `2.1 × 20.0 = 42.00` vs direct `34.40`), and fails additive transitivity (`2.1 + 20.0 = 22.1` vs `34.4`). By contrast, `C3` (`log10` differences) passes both CI-symmetry (`20/20`) and additive transitivity (`20/20` triplets within `±0.02`).
- Note: Column `C6` represents a ratio rather than a difference; the source table does not provide raw group means/SDs, so the exact cause of the `SCCA2` `C6` offset cannot be resolved from the spreadsheet alone.

### 2. `item 36` — `PMC10186125` (`aair-15-348-s001.xls`; 2 `high`)
- **`R4C6` (`19–39`, `NC`, `Female`, `high`):** Printed `0.97 ± 0.54` (adjacent `Male` `0.99 ± 0.03`, `Total` `0.98 ± 0.04`; other `NC` female strata `0.07–0.23`), consistent with a decimal-place or digit typo.
- **`R9C10` (`Total`, `HC`, `Total`, `high`):** Printed `0.96 ± 0.8` (adjacent `Male` `0.97 ± 0.07`, `Female` `0.95 ± 0.09`; age-stratum `HC Total` SDs `0.04–0.12`), consistent with a missing zero (`0.08`).

### 3. `item 84` — `PMC10442585` (`aoem-35-e26-s007.xls`; 1 `high`)
- **`R4C9` (`Machine`, `Female`, header `n = 2`, `high`):** Printed `No. = 2.0`, `% = 2.6`; computed `2 / 2 = 100.00%` (`diff = −97.40` pp). Sub-rows `R5C9` and `R6C9` correctly report `1 / 2 = 50.0%`.
- Ordinary note (not flagged): Six `1 / 120` sub-rows (`R21C5`, `R22C5`, `R24C5`, `R25C5`, `R29C5`, `R30C5`) print `0.85%` vs `0.833%`, within `0.02` pp and consistent with halving the parent row's rounded `1.7%`. Cross-file total across `s003`–`s007` sums cleanly to `664 + 143 + 71 + 29 + 120 = 1,027`.

### 4. `item 37` — `PMC10186125` (`aair-15-348-s002.xls`; 1 `moderate`, 1 `minor`, 1 `note`)
- **`R23C3:C5` (`Duration of cough (mon)`, `moderate`):** Printed `34.6 ± 5.2` (`n = 137`) vs `54.1 ± 13.7` (`n = 63`), `P = 0.107`. Assuming SD gives Student `P = 3.81e-33` and Welch `P = 7.80e-17` (far outside the `±0.05` rounding box). Treating `5.2` and `13.7` as SEs yields `t = 1.33`, `P = 0.185` (skew/non-parametric testing is also a plausible explanation). All other 4 continuous rows in `item 37` and all 14/14 continuous rows in `item 38` lie inside their exact rounding-feasible Student `t` P-value intervals.
- **`R11C3:C4` (`Asthma`, `minor`):** Printed `8 (5.8)` and `14 (22.6)`. `14 / 62 = 22.58%` implies `1` missing response in `RUCC` (`14 / 63 = 22.22%`), which is omitted from footnote `*`. (The `Treatments for CC` block `R45`–`R50` also implies undisclosed missingness with `n = 55` in `RUCC`, `53` for Codeine, outside footnotes `*`, `†`, `‡`.)
- **`R36C4` (`Bronchial provocation test (+)`, `RUCC`, `note`):** Printed bare numeric `0.0` rather than `0 (0)`.

### 5. `item 585` — `PMC9880296` (`aair-15-55-s001.xls`; 1 `moderate`)
- **`R35C8` (`Allergic rhinitis`, `30–39`, `Model 5`, `moderate`):** Printed `1.56 (1.52–1.58)`. Under worst-case simultaneous 2-decimal rounding (`±0.005`), max `lo × hi = 2.4171 < min est² = 2.4180`; the symmetric upper bound is `1.601`. Adjacent `Model 6` (`R35C9`) reports `1.56 (1.53–1.58)`, consistent with a 1-digit rounding/transcription shift in the lower bound or point estimate. Cox CIs can also differ slightly from symmetric Wald intervals. All other `143` cells in `item 585` and all `48` cells in `item 586` lie inside their rounding-feasible log-symmetry boxes.

### 6. `items 82, 83` — `PMC10442585` (`aoem-35-e26-s005.xls`, `s006.xls`; 2 `minor`) & `item 71` — `PMC10359642` (`aair-15-437-s004.xls`; 1 `note`)
- **`item 82` `R21C1` (`minor`):** Footnote `a` prints `n = 71` (table header total) instead of the `Others` count `n = 14`.
- **`item 83` `R7C1` (`minor`):** Footnote `a` prints `n = 29` (table header total) instead of the `Others` count `n = 2`.
- **`item 71` `R30C1` (`note`):** Abbreviation footnote defines `"IL-5, interleukin-8"` instead of interleukin-5.

## Limits

- Passing static consistency checks on the 14 unflagged workbooks (including the 476 CI cells in `PMC10243630` `s002`–`s004` and the 60 correlation checks in `PMC10359642` `s005`) verifies only internal aggregate consistency under the rules in `verify.py`, not raw source data, extraction fidelity, or unpublished analyses.
- `item 37` and `item 38` P-value comparisons test Student/Welch two-sample `t` duality within rounding boxes; non-parametric or covariate-adjusted tests can diverge without error.
- The 579 skipped entries (388 experimental/omics/MR, 137 vague caption, 17 risky/individual-data cues, 15 unclear topic, 12 `> 5 MB`, 10 no aggregate cue) remain unopened.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`601×5`, SHA-256 `027f7d1f5302`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`239/239` HTTP `200`)
- `triage.py` -> `status.csv` (`601×9`, `e66cd10e34cb`)
- `retrieve.py` -> `digests.csv` (`22×7`, `113276ba99c6`)
- `verify.py` -> `checks.csv` (`60×5`, `2efc714b4b60`), `flags.csv` (`27×6`, `25296e45465d`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
