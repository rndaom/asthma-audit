# Direct Multi-Version XML Screen & Adjudications

Screening and cell-level adjudication of later PMC OA XML versions (`v2`, `v3`, `v4`) across the `821` multi-version direct-cohort PMCIDs. Checked `2026-12-28` using `pmc-oa-opendata.s3.amazonaws.com` XMLs, PubMed E-utilities, and Crossref metadata.

## Screening Summary

- **Jobs screened:** **`830`** later-version XMLs (`809` `parsed`, `21` `case_report_skipped`, `0` HTTP 404). Raw file records are listed in [files.csv](files.csv), flagged candidates in [candidates.csv](candidates.csv), version diffs in [v1_vs_v2_diffs.csv](v1_vs_v2_diffs.csv), and totals in [summary.json](summary.json).
- Five larger suffixes were outside this pass. The [additional file inventory](../listed-direct/files.csv) records successful XML reads for `PMC10481638.3046`, `PMC10582143.319`, `PMC10786403.319`, `PMC10857872.319` and `PMC11144468.358`.
- **Diff counts (`11` rows across `5` PMCIDs):**
  - `new_in_later_version`: **`4`** (`PMC8244664.2`).
  - `persisted_unchanged`: **`6`** (`PMC10115382.2` ×1, `PMC8761047.2` ×1, `PMC9454084.2` ×4).
  - `later_version_unavailable`: **`1`** (`PMC3138433.2`, tagged `case_report_skipped` in the automated screen; manual `v1` vs `v2` XML diff in [review-37500/README.md](../review-37500/README.md) confirmed Table 1 dropped `52` blank spacer rows and kept `Hypoxemia: 1/44 (21.2%)` unchanged).
  - `resolved_in_later_version`: **`0`**.

## Adjudications (`adjudications.csv`, `DV-001`–`DV-010`)

All `10` flagged `v2` cells across `4` PMCIDs are adjudicated in [adjudications.csv](adjudications.csv): `confirmed_numerical_or_table_error = 3`, `benign_explanation_weighted_or_denominator_or_rounding = 7`, `parser_false_positive_column_or_unit_mismatch = 0`, `indeterminate_requires_raw_data_or_source = 0`.

### `PMC8244664.1` vs `PMC8244664.2` (`4` new-in-`v2` flags)

- **Source:** [PMC8244664](https://pmc.ncbi.nlm.nih.gov/articles/PMC8244664/) / [PMID:34291119](https://pubmed.ncbi.nlm.nih.gov/34291119/) / [DOI:10.1093/ofid/ofab282](https://doi.org/10.1093/ofid/ofab282) (*Open Forum Infectious Diseases*, 2021; `adjacent_respiratory_or_allergy`; no PubMed or Crossref notice).
- **Why `4` flags appeared in `v2`:** `PMC8244664.1.xml` (`22,170` bytes, `SHA-256: efb5c3eccdb4f8c42b80b6bd493a2751b41c14d25c834d3d18bbfe828aa45bd6`) contains **`0` tables**, whereas `PMC8244664.2.xml` (`123,909` bytes, `SHA-256: 194a0742be34faa057978bd43341db2e2844ce1cf3e18b7c66fc72b853ae4e5c`) adds all `4` typeset tables.
- **`DV-002` (T2 R7 C2, `benign`):** `RR >30/min` CP all cohorts `24/254 (9.5%)` — `9.4488%` rounds to `9.45%` then `9.5%` (2-decimal-then-1-decimal double rounding).
- **`DV-003` (T3 R26 C3, `benign`):** X-ray mixed pattern IP all `22/65 (33.9%)` — `33.8462%` rounds to `33.85%` then `33.9%` (double rounding).
- **`DV-004` (T3 R30 C6, `confirmed`):** CT air space consolidation IP hypoxic `28/43 (34.9%), P=.406` — exact `28/43 = 65.12%`; printed `(34.9%)` and `P=.406` repeat row 31 (`Mixed pattern: 15/43 = 34.88%, P=.406`).
- **`DV-005` (T3 R32 C6, `benign`):** CT multilobar lesions IP hypoxic `29/42 (69.1%)` — `69.0476%` rounds to `69.05%` then `69.1%` (double rounding).

### Persisted Unchanged from `v1` (`6` flags across `3` PMCIDs)

- **`DV-001` (`PMC10115382.2`, `confirmed`):** Table 3 R8 C4 Hospitalization `Coef=2.92, SE=3.46, Z=5.69, P=0.39` (`2.92/3.46 = 0.844`); unchanged from `review-12500` (`REV12500-42`).
- **`DV-006` (`PMC8761047.2`, `confirmed`, `affects_conclusion=yes`):** Table 5 R5 C6 Female gender `B=0.434, SE=0.175, OR=1.397` (`exp(0.434) = 1.543`, `Wald=6.150` vs `5.662`); unchanged from `review-17500` (`REV17500-21`).
- **`DV-007`–`DV-010` (`PMC9454084.2`, `4` `benign`):** Table 1 R4 C4 (`135/342 = 39.47% → 40%`), Table 2 R3 C2 (`28/89 = 31.46% → 32%`), Table 2 R8 C2 (`12/89 = 13.48% → 14%`), and Table 2 R10 C3 (`33/288 = 11.46% → 12%`) — table-wide 1-decimal-then-integer double rounding; unchanged from `review-17500` (`REV17500-06`–`REV17500-09`).
