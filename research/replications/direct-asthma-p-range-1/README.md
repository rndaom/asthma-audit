# direct-asthma-p-range-1

Independent numerical replication of six sole-`v1` PMC asthma articles flagged for out-of-range or malformed `p`-values in the direct full-text screen (`PMC10163641.1`, `PMC10795248.1`, `PMC11856950.1`, `PMC12980147.1`, `PMC13461206.1`, `PMC13596864.1`). All six records had `0` overlap in `research/abstracts/` and `research/datasets/` at selection time.

## Files

- [check_direct_asthma_p_range_1.py](check_direct_asthma_p_range_1.py): standalone Python 3 standard-library script (`--out DIR`) that regenerates all three CSV outputs with no external file dependencies.
- [table_checks.csv](table_checks.csv): 54 row-level checks covering every flagged cell plus adjacent table, cross-table, and prose consistency checks.
- [alternative_explanations.csv](alternative_explanations.csv): 8 quantitative assessments of ordinary explanations (decimal shifts, omitted decimal point, column swaps, CI-midpoint copying, missing data, and cross-table inconsistencies).
- [notices_and_citations.csv](notices_and_citations.csv): PubMed `CommentsCorrections`, CrossRef `updated-by`/`update-to`, OpenAlex batch status, citing PMC XML retrieval counts, and downstream systematic-review inspection.

## Reproduce

```bash
python3 -B check_direct_asthma_p_range_1.py --out .
```

## Provenance, versions, and access date

- Cached target `.1.xml` files matched `research/fulltext/direct/files.csv` SHA-256 digests (`6/6`). All six are sole `v1` in `research/discovery/pmc/versions.csv` (`direct=Y`, `broad=Y`, `versions=1`) and absent from `current.csv`.
  - `PMC10163641.1`: `dd38d8e7fc6a02c2fab7cf3048204be87afcd9b6a64880c8e900e63ee010f588` (4 tables, 0 supplements)
  - `PMC10795248.1`: `339e20dcc2b4c28b0cb54b1fa1de4beb53b3d9103f6585a124805914f7ba05c8` (3 tables, 0 supplements)
  - `PMC11856950.1`: `4fb831c2f4386ec09a5fa9e55cf421b64409da267eacb5f94df8aed676b823a2` (3 tables, 0 supplements)
  - `PMC12980147.1`: `aea9f7426f3c54526e725a916415d68f8fee66c8b6488a6af28259ef06fd2e05` (1 table, 0 supplements; Results figures are image-only)
  - `PMC13461206.1`: `09dee5d48f0edd24330212c1d7950a099df96fc55cb79fcb1d5a9ec9e53e3b42` (5 tables, 1 supplement: `Supplementary_material-Suppl.1-s1.docx`, `26,353` bytes, STROBE checklist fetched HTTP `200` on 2026-12-28)
  - `PMC13596864.1`: `b39f3d1df55dee73d9bf80ad1ec9881049dcfeccd6b035a359eed51733ac4e38` (5 tables, 0 supplements)
- PubMed E-utilities (`efetch`, `elink` `pubmed_pubmed_citedin`), CrossRef works API, and PMC OA S3 citing XMLs queried on 2026-12-28. No errata, expressions of concern, or retractions appeared in PubMed or CrossRef. OpenAlex single-batch DOI lookup returned HTTP `429` and was not retried.
- PubMed `elink` returned 10 unique citing PMIDs (`1 + 0 + 9 + 0 + 0 + 0`): 9 carried PMCIDs and all 9 `.1.xml` files returned HTTP `200`; 1 citing PMID had no PMCID (`PMID:42087001`, abstract checked).

## Summary of findings

Across 54 checks: 26 `confirmed_discrepancy`, 1 `confirmed_discrepancy_typo`, 1 `confirmed_discrepancy_column_swap`, 24 `consistent_rounding`, 1 `consistent_with_missing_data`, and 1 `needs_raw_data`. Findings describe numerical and textual inconsistencies only, with no inference of intent.

| Target | Queue flag | Checks | Discrepancies | Primary and additional findings |
| --- | --- | ---: | ---: | --- |
| `PMC10163641.1` (`PMID:37159703`, *Heliyon* 2023) | `REV12500-41` (`p=10.49`) | 11 | 3 | Table 4 `Constant` prints `p = 10.49` (no CI printed). Additional: Table 4 `Metabolic diseases` prints `p = .0319` despite `OR = 1.48 (0.67-3.26)` (Wald `p = 0.3314`; decimal shift from `0.319`); Table 1 total `Age` prints `46.61±30.04` (repeated as `46.6±30.0` in Abstract) vs exact pooled subgroup SD `15.38`. Remaining 7 checked Table 4 rows match their CIs; BMI group counts sum to `359/382` (23 missing values). |
| `PMC10795248.1` (`PMID:37345397`, *Tuberc Thorax* 2023) | `REV12500-37` (`p= 0657`) | 9 | 3 | Table 2 `FEV1/FVC` Month 12 prints `p= 0657` (omitted decimal point for `0.657`). Additional: Table 2 `ICU admission before mepolizumab` prints `1.1 ± 0.3 (0-1)` (mean exceeds max `1`); Table 3 baseline `FEV1` subgroup means (`1487` mL, `n=11`; `1539` mL, `n=10`) pool to `1511.76` mL vs Table 2 overall mean `1558` mL (5 other baseline variables match within `±0.33`). |
| `PMC11856950.1` (`PMID:39997320`, *J Pers Med* 2025) | `REV7500-09` (`p=1.17`) | 10 | 7 | Table 3 `Antihistamine` prints `OR = 0.83 (0.30-4.59), p = 1.17`, where `1.17` matches `sqrt(0.30*4.59) = 1.173` (Wald `p = 0.789`). Additional: Table 3 `Sex` (`OR = 1.73`, CI `0.51-0.91`) and `SNOT-22` (`OR = 0.78`, CI `0.90-1.08`) place `OR` outside their own CIs; `LAMA` and `FEV1 (L)` show asymmetric CIs vs printed `p`; Table 1 `OCS dep patients` prints identical `16 (38%)` vs `16 (38%)` with `p = 0.047`; Table 1 also prints `p < 0.999`, `FEV1 2.34±2.7`, and `BMI 26 (4)`. |
| `PMC12980147.1` (`PMID:41836487`, *J Med Biochem* 2026) | `REV2500-54` (`p=1.416`) | 5 | 1 | Table 1 `Family history` prints `chi2 = 0.234, P = 1.416`; recomputing `26/114` vs `28/93` gives `chi2 = 1.416, P = 0.234` (exact column swap). All 4 other Table 1 rows match within rounding. |
| `PMC13461206.1` (`PMID:42391152`, *Med Princ Pract* 2026) | `REV0-22` (`p=1.120`) | 10 | 5 | Table 3 `Apa 1 CT` prints `p = 1.120`, duplicating upper CI bound `1.12`; printed counts (`64/86` vs `41/38`) yield `OR = 0.69 (0.40-1.19), p = 0.183` vs printed `0.64 (0.37-1.12)`. Additional: Table 1 control column uses `n = 84` for `None` and `n = 14` for comorbidities (header `n = 85`); Table 5 `BMI` (`B = -0.21`), `ACT` (`B = 0.74`), and `Eosinophil` (`B = 9.33`) fall outside or far from their CI midpoints (`-0.021`, `0.0745`, `0.0000`). Other 5 Table 3 rows match printed counts (totals `161/82` vs `162/85`). |
| `PMC13596864.1` (`PMID:42775035`, *J Med Biochem* 2026) | `REV2500-41` (`p=1.331`) | 9 | 9 | Table 1 `Pre-Treatment Oxygen Saturation` prints `t = 1.331, P = 1.331` (copies `t` into `P`; recomputed `t = 1.382, P = 0.1693`). Additional inconsistencies span Methods, Tables 1-4, and Results prose: Table 1 prints neonatal labels `Gestational Age (weeks): 36.16±5.29 vs 35.17±5.23` and `Birth Weight (kg): 3.19±0.28 vs 2.9±0.54`, while Results prose reuses the exact digits as `age` and `body weight (63.19±0.28 kg vs 62.9±0.54 kg)` and Methods prints inclusion age `218 years` and tube-fed sildenafil `0.5 mg/kg`; Table 1 control severity sums to `91` vs `n = 71` and Arterial BP repeats `Gender chi2 = 0.121`; Table 2 `PASP` prints `19±1 vs 16±1` (prose: `cm H2O2`) vs Table 1 `66.4±5.1 vs 68.1±4.4` and entry criterion `>30 mmHg`; Table 3 reports `94.4±14.8 h` CPAP in the sildenafil-alone control arm; Table 4 prints pre-treatment control `ACT = 2.3±0.4` (standard minimum `5`) and post-treatment `FEV (% pred) = 65.3±3.5 vs 5.4±1.8`. |

## Conclusion impact and downstream citations

- `PMC10795248.1` (`0657`) and `PMC12980147.1` (`chi2`/`P` column swap) leave headline conclusions unchanged for the primary flagged cells; the `PMC10795248.1` ICU mean `1.1 (0-1)` and `FEV1` subgroup mismatch remain unresolved without patient records.
- `PMC10163641.1` `Metabolic diseases` shifts from apparent significance (`.0319`) to non-significant (`0.3314` from CI), matching the paper's narrative.
- `PMC11856950.1` has multiple unresolved Table 1 and Table 3 mismatches (`Sex`, `SNOT-22`, `Antihistamine`, `OCS dep`); its 8 fetched citing PMC XMLs (including systematic review `PMC13835972`, `PMID:43140101`) do not reproduce those Table 3 values.
- `PMC13461206.1` `Apa 1 CT` remains non-significant (`p = 0.183` from counts), consistent with its null VDR conclusion, though Table 5 regression coefficients (`BMI`, `ACT`, `Eosinophil`) require verification against raw output.
- `PMC13596864.1` exhibits severe cross-table and clinical-protocol inconsistencies affecting baseline comparability, exposure assignment, and outcome scales across Tables 1-4; it has `0` citations in PubMed `elink` and CrossRef as of 2026-12-28.

## Limitations

- No participant-level data or statistical software outputs were available for any of the six articles.
- OpenAlex returned HTTP `429` on the single batch DOI request; notice and citation checks rely on PubMed and CrossRef.
- `PMC12980147.1` Results appear only in Figures 1-4 (no post-treatment tables in XML), and `PMID:42087001` (citing `PMC11856950.1`) had no PMCID (abstract checked only).
