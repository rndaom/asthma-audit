# Completeness Proof: `signed` and `significance` Families

**Checked date:** 2026-12-28
**Comparison baseline:** `research/clinical/independent-checks/all_independent_checks.csv` (204 rows; normalized IDs strip `MED:`, `PMID:`, `PMC:`, and `PPR:` prefixes and match case-insensitively across `pmid`, `pmcid`, and preprint tokens).

| Family | Source CSV | Raw rows | Unique source IDs | Already in `all_independent_checks.csv` | Missing IDs | Extra IDs in family `*.md` files |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `signed` | `research/abstracts/signed/flags.csv` | 55 | 44 | 44 | **0** | `PMC4421751` (erratum for `PMID:25536373`, already cited in `signed_check.csv`); `PMC7061358` (target PMC for `PMID:15303632`, already cited in `signed_check.csv`) |
| `significance` | `research/abstracts/significance/flags.csv` | 26 | 19 | 19 | **0** | None (`0`) |

No additional rows were required for `signed` or `significance` in `research/clinical/independent-extension/`.
