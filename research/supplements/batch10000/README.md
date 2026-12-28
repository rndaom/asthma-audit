# `batch10000` Supplement Arithmetic Review

Static offline verification of the final **675** table keys (`268` unique PMCIDs / S3 prefixes) from `../objects.csv` (`3,010` total minus `100` `content`, `490` `content-next`, `642` `batch4000`, `560` `batch6000`, and `543` `batch8000`).

## Scope and Triage (`status.csv`, 675 rows)

- All **268/268** PMC OA S3 `.1` XMLs returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Triage is content- and safety-first (no arbitrary 150 KB cutoff), while strictly enforcing existing static reader limits (`<= 5,000,000` B compressed/uncompressed, `<= 200` zip entries, zero VBA/macros, zero formula evaluation, zero IPD/omics/vague captions).
- Extensions across 675 keys: `.xlsx` **609**, `.xls` **35**, `.csv` **31** (`0` macro-enabled extensions).

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 463 |
| `skip_vague_caption` | 151 |
| `skip_risky_or_individual_data_cue` | 33 |
| `selected_safe_aggregate` | 13 |
| `skip_topic_unclear` | 9 |
| `skip_oversized` (`> 5,000,000` B static cap) | 4 |
| `skip_no_aggregate_cue` | 2 |
| **Total** | **675** |

## Retrieved Workbooks (`digests.csv`, 13/13 HTTP `200`, byte-verified, 302,057 B)

All **13** selected strictly aggregate clinical/epidemiologic/meta-analysis workbooks (`7` unique PMCIDs) passed zip-entry, uncompressed-size, and macro guards and parsed cleanly via `../content/static_cells.py` (`0` parse limits; `0` parsed without comparisons).

## Check Summary (`checks.csv`: 31 rule rows, 881 comparisons; `flags.csv`: 8 flags)

| Item | PMCID | File | Comparisons | Flags |
| ---: | --- | --- | ---: | ---: |
| 126 | `PMC11338893` | `Table_1.XLSX` (dupilumab, 113 safety MAs) | 339 | 0 |
| 127 | `PMC11338893` | `Table_2.XLSX` (omalizumab, 61 safety MAs) | 183 | 0 |
| 201 | `PMC11450442` | `aair-16-490-s001.xls` | 27 | 0 |
| 202 | `PMC11450442` | `aair-16-490-s002.xls` | 148 | 5 |
| 203 | `PMC11450442` | `aair-16-490-s003.xls` | 8 | 0 |
| 204 | `PMC11450442` | `aair-16-490-s004.xls` | 12 | 0 |
| 353 | `PMC11982636` | `aair-17-271-s001.xls` | 15 | 3 |
| 395 | `PMC12063902` | `pone.0323187.s002.xlsx` | 49 | 0 |
| 397 | `PMC12063902` | `pone.0323187.s004.xlsx` | 8 | 0 |
| 398 | `PMC12063902` | `pone.0323187.s005.xlsx` | 6 | 0 |
| 472 | `PMC12511792` | `aair-17-578-s001.xls` | 32 | 0 |
| 525 | `PMC12683753` | `aair-17-754-s001.xls` | 18 | 0 |
| 601 | `PMC13023022` | `JMV-98-e70879-s001.xlsx` | 36 | 0 |

## Verified Findings (8 flags across 2 files; no inference of intent)

### 1. `item 202` — `PMC11450442` (`aair-16-490-s002.xls`; 3 `high`, 2 `moderate`)
- **`R22C3` (`Polymyositis/dermatomyositis`, exposed, `high`):** Printed `40/49.1 (0.29)`; computed `40 / 49.1 = 0.815` (`diff = −0.525`). The printed `0.29` matches the adjacent unexposed rate (`14 / 49.2 = 0.285`).
- **`R22C4` (`Polymyositis/dermatomyositis`, unexposed, `high`):** Printed `14/49.2 (0.75)`; computed `14 / 49.2 = 0.285` (`diff = +0.465`). The printed `0.75` matches the unexposed SLE cell directly above (`R21C4`: `37 / 49.1 = 0.75`).
- **`R53C3` (`IgA nephropathy`, exposed, `high`):** Printed `443/48.7 (9.82)`; computed `443 / 48.7 = 9.097` (`diff = +0.723`).
- **`R24C5` (`Sjögren's syndrome`, `moderate`):** Printed `aHR = 1.668 (0.982–2.333)` (`dl = 0.5298`, `du = 0.3355`, `1.58×` log-CI asymmetry; symmetric upper bound `= 2.833`). Cox CIs may differ mildly from symmetric Wald intervals when events are sparse (`39` vs `23`).
- **`R11C5` (`Juvenile idiopathic arthritis`, `moderate`):** Printed `aHR = 1.235 (1.084–1.452)` (`dl = 0.1304`, `du = 0.1619`, `1.24×` log-CI asymmetry; symmetric upper bound `= 1.407`).

### 2. `item 353` — `PMC11982636` (`aair-17-271-s001.xls`; 1 `high`, 2 `minor`)
- **`R7C3` (`Leukotriene antagonist`, `Cluster or rush`, `n = 48`, `high`):** Printed `10 (10.8)*`; computed `10 / 48 = 20.83%` (`diff = −10.03` pp), consistent with a digit typo (`10.8` vs `20.8`).
- **`R5C4` (`H1 antihistamine`, `SLIT`, header `n = 74`, `minor`) & `R9C4` (`None`, `SLIT`, header `n = 74`, `minor`):** Printed `28 (38.4)` vs `28 / 74 = 37.84%` (`+0.56` pp) and `45 (61.6)` vs `45 / 74 = 60.81%` (`+0.79` pp). All 5 `SLIT` rows match denominator `73` (`28/73 = 38.36%`, `45/73 = 61.64%`, `2/73 = 2.74%`, `1/73 = 1.37%`, `0/73 = 0%`), consistent with 1 missing response undisclosed in the column header (`n = 74`) or footnote.

## Limits

- Passing static consistency checks on the 11 unflagged workbooks (including the 174 dupilumab/omalizumab summary rows in `PMC11338893`) verifies only internal aggregate consistency under the rules in `verify.py`, not raw trial data, extraction fidelity, or unpublished analyses.
- Wald P-value checks distinguish approximate Wald duality from exact, Mantel-Haenszel, or likelihood-ratio P-values.
- The 662 skipped entries (463 experimental/omics/MR, 151 vague caption, 33 dataset/IPD cues, 9 unclear topic, 4 `> 5 MB`, 2 no aggregate cue) remain unopened.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`675×5`, SHA-256 `907aa8d44fac`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`268/268` HTTP `200`)
- `triage.py` -> `status.csv` (`675×9`, `cdd4ce93684c`)
- `retrieve.py` -> `digests.csv` (`13×7`, `5a90a9ecd56f`)
- `verify.py` -> `checks.csv` (`31×5`, `403fa0572188`), `flags.csv` (`8×6`, `6cd8e36c0402`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
