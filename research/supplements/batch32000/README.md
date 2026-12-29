# `batch32000` Supplement Triage Review

Static offline triage of the **3** new table keys (`3` unique PMCIDs / `3` S3 prefixes) added in `../objects.csv` (`4,394` unique keys total minus the `4,391` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, `batch12000`, `batch14000`, `batch16000`, `batch18000`, `batch20000`, and `batch26000`). Check date: `2026-12-28`.

## Scope and Triage (`status.csv`, 3 rows)

- All **3/3** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Extension across all 3 keys: `.xlsx` (`0` macro-enabled extensions). None of the 3 workbooks was downloaded or opened.
- Local notice check (`research/notices/` and `../journal-links.csv`, by PMCID and PMID): `0` linked notices.

| Item | PMCID | DOI | File (`bytes`) | Study Topic | Triage Status | Reason |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `PMC10284065` | [10.1183/13993003.01667-2022](https://doi.org/10.1183/13993003.01667-2022) | `ERJ-01667-2022.Tables.xlsx` (`106,603`) | UK Biobank GWAS of chronic sputum production (fine-mapping, eQTL, PheWAS) | `skip_experimental_omics_or_mr` | `gwas_chronic_sputum_uk_biobank_genetics` |
| 2 | `PMC10578710` | [10.1097/MD.0000000000035281](https://doi.org/10.1097/MD.0000000000035281) | `medi-102-e35281-s001.xlsx` (`175,320`) | Systematic review and meta-analysis of 17 RCTs on acupoint catgut embedding in stable COPD | `skip_vague_caption` | `caption_empty_and_vague_original_data_statistics_cue` (empty XML `<media>` caption; body text says only *"For the original data statistics, please refer to S1"*) |
| 3 | `PMC10884267` | [10.1136/bmjgh-2023-013376](https://doi.org/10.1136/bmjgh-2023-013376) | `bmjgh-2023-013376supp003.xlsx` (`390,960`) | Multimorbidity prevalence estimation across 10 conditions in South Africa | `skip_vague_caption` | `caption_generic_and_unverified_all_data_code_workbook` (generic *"Supplementary data"* label; body text cites *"All data, STATA code and formulas used in bootstrapping"* alongside four sources with individual-level extracts) |

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 1 |
| `skip_vague_caption` | 2 |
| `selected_safe_aggregate` | 0 |
| **Total** | **3** |

## Retrieved Workbooks and Checks

- `digests.csv` (`0` data rows): `0` files selected or downloaded.
- `checks.csv` (`0` data rows): `0` comparisons.
- `flags.csv` (`0` data rows): `0` flags.

## Limits

- All 3 listed keys remain unopened under the conservative triage rules (`1` genetics/GWAS, `2` empty or generic/unverified workbook descriptions). This review records triage status only and makes no claim about the internal arithmetic or exact contents of the unopened files.
- `retrieve.py` enforces a `5,000,000`-byte compressed and uncompressed cap, a `200`-entry zip cap, allowed table extensions (`.xls`, `.xlsx`, `.csv`, `.tsv`), and `vbaproject` macro-entry rejection when any file is selected.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`3×5`)
- `context.py` -> `scratch/main_xml/*.xml`, `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`3/3` HTTP `200`)
- `triage.py` -> `status.csv` (`3×9`)
- `retrieve.py` -> `digests.csv` (`0×7`)
- `verify.py` -> `checks.csv` (`0×5`), `flags.csv` (`0×6`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py --check
python3 -B context.py
python3 -B triage.py
python3 -B retrieve.py
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
