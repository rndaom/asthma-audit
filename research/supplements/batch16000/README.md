# `batch16000` Supplement Arithmetic Review

Static offline verification of the remaining **186** table keys (`81` unique PMCIDs across `82` unique S3 prefixes; `1` PMCID has two versions) from `../objects.csv` (`4,336` unique keys total minus the `4,150` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, `batch12000`, and `batch14000`).

## Scope and Triage (`status.csv`, 186 rows)

- All **82/82** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Triage is content- and safety-first (no arbitrary 150 KB cutoff), enforcing static reader limits (`<= 5,000,000` B compressed/uncompressed, `<= 200` zip entries, zero VBA/macros, zero formula evaluation, zero IPD/omics/vague captions).
- Extensions across 186 keys: `.xls` **89**, `.xlsx` **83**, `.csv` **14** (`0` macro-enabled extensions).

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 145 |
| `skip_risky_or_individual_data_cue` | 20 |
| `skip_vague_caption` | 10 |
| `selected_safe_aggregate` | 7 |
| `skip_no_aggregate_cue` | 3 |
| `skip_oversized` (`> 5,000,000` B static cap) | 1 |
| **Total** | **186** |

## Retrieved Workbooks (`digests.csv`, 7/7 HTTP `200`, byte-verified, 4,112,918 B)

All **7** selected strictly aggregate clinical/epidemiologic/evidence-synthesis workbooks (`6` unique PMCIDs) passed zip-entry, uncompressed-size, encryption, and macro guards and parsed cleanly via `../content/static_cells.py` and `../remainder/continued.py` (`0` parse limits; `0` parsed without comparisons).
- `item 20` (`PMC3128042`, `1471-2466-11-36-S10.XLS`, `3,983,872` B, `120` sheets) uses BIFF8 continued-SST strings parsed safely via `../remainder/continued.py`. It contains `0` `OBPROJ` (`0x00D3`) VBA pointers and no `_VBA_PROJECT_CUR` stream (`17` `CODENAME` `0x01BA` records only); `13,604` formula records are skipped safely without evaluation.
- `item 34` (`1` formula tag) and `item 161` (`80` formula tags) are parsed via `static_cells.modern()`, skipping all formula tags without evaluation. `items 129, 133, 146, 147` contain `0` formula tags.

## Check Summary (`checks.csv`: 16 rule rows, 44,870 comparisons; `flags.csv`: 5 flags)

Severity counts: **1** `high`, **4** `note`.

| Item | PMCID | File | Comparisons | Flags |
| ---: | --- | --- | ---: | ---: |
| 20 | `PMC3128042` | `1471-2466-11-36-S10.XLS` | 43,638 | 0 |
| 34 | `PMC3285155` | `pone.0031239.s001.xlsx` | 40 | 5 |
| 129 | `PMC4629286` | `12948_2015_29_MOESM2_ESM.xlsx` | 71 | 0 |
| 133 | `PMC4721864` | `pone.0147437.s001.xlsx` | 468 | 0 |
| 146 | `PMC4844149` | `pone.0153655.s003.xlsx` | 9 | 0 |
| 147 | `PMC4844149` | `pone.0153655.s004.xlsx` | 8 | 0 |
| 161 | `PMC4962351` | `12889_2016_3321_MOESM1_ESM.xlsx` | 636 | 0 |

## Verified Findings (5 flags in 1 file; no inference of intent)

All cell coordinates are true 1-based Excel coordinates (`R{row}C{col}`) from `static_cells.py`.

### 1. `PMC3285155` — `item 34` (`pone.0031239.s001.xlsx`; 1 `high`, 4 `note`)
- **`R12C18:C19` (`Wesley`, 1991, `high`):** Prints `Pneumonia cases_number = 62`, `No_examined for sequelae = 62`, and `Followup_loss_proportion = 0.43548387` (`27 / 62 = 0.4355`). The reported loss-to-follow-up proportion cannot be reconciled simultaneously with `62 / 62` examined for sequelae (`examined + lost` exceeds enrolled).
- **`R9C18:C19` (`Shaheen`), `R11C18:C19` (`Puchalski-Ritchie`), `R13C18:C19` (`Ceruti`, `note`):** Printed loss-to-follow-up proportions (`0.421`, `0.563`, `0.267`) are lower than `1 − No_examined / cases` (`0.474`, `0.642`, `0.400`), which can occur when a subset completed follow-up without undergoing the sequelae examination.
- **`R6C28` (`note`):** Quality-rating legend overlaps at `4–4.5` stars (`"Moderate quality = 3.5-4.5 stars, High quality = 4-5 stars"`). Both `4.5`-star studies (`Barker`, `Sly`) are labeled `High` and the `4.0`-star study (`Johnston`) is labeled `Moderate`.

## Limits

- Passing static consistency checks on the 6 unflagged workbooks — including the `14,546` `FixedRR`/`RandomRR` triples and `7,273` `Het df` / `NS` checks across `117` meta-analysis sheets in `PMC3128042`, `234` GMC triples in `PMC4721864`, and `318` OR triples in `PMC4962351` — verifies only internal aggregate consistency under the rules in `verify.py`, not raw source data, extraction fidelity, or unpublished analyses.
- `item 161` compares printed `P` values against symmetric log-scale Wald `P` values within 2-decimal rounding boxes; exact or likelihood-ratio `P` values can differ modestly near boundaries.
- Skipped formula cells in `items 20, 34, 161` were not evaluated.
- The 179 skipped entries (145 experimental/omics/MR, 20 risky/individual-data cues, 10 vague caption, 3 no aggregate cue, 1 `> 5 MB`) remain unopened.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`186×5`, SHA-256 `f45f59180275`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`82/82` HTTP `200`)
- `triage.py` -> `status.csv` (`186×9`, `77a02a3a41a0`)
- `retrieve.py` -> `digests.csv` (`7×7`, `0b7102b8e7f8`)
- `verify.py` -> `checks.csv` (`16×5`, `1d5ca5777bdc`), `flags.csv` (`5×6`, `509e74186145`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py --check
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
