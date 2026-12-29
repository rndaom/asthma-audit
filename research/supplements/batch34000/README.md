# `batch34000` Supplement Triage Review

Static offline triage of the **3** new table keys (`2` unique PMCIDs / `2` S3 prefixes) added in `../objects.csv` (`4,397` unique keys total minus the `4,394` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, `batch12000`, `batch14000`, `batch16000`, `batch18000`, `batch20000`, `batch26000`, and `batch32000`). Check date: `2026-12-28`.

## Scope and Triage (`status.csv`, 3 rows)

- Both **2/2** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Extension across all 3 keys: `.xlsx` (`0` macro-enabled extensions). None of the 3 workbooks was downloaded or opened.
- Local notice check (`research/notices/` and `../journal-links.csv`, by PMCID and PMID): `0` linked notices.

| Item | PMCID | DOI | File (`bytes`) | Study Topic | Triage Status | Reason |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `PMC10176352` | [10.1136/thoraxjnl-2021-217993](https://doi.org/10.1136/thoraxjnl-2021-217993) | `thoraxjnl-2021-217993supp003.xlsx` (`88,230`) | Mendelian randomisation of eosinophils and blood cell types vs lung function and disease (UK Biobank/INTERVAL/SpiroMeta GWAS) | `skip_experimental_omics_or_mr` | `mr_eosinophils_uk_biobank_gwas_generic_supp` (generic *"Supplementary data"* XML label; body references online supplemental tables 1–9 including ICD-10 codes, SNP harmonisation, MR models, and SNP lists without unambiguously identifying `supp003`) |
| 2 | `PMC9724796` | [10.1183/16000617.0038-2022](https://doi.org/10.1183/16000617.0038-2022) | `ERR-0038-2022.SUPPLEMENT1.xlsx` (`25,245`) | Narrative review of metabolomics, air pollution exposure, and lung function (26 studies) | `skip_experimental_omics_or_mr` | `metabolomics_review_study_table_s1_air_pollution` (Table S1: study-specific descriptions of identified metabolites and metabolic pathways for air pollution metabolomics studies) |
| 3 | `PMC9724796` | [10.1183/16000617.0038-2022](https://doi.org/10.1183/16000617.0038-2022) | `ERR-0038-2022.SUPPLEMENT2.xlsx` (`19,517`) | Narrative review of metabolomics, air pollution exposure, and lung function (26 studies) | `skip_experimental_omics_or_mr` | `metabolomics_review_study_table_s2_lung_function` (Table S2: study-specific descriptions of identified metabolites and metabolic pathways for lung function metabolomics studies) |

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 3 |
| `selected_safe_aggregate` | 0 |
| **Total** | **3** |

## Retrieved Workbooks and Checks

- `digests.csv` (`0` data rows): `0` files selected or downloaded.
- `checks.csv` (`0` data rows): `0` comparisons.
- `flags.csv` (`0` data rows): `0` flags.

## Limits

- All 3 listed keys remain unopened under the conservative triage rules (1 Mendelian randomisation/GWAS workbook with a generic XML label; 2 metabolomics review supplementary tables). This review records triage status only and makes no claim about the internal arithmetic or exact contents of the unopened files.
- `retrieve.py` enforces a `5,000,000`-byte compressed and uncompressed cap, a `200`-entry zip cap, allowed table extensions (`.xls`, `.xlsx`, `.csv`, `.tsv`), and `vbaproject` macro-entry rejection when any file is selected.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`3×5`)
- `context.py` -> `scratch/main_xml/*.xml`, `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`2/2` HTTP `200`)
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
