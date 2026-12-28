# `batch18000` Supplement Triage Review

Static offline triage of the remaining **12** table keys (`2` unique PMCIDs / `2` S3 prefixes) from `../objects.csv` (`4,348` unique keys total minus the `4,336` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, `batch12000`, `batch14000`, and `batch16000`).

## Scope and Triage (`status.csv`, 12 rows)

- Both **2/2** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- All 12 keys are `.xlsx` files (`0` macro-enabled extensions). None carry matched supplement captions in the PMC XML.

| PMCID | Items | Study Topic | Triage Status | Notes |
| --- | --- | --- | --- | --- |
| `PMC11272359` | `1–8` | Mediated Mendelian randomization (731 immune cells, 1,400 plasma metabolites, GWAS meta-analysis, childhood asthma) | `skip_experimental_omics_or_mr` (8) | `219 B`–`2,092,477 B`; MR/omics study, empty XML captions |
| `PMC11347251` | `9–12` | Single-cell RNA-seq of RSV-infected primary bronchial epithelial cells (`n = 8` asthma vs `n = 8` healthy) | `skip_experimental_omics_or_mr` (4) | `288,310 B`–`7,960,864 B`; `items 9` (`7.96 MB`) and `11` (`7.70 MB`) also exceed the `5,000,000 B` static reader limit |

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 12 |
| `selected_safe_aggregate` | 0 |
| **Total** | **12** |

## Retrieved Workbooks and Checks

- `digests.csv` (`0` data rows, header matches `../batch16000/digests.csv`): `0` files selected or downloaded.
- `checks.csv` (`0` data rows, header matches `../batch16000/checks.csv`): `0` comparisons.
- `flags.csv` (`0` data rows, header matches `../batch16000/flags.csv`): `0` flags.

## Limits

- All 12 listed keys remain unopened under the conservative experimental/omics/MR content triage rule; this review records triage status only and makes no claim about the internal arithmetic of those unopened files.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`12×5`, SHA-256 `2d54999de1f8`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`2/2` HTTP `200`)
- `triage.py` -> `status.csv` (`12×9`, `2f618d05ca10`)
- `retrieve.py` -> `digests.csv` (`0×7`, `c67e8c8a73be`)
- `verify.py` -> `checks.csv` (`0×5`, `f94d45daabc6`), `flags.csv` (`0×6`, `42d15bfd5248`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py --check
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
