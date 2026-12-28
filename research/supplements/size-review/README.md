# Review of 426 `skip_oversized` Supplement Entries

Offline adjudication of all **426** entries marked `triage_status == "skip_oversized"` (>150,000 B) across `../batch4000/status.csv` (**170**), `../batch6000/status.csv` (**136**), and `../batch8000/status.csv` (**120**), followed by safe retrieval and static arithmetic verification of the **7** positively identified aggregate/study-level/app-level workbooks.

## Adjudication Summary (`adjudication_426.csv`)

All **426/426** entries matched cached `xml_meta` JSON records in `../batch{4000,6000,8000}/scratch/xml_meta/` (zero XML downloads). Extensions are `.xlsx` (**335**), `.xls` (**50**), and `.csv` (**41**); zero `.xlsm` files.

| Category | Count | Action |
| --- | ---: | --- |
| `experimental_omics_genetic_or_mechanistic` | 386 | Skipped unopened |
| `ambiguous_or_vague_caption` | 20 | Skipped unopened |
| `individual_patient_or_risky` | 13 | Skipped unopened |
| `size_only_eligible_within_static_limits` | 7 | Fetched from PMC OA S3 (`1.25 s` delay), guard-checked, parsed statically |
| `size_only_eligible_exceeds_static_limits` | 0 | — |
| `unsupported_or_macro_format` | 0 | — |
| **Total** | **426** | |

Note: `batch8000` item `349` (`PMC5159977`, `12931_2016_482_MOESM1_ESM.xlsx`) is classified under `experimental_omics_genetic_or_mechanistic` because its caption includes `"Table S4. IL-13 in vitro stimulation (IVS) signature"` alongside clinical cluster tables and embedded figures.

## Retrieved Eligible Workbooks (`digests.csv`, 7/7 HTTP `200`, byte-verified)

Every `.xlsx` satisfied `../content/static_cells.py` limits (`<= 200` zip entries, `<= 5,000,000` B uncompressed, zero VBA/macro entries; `.bin` entries are `xl/printerSettings/printerSettings*.bin` only). Legacy `.xls` `batch4000` item `465` uses BIFF8 continued shared strings and parsed safely via `../remainder/continued.py` (`8,365` unique strings `<= 50,000`, `encrypted=False`, `38` formula records skipped without evaluation).

| Batch | Item | PMCID | File | Bytes | SHA-256 | Parser | Sheets |
| --- | ---: | --- | --- | ---: | --- | --- | ---: |
| `batch4000` | 162 | `PMC10809163` | `mhealth_v12i1e47295_app3.xlsx` | 271,700 | `6e8bd154c5cb` | `static_cells.modern` | 19 |
| `batch4000` | 465 | `PMC12133172` | `pone.0325150.s002.xls` | 3,969,536 | `6879d611215b` | `remainder.continued` | 4 |
| `batch6000` | 367 | `PMC8662898` | `40101_2021_273_MOESM4_ESM.xlsx` | 181,072 | `6ad3e6ee9491` | `static_cells.modern` | 1 |
| `batch6000` | 433 | `PMC9079688` | `mmc2.xlsx` | 498,094 | `8fbb3ce70566` | `static_cells.modern` | 1 |
| `batch8000` | 240 | `PMC3508803` | `1745-6673-7-19-S3.xlsx` | 292,077 | `5d231b4d652d` | `static_cells.modern` | 1 |
| `batch8000` | 300 | `PMC4391129` | `12916_2015_303_MOESM2_ESM.xlsx` | 729,430 | `3786b404bbd1` | `static_cells.modern` | 7 |
| `batch8000` | 310 | `PMC4575194` | `pone.0138146.s003.xls` | 185,344 | `54d2307bc63e` | `static_cells.legacy` | 6 |

## Check Summary (`checks.csv` = 115 rows; `flags.csv` = 55 rows)

- `pass`: **57** | `info`: **3** | `flag`: **55** (`high`: **7**, `moderate`: **38**, `minor`: **10**).
- Flagged findings describe static cell anomalies observable in the cached workbooks; none imply intent.

### 1. `batch4000` item `465` — `PMC12133172` (`pone.0325150.s002.xls`; 6 flags: 4 `high`, 1 `moderate`, 1 `minor`)
- Cohort meta-analysis of asthma status and suicidal behavior (`Sheet 1`: 721 records; `Sheet 2`: 10 excluded docs; `Sheet 3`: 12 extracted studies; `Sheet 4`: Stata `metan` input).
- **`Sheet 3 N11:P11` & `Sheet 4 F8:H8` (`Hoffman 2022`, `Suicide ideation, Current asthma`, 2 `high`):** Printed `OR = 1.28`, `95% CI [0.99, 1.26]` (`OR > Up-CI` by `+0.02`; symmetric upper CI for `1.28` and `0.99` is `~1.66`). DL random-effects sensitivity across `Sheet 4 F6:H14` (`info`): `1.615 [1.385, 1.884]` (`tau²=0.028`) with printed `[0.99, 1.26]` vs `1.677 [1.399, 2.011]` (`tau²=0.042`) with symmetric `[0.99, 1.66]`.
- **`Sheet 3 N22:P22` & `Sheet 4 F25:H25` (`Singhal 2014`, `Suicide mortality, Asthma history`, 2 `high`):** Printed `OR = 1.85`, `95% CI [1.85, 1.90]` (`Low-CI == OR`; symmetric lower CI is `~1.80`). Narrowed SE shifts inverse-variance weight `5,256.6 → 21,606.4` (`4.1×`), though DL random-effects pooled OR across `Sheet 4 F19:H28` (`info`) shifts only `1.432 [1.124, 1.826] → 1.433 [1.123, 1.827]` due to `tau²=0.101`.
- **`Sheet 3 N4:P4` (`Kim 2024`, `Non-obese`, `moderate`):** Printed `1.37 [1.27, 1.64]` (`dl=0.0758`, `du=0.1799`, `2.37×` log-CI asymmetry; not in `Sheet 4`).
- **`Sheet 3 A2:A28` (`minor`):** Study numbering skips ID `5` (`1–4, 6–13`; total 12 studies matches the abstract). Note `Sheet 4` also pools multiple correlated outcomes from the same cohorts (`Hoffman`, `Goodwin`, `Crawford`).

### 2. `batch8000` item `310` — `PMC4575194` (`pone.0138146.s003.xls`; 48 flags: 3 `high`, 37 `moderate`, 8 `minor`)
- Across **1,610** numeric `OR/RR + 95% CI` entries in 6 pollutant sheets (`CO, NO2, O3, PM2.5, PM10, SO2`):
  - **3 `high` non-rounding boundary equalities (`span > 0.003`):**
    - `NO2 R23C21:C23` (`children`, `Lavigne E 2010`): `1.055 [0.945, 1.055]` (`span=0.110`).
    - `PM2.5 R16C21:C23` (`children`, `Yamazaki S (CC) 2009`): `1.0 [1.0, 1.05]` (`span=0.050`).
    - `PM2.5 R10C27:C29` (`cold season`, `Yamazaki S (CC) 2009`): `1.0 [1.0, 1.05]` (`span=0.050`).
  - **37 `moderate` extreme log-CI asymmetries (`ratio >= 5.0×` and `max(|log|) >= 0.02`):** led by `CO R40C22:C24` (`Cassino C 1999`, `1.0 [0.998, 2.523]`, `462.3×`), `SO2 R63` (`Lavigne E`, `1.277 [0.911, 1.289]`, `36.1×`), `SO2 R12` (`Ito K`, `1.058 [1.005, 1.06]`, `27.2×`), `O3` `Wong TW` (`1.031 [1.017, 1.46]`, `25.4×`, 3 blocks), `O3` `Yamazaki S` (`1.009 [1.005, 1.11]`, `24.0×`, 3 blocks), and `CO` `Lin M (FL)` (`1.16 [0.872, 1.176]`, `20.8×`, 4 blocks). Primary-study PDFs are not cached.
  - **8 `minor` 3-decimal rounding boundary equalities (`span <= 0.003`):** `O3` `Ito K` (`0.999 [0.999, 0.999]`), `O3` `Amancio CT` (`1.0 [1.0, 1.001]`, 3 blocks), `PM10` `Chakraborty P` (`1.0 [1.0, 1.003]`, 4 blocks).

### 3. `batch6000` item `433` — `PMC9079688` (`mmc2.xlsx`; 1 `minor` flag)
- `3,960` city-age-sex strata (`330` unique `(Province, City)` pairs; 6 English city names repeat across distinct provinces: `Taizhou`, `Yichun`, `Fuzhou`, `Suzhou`, `Yulin`, `Yanan`). All `3,960` `Outdoor + Cooking + Smoking == Total` sums (tol `±1.6`) and `IT1 <= IT2 <= IT3 <= AQG` ordering checks pass.
- **`F3:O3962` (`minor`):** `66 / 39,600` cells print `1 (0, 0)` (first example `R87`, Langfang, Hebei, col `L`), consistent with a right-skewed Monte Carlo draw distribution whose rounded mean is `1` while the 97.5th percentile rounds to `0` (raw draws not cached).

### 4. Unflagged eligible workbooks (structural checks only)
- `batch4000` `162` (`PMC10809163`, app screening): BR and DZ screening sheet counts match (`422` rows each); Final vs Assigned app review counts match (`71` rows each).
- `batch6000` `367` (`PMC8662898`, SR risk factors): `289` sequential study IDs (`1..289`, 0 missing, 0 duplicates, years `1993–2021`), matching caption `"289 studies"`.
- `batch8000` `240` (`PMC3508803`, occupational asthma Table E): `1,042/1,042` `n/n` fractions satisfy `0 <= n <= N` and `N > 0`.
- `batch8000` `300` (`PMC4391129`, asthma apps AF7–12): all 6 catalog sheets contain non-empty app entries (`84, 96, 48, 42, 36, 63` rows, excluding the trailing `"Generated automatically..."` footer row).

## Coverage Limits

- Adjudication of the 419 skipped entries relies on cached `xml_meta` titles/captions only; no skipped workbook was downloaded or opened.
- Checks on the 7 retrieved workbooks cover static literal values only (no formula evaluation, no primary-study PDF verification, no Monte Carlo raw draws, no patient-level data).
- Passing structural checks on `162`, `367`, `240`, and `300` does not verify primary-source fidelity of individual extracted study ratings or text fields.

## Files and Reproduction

- `adjudicate.py` -> `adjudication_426.csv` (`426×13`, SHA-256 `fe021bd76f88`)
- `retrieve_and_verify.py` -> `digests.csv` (`7×14`, `61bd7502a703`), `checks.csv` (`115×12`, `3ea4a30c8c88`), `flags.csv` (`55×12`, `2133a8170179`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B adjudicate.py --out "$(mktemp -d)"
python3 -B retrieve_and_verify.py --verify-only --out "$(mktemp -d)"
```
