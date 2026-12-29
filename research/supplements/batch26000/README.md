# `batch26000` Supplement Arithmetic Review

Static offline verification of the remaining **1** newly listed table key (`1` unique PMCID / `1` S3 prefix) from `../objects.csv` (`4,391` unique keys total minus the `4,390` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, `batch12000`, `batch14000`, `batch16000`, `batch18000`, and `batch20000`).

## Scope and Triage (`status.csv`, 1 row)

- **1/1** PMC OA S3 XML prefix (`PMC4942909.1`) returned HTTP `200` on `2026-12-28` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- `item 1`: `PMC4942909.1/12913_2016_1482_MOESM1_ESM.xlsx` (`21,347` B, `BMC Health Services Research`, 2016; *"The economic burden of asthma and chronic obstructive pulmonary disease and the impact of poor inhalation technique with commonly prescribed dry powder inhalers in three European countries"*; DOI: [10.1186/s12913-016-1482-7](https://doi.org/10.1186/s12913-016-1482-7); PMID `27406133`).
- XML caption (`caption_matched=yes`): *"Inputs used in the model for the analyses presented in this publication. (XLSX 20 kb)"*.
- Triage status: `selected_safe_aggregate` (`aggregate_health_economics_dpi_inputs`).

| Triage Status | Count |
| --- | ---: |
| `selected_safe_aggregate` | 1 |
| **Total** | **1** |

## Retrieved Workbook (`digests.csv`, 1/1 HTTP `200`, byte-verified, 21,347 B)

- `item 1` (`PMC4942909`, `12913_2016_1482_MOESM1_ESM.xlsx`, SHA-256 `e50881dd9e06`) passed the zip-entry cap (`15` `<= 200`), uncompressed-size cap (`75,759` B `<= 5,000,000` B), byte-length check (`21,347` B), SHA-256 verification, zero `<f>` formula-tag check across both sheets (`Model inputs` and `Sensitivity analysis inputs`), and zero `vbaproject` macro-entry check (`.bin` entries are `xl/printerSettings/printerSettings{1,2}.bin` only), and parsed cleanly via `../content/static_cells.py`.

## Check Summary (`checks.csv`: 8 rule rows, 342 comparisons; `flags.csv`: 0 flags)

| Rule | Comparisons | Flags | Result |
| --- | ---: | ---: | --- |
| `proportion_in_unit_interval` | 66 | 0 | All prevalence, FDC share, device share, dose strength, and poor-technique inputs (Sheet 1 `R7:R12`, `R21:R26`, `R65:R66`; Sheet 2 `R6:R7`, `R22:R23`) in `[0, 1]` |
| `relative_increase_non_negative` | 15 | 0 | All increased-risk inputs due to poor inhalation technique (Sheet 1 `R68:R72`) non-negative (may exceed `1`) |
| `non_negative_counts_and_costs` | 122 | 0 | All population, event rate, unit cost, lost-productivity, and CPI index inputs non-negative (CPI `> 0`) |
| `device_share_sum_le_one` | 3 | 0 | `BF Turbuhaler + FS Accuhaler`: Spain `0.7190`, Sweden `0.8977`, UK `0.5630` |
| `dose_strength_sum_eq_one` | 6 | 0 | 3-strength shares sum to `1.0000` (Sweden, UK), `0.9999` (Spain BF), `1.0001` (Spain FS) within `±0.001` |
| `sweden_cpi_inflation_consistency` | 4 | 0 | `R87:R90 C3` annual healthcare inflation rates match `R102:R106 C2` CPI ratios within `1e-9` |
| `sensitivity_bounds_order` | 54 | 0 | All Sheet 2 `(lower, upper)` pairs satisfy `0 <= lower <= upper` |
| `sensitivity_bounds_match_base` | 72 | 0 | Sheet 2 bounds match Sheet 1 base values exactly (`±10%` FDC proportions, `±20%` unscheduled costs and poor-technique proportions) within `1e-9` |

## Observations and Limits

- **Cross-indication input difference (unflagged, not a rule violation):** On `Model inputs`, Spain (`4.76` EUR) and Sweden (`1.07` EUR) list identical unit costs for courses of antimicrobials in asthma (`R53`) and COPD (`R57`), whereas the UK lists `25.65` EUR for asthma (`R53C4`, `25.6491`) versus `2.94` EUR for COPD (`R57C4`, `2.9436`), an `8.71×` ratio from unrounded workbook values. Both UK values propagate consistently (`±20%`) into `Sensitivity analysis inputs` (`R18C6:C7`, `R19C6:C7`). In the published article's Table 3, those two UK entries cite distinct drug/study sources: refs `79–80` (telithromycin / Ketek, BNF & Johnston et al. 2006) for asthma versus refs `84–85` (azithromycin, Albert et al. 2011 & BNF) for COPD.
- Passing static consistency checks verifies only internal arithmetic and boundary relationships inside the cached workbook; it does not verify external source costs, currency conversions, inflation series from third-party websites, or the unpublished calculation workbook producing the headline burden estimates.
- `Model inputs` `R60` and `R62` spell `"productiviy"` (minor label typo).

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`1×5`, SHA-256 `d7108c10590d`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`1/1` HTTP `200`, checked `2026-12-28`)
- `triage.py` -> `status.csv` (`1×9`, `75d2b6a03bb6`)
- `retrieve.py` -> `digests.csv` (`1×7`, `c7066afc9002`)
- `verify.py` -> `checks.csv` (`8×5`, `e42efaab05a9`), `flags.csv` (`0×6`, `42d15bfd5248`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py --check
python3 -B retrieve.py
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
