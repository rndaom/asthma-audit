# `batch20000` Supplement Triage Review

Static offline triage of the remaining **42** table keys (`5` unique PMCIDs / `5` S3 prefixes) from `../objects.csv` (`4,390` unique keys total minus the `4,348` assigned to `content`, `content-next`, `batch4000`, `batch6000`, `batch8000`, `batch10000`, `batch12000`, `batch14000`, `batch16000`, and `batch18000`).

## Scope and Triage (`status.csv`, 42 rows)

- All **5/5** PMC OA S3 XML prefixes returned HTTP `200` (sequential `1.25 s` delay, `0` parse errors; `0` cached prior to run).
- Extensions across 42 keys: `.xlsx` **41**, `.xls` **1** (`0` macro-enabled extensions). All 42 entries match XML `href` nodes (`caption_matched=yes`), but all 42 XML `caption` text fields are empty (`""`).

| PMCID | Items | Study Topic | Triage Status | Notes |
| --- | --- | --- | --- | --- |
| `PMC10463033` | `1` | Shared genetic architecture of blood eosinophil counts and asthma (GWAS, UK Biobank) | `skip_experimental_omics_or_mr` (1) | `27,534,213 B`; also exceeds `5,000,000 B` static reader limit |
| `PMC10476739` | `2` | lncRNA-miRNA-mRNA regulatory network in severe asthmatic bronchial epithelial cells (bioinformatics) | `skip_experimental_omics_or_mr` (1) | `40,448 B` `.xls`; bioinformatics network study |
| `PMC10578675` | `3–40` | Ferroptosis-related genes in eosinophils of asthma patients (bioinformatics) | `skip_experimental_omics_or_mr` (38) | `8,864 B`–`363,218 B`; bioinformatics gene study |
| `PMC10617864` | `41` | Xiaoqinglong decoction network pharmacology and experimental validation in childhood CVA | `skip_experimental_omics_or_mr` (1) | `35,026 B`; network pharmacology / experimental study |
| `PMC10729223` | `42` | Asthma severity and all-cause hospital care use and costs in UK Biobank | `skip_vague_caption` (1) | `23,680 B` (`bmjresp-2023-002003supp002.xlsx`); empty XML caption text (`""`) |

| Triage Status | Count |
| --- | ---: |
| `skip_experimental_omics_or_mr` | 41 |
| `skip_vague_caption` | 1 |
| `selected_safe_aggregate` | 0 |
| **Total** | **42** |

## Retrieved Workbooks and Checks

- `digests.csv` (`0` data rows, header matches `../batch18000/digests.csv`): `0` files selected or downloaded.
- `checks.csv` (`0` data rows, header matches `../batch18000/checks.csv`): `0` comparisons.
- `flags.csv` (`0` data rows, header matches `../batch18000/flags.csv`): `0` flags.

## Limits

- All 42 listed keys remain unopened under the conservative content triage rules (`41` experimental/omics/bioinformatics, `1` empty XML caption); this review records triage status only and makes no claim about the internal arithmetic of those unopened files.

## Files and Reproduction

- `freeze.py` -> `batch.csv` (`42×5`, SHA-256 `87425e60abaa`)
- `context.py` -> `scratch/xml_meta/*.json`, `scratch/xml_index.json` (`5/5` HTTP `200`)
- `triage.py` -> `status.csv` (`42×9`, `39857a8c6e3e`)
- `retrieve.py` -> `digests.csv` (`0×7`, `c67e8c8a73be`)
- `verify.py` -> `checks.csv` (`0×5`, `f94d45daabc6`), `flags.csv` (`0×6`, `42d15bfd5248`)
- `.gitignore` (ignores `scratch/` and `__pycache__/`)

```bash
python3 -B freeze.py --check
python3 -B verify.py --out "$(mktemp -d)"
python3 -B ../batch_coverage.py
```
