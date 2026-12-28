# Full-Text Numerical Audit Review (Rows `40001..41432`: `3` Articles, `3` Items — Direct Tail)

Check date: `2026-12-28`
Input: 1-based data rows `40001..41432` of [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv), yielding **3** unique flagged documents and **3** exact candidates (**2** `flags` + **1** `pairs`). This batch closes the entire `direct` full-text inventory (**`41,432 / 41,432`** files, **`1,093`** flag records across **`399`** flagged documents matching [`../direct/summary.json`](../direct/summary.json)).
Deliverables: [`adjudications.csv`](adjudications.csv) (**3** rows, `REV40000-001`..`REV40000-003`, exact **25** columns matching `review-2500`–`review-37500`; `3/3` S3 OA `.1` XMLs `sha256_verified = true`; exact `3/3` closure; zero patient-identifying data).

## 1. Verdict Summary (`3` Items across `3` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **3** | `2` `direct_asthma`, `1` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **0** | `0` |
| `parser_false_positive_column_or_unit_mismatch` | **0** | `0` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **3** | Exact `3 / 3` closure (`2` `flags` + `1` `pairs`) |

**Document, version, notice, and overlap status (`3 / 3` articles):**
- All **3 / 3** carry `affects_conclusion = no`, appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`**, are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv), and have **0 / 3** linked PubMed/Crossref notices or prior overlaps. *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*

## 2. Adjudicated Items (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations below distinguish reporting discrepancies from original study conclusions; absent raw data or software output, specific error mechanisms remain conditional hypotheses:

- **`REV40000-001` — `PMC1131913.1`** (`adjacent_respiratory_or_allergy`, Table 1, `ST- of RAST-` Dog epidermal): prints `39/41 (48.7%)`, whereas `39/41 = 95.1%` (the row directly below prints `RAST- of ST-` as `39/41 [95.1%]`, and `ST+ of RAST-` directly above prints `41/80 [51.3%]`). The printed `48.7%` matches `39/80 = 48.75%`, consistent with a denominator copied from the adjacent cell.
- **`REV40000-002` — `PMC1253764.1`** (`direct_asthma`, Table 7, `Child's age` `Current wheeze`): prints `OR = 0.93 (0.88–.097), p < 0.01`. Shifting the decimal yields `0.97` (`sqrt(0.88 × 0.97) = 0.924`, symmetric upper `0.93²/0.88 = 0.983`).
- **`REV40000-003` — `PMC6074323.1`** (`direct_asthma`, Table 2, `t_pairs`, `Duration of asthma [years]`): prints `t = -0.67, P = 0.463` (`n = 38 vs 23`). Two-sided `t = -0.67` yields `p = 0.5055` (`df = 59`) or `p = 0.5061` (Welch `df = 48.2`); both printed and recomputed values are non-significant.
