# `batch14000` Supplement Arithmetic Review

Static offline verification of the remaining **539** table keys (`208` unique PMCIDs across `211` unique S3 prefixes; `3` PMCIDs have two versions) from `../objects.csv` (`4,150` unique keys total minus the `3,611` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, and `batch12000`).

## Scope and Triage (`status.csv`, 539 rows)

- All **211/211** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Triage is content- and safety-first (no arbitrary 150 KB cutoff), enforcing static reader limits (`<= 5,000,000` B compressed/uncompressed, `<= 200` zip entries, zero VBA/macros, zero formula evaluation, zero IPD/omics/vague captions).
- Extensions across 539 keys: `.xlsx` **409**, `.xls` **105**, `.csv` **25** (`0` macro-enabled extensions).

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 301 |
| `skip_vague_caption` | 112 |
| `skip_topic_unclear` | 48 |
| `skip_risky_or_individual_data_cue` | 41 |
| `selected_safe_aggregate` | 27 |
| `skip_no_aggregate_cue` | 8 |
| `skip_oversized` (`> 5,000,000` B static cap) | 2 |
| **Total** | **539** |

## Retrieved Workbooks (`digests.csv`, 27/27 HTTP `200`, byte-verified, 804,705 B)

All **27** selected strictly aggregate clinical/epidemiologic workbooks (`9` unique PMCIDs) passed zip-entry, uncompressed-size, encryption, and macro guards (`1` worksheet per file) and parsed cleanly via `../content/static_cells.py` (`0` parse limits; `0` parsed without comparisons). Three `.xlsx` files (`items 378, 380, 381`) contain formula cells (`100`, `12`, `30` `<f>` tags respectively), which `static_cells.modern()` safely skips without evaluation; all 23 `.xls` files and `item 379` contain `0` formula records.

## Check Summary (`checks.csv`: 46 rule rows, 1,438 comparisons; `flags.csv`: 37 flags)

Severity counts: **29** `high`, **5** `moderate`, **3** `minor`.

| Item | PMCID | File | Comparisons | Flags |
| ---: | --- | --- | ---: | ---: |
| 131 | `PMC6082813` | `aair-10-478-s001.xls` | 14 | 0 |
| 132 | `PMC6082813` | `aair-10-478-s002.xls` | 4 | 0 |
| 271 | `PMC6761072` | `aair-11-871-s001.xls` | 9 | 0 |
| 272 | `PMC6761072` | `aair-11-871-s002.xls` | 9 | 1 |
| 273 | `PMC6761072` | `aair-11-871-s003.xls` | 18 | 0 |
| 274 | `PMC6761072` | `aair-11-871-s004.xls` | 14 | 1 |
| 298 | `PMC6875475` | `aair-12-72-s001.xls` | 30 | 0 |
| 299 | `PMC6875475` | `aair-12-72-s002.xls` | 28 | 0 |
| 300 | `PMC6875475` | `aair-12-72-s003.xls` | 24 | 0 |
| 378 | `PMC7423095` | `pone.0237186.s001.xlsx` | 51 | 1 |
| 379 | `PMC7423095` | `pone.0237186.s002.xlsx` | 10 | 0 |
| 380 | `PMC7423095` | `pone.0237186.s003.xlsx` | 12 | 0 |
| 381 | `PMC7423095` | `pone.0237186.s004.xlsx` | 60 | 1 |
| 407 | `PMC7492512` | `aair-12-964-s001.xls` | 5 | 0 |
| 408 | `PMC7492512` | `aair-12-964-s002.xls` | 72 | 1 |
| 409 | `PMC7492512` | `aair-12-964-s003.xls` | 23 | 1 |
| 410 | `PMC7492512` | `aair-12-964-s004.xls` | 41 | 0 |
| 411 | `PMC7492512` | `aair-12-964-s005.xls` | 40 | 1 |
| 412 | `PMC7492512` | `aair-12-964-s006.xls` | 7 | 7 |
| 464 | `PMC7783204` | `aoem-32-e38-s005.xls` | 140 | 6 |
| 465 | `PMC7783204` | `aoem-32-e38-s006.xls` | 162 | 2 |
| 466 | `PMC7783204` | `aoem-32-e38-s007.xls` | 345 | 8 |
| 467 | `PMC7783204` | `aoem-32-e38-s008.xls` | 240 | 1 |
| 475 | `PMC7840864` | `aair-13-229-s001.xls` | 32 | 1 |
| 476 | `PMC7840874` | `aair-13-271-s001.xls` | 26 | 5 |
| 477 | `PMC7840878` | `aair-13-339-s001.xls` | 16 | 0 |
| 478 | `PMC7840878` | `aair-13-339-s002.xls` | 6 | 0 |

## Verified Findings (37 flags across 14 files; no inference of intent)

All cell coordinates are true 1-based Excel coordinates (`R{row}C{col}`) from `static_cells.py`.

### 1. `PMC7783204` — `items 464, 465, 466, 467` (`aoem-32-e38-s005..s008.xls`; 14 `high`, 3 `moderate`)
- **`item 464` (`s005.xls`, `R10C6`–`R15C6`, 6 `high`):** All 6 `Allergic rhinitis` rates per 100 population in `Hoecheon 4-dong`, `Byeollae-dong`, and `Myeongji-dong` match the computed rates of `R11, R12, R13, R14, R15, R19` shifted up by one data row (`R10C6`: `22.3` vs `16.39`; `R11C6`: `17.4` vs `22.27`; `R12C6`: `20.0` vs `17.41`; `R13C6`: `26.1` vs `20.01`; `R14C6`: `34.6` vs `26.15`; `R15C6`: `14.4` vs `34.62`, matching `Jayang 1-dong` `R19` `3,445 / 23,911 = 14.41`). All row sums (`C4 + C5 + C6 == C7`) pass.
- **`item 467` (`s008.xls`, `R12C6`, `high`):** `Byeollae-dong`, `Age`, `Allergic rhinitis` prints `0.972 (0.972–10.972)` (consistent with a stray `1` in `10.972` for `0.972`).
- **`item 466` (`s007.xls`, 6 `high`, 2 `moderate`):**
  - Inverted CI bounds (`high`): `R9C3` `1.125 (1.165–1.087)`, `R16C3` `1.068 (1.235–0.924)`, and `R17C3` `1.010 (1.502–1.056)` (also excludes point estimate `1.010`).
  - Apparent point-estimate swap (`Sema-dong Total`): `R17C3` `1.010` matches `R17C4`'s CI geometric center (`sqrt(0.708 × 1.440) = 1.010`), while `R17C4` `1.258` matches `R17C3`'s CI center (`sqrt(1.056 × 1.502) = 1.259`).
  - Apparent point-estimate swap (`Sutaek 3-dong Atopic dermatitis`, `moderate`): `R16C9` `0.981 (0.473–2.192)` (`geom = 1.018`) vs `R16C11` `1.016 (0.725–1.328)` (`geom = 0.981`).
  - Copied CI / asymmetry (`high`): `R5C9` `1.332 (0.561–1.602)` duplicates `R5C11`'s CI (`0.947 (0.561–1.602)`); `R19C8` `1.056 (0.639–2.527)` (`geom = 1.271`).
  - Note: `R7` (`Pungsan-dong`) sparse-count quasi-Poisson profile-likelihood CIs are excluded from the symmetric log-CI check.
- **`item 465` (`s006.xls`, 1 `high`, 1 `moderate`):** `R9C9` (`high`) prints `1.239 (1.018–1.307)` (`geom = 1.153`, `|ln(est²/(lo·hi))| = 0.144`); `R9C18` (`moderate`) prints `1.151 (0.872–1.471)` (`geom = 1.133`, `0.032`, compatible with a mild profile-likelihood CI asymmetry).

### 2. `PMC7492512` — `items 408, 409, 411, 412` (`aair-12-964-s002, s003, s005, s006.xls`; 9 `high`, 1 `moderate`)
- **`item 412` (`s006.xls`, 7 `high`):** Labeled `KNHANES 2010–2012` current cough prevalence, yet all 6 data cells (`R3C2:R5C3`) are exact copies of `item 407` (`S1`, `2010–2016`) rows `R3`, `R4`, and `R6` (omitting `R5` phlegm-only `6.35% ± 0.23%`), summing to `93.66%` instead of `100%`.
- **`item 411` (`s005.xls`, `R5:R7C4`, `high`):** `Men 40–64`, `Mobility`, `No chronic cough` prints `92.91`, `16.98`, `0.11` (sum `110.00%`; `R6C4 = 6.98` gives `100.00%`).
- **`item 408` (`s002.xls`, `R8C5`, `high`):** `Current smoking`, `Elderly women without chronic cough` prints `2.77 ± 3.65` (SE `3.65` exceeds the percentage `2.77` and adjacent SEs `0.44`, `0.57`).
- **`item 409` (`s003.xls`, `R3C3`, `moderate`):** `Age (yr)` prints `−0.006 (−0.006 to −0.007)` (inverted CI bounds).

### 3. `PMC7840874` — `item 476` (`aair-13-271-s001.xls`; 3 `high`, 2 `minor`)
- **`R5C4` (`Confirmed PID`, `Mild persistent`, `n = 22`, `high`):** Printed `6 (20.0)` vs `6 / 22 = 27.27%` (`−7.27` pp; column sums to `92.7%` instead of `100.0%`).
- **`R5C3`, `R6C3`, `R7C3` (`Suspected PID`, header `n = 16`, 1 `minor`, 2 `high`):** Printed `2 (11.8)`, `10 (58.8)`, `4 (23.5)` match denominator `17` (`11.76%`, `58.82%`, `23.53%`), whereas `Asthma control status` (`R9`–`R11`) uses `n = 16` (`12.5%`, `62.5%`, `25.0%`).
- **`R4C5` (`All`, `n = 38`, `minor`):** Printed `2 (5.2)` vs `2 / 38 = 5.26%` (`−0.06` pp rounding truncation).

### 4. `PMC7423095` — `items 378, 381` (`pone.0237186.s001.xlsx`, `s004.xlsx`; 2 `high`)
- **`item 378` (`s001.xlsx`, `R16:R25`, `high`):** The patient block labeled `n = 589` duplicates `140/140` literal non-formula cells from the prescription block `R3:R12` labeled `n = 4,386`.
- **`item 381` (`s004.xlsx`, `R15C4:C7`, `high`):** `Anxiety/Depression` (`MAI`) prints `OR = 1.31 (0.79–2.17)`, `P = 0.006`. The CI crosses `1.0`; Wald `P` from the printed CI is `0.2949`.

### 5. `PMC6761072` — `items 272, 274` (`aair-11-871-s002.xls`, `s004.xls`; 1 `high`, 1 `moderate`) & `PMC7840864` — `item 475` (`aair-13-229-s001.xls`; 1 `minor`)
- **`item 274` (`s004.xls`, `R5C5`, `high`):** `Former smokers`, `All`, `Age` prints `46.1 ± 4.0` (SD `4.0` vs `CRS` `44.3 ± 14.4` and other smoking strata `11.2–12.9`; consistent with a dropped leading `1` from `14.0`).
- **`item 272` (`s002.xls`, `R4C4`, `moderate`):** `Healthy volunteers`, `Female` (`n = 68`) prints `32 (49.2)` vs `32 / 68 = 47.06%` (`+2.14` pp; matches `32 / 65 = 49.23%`). `R8C4` (`29 (80.6)`) matches `29 / 36 = 80.56%` (`68 − 32 = 36` males).
- **`item 475` (`s001.xls`, `R34C1`, `minor`):** Phenotype code `S` appears in 6 rows (`R24`–`R27`, `R32`–`R33`) but is omitted from the legend (`"B, blended reaction; R, respiratory; C, cutaneous."`).

## Limits

- Passing static consistency checks on the 13 unflagged workbooks verifies only internal aggregate consistency under the rules in `verify.py`, not raw source data, extraction fidelity, or unpublished analyses.
- `item 381` compares printed `P` values against symmetric log-scale Wald `P` values; likelihood-ratio or exact regression `P` values can differ modestly near boundaries.
- Skipped formula cells in `items 378, 380, 381` were not evaluated.
- The 512 skipped entries (301 experimental/omics/MR, 112 vague caption, 48 unclear topic, 41 risky/individual-data cues, 8 no aggregate cue, 2 `> 5 MB`) remain unopened.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`539×5`, SHA-256 `7264273ef97e`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`211/211` HTTP `200`)
- `triage.py` -> `status.csv` (`539×9`, `478eec670614`)
- `retrieve.py` -> `digests.csv` (`27×7`, `60946330649a`)
- `verify.py` -> `checks.csv` (`46×5`, `0fd13c8fc8b4`), `flags.csv` (`37×6`, `c799b5157c3a`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
