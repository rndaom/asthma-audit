# Broad Full-Text Numerical Audit Review (Rows `5001..10000`: `45` Articles, `206` Items)

Check date: `2026-12-28`
Input: 1-based data rows `5001..10000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **45** unique flagged documents and **206** exact candidates (**202** `flags` + **4** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**206** rows, `BREV5000-001`..`BREV5000-206`, exact **25** columns matching `review-2500`–`broad-review-0000`; `45/45` S3 OA `.1` XMLs `sha256_verified = true`; exact `206/206` closure; zero patient-identifying data).

## 1. Verdict Summary (`206` Items across `45` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **96** | `62` `adjacent_respiratory_or_allergy`, `24` `non_asthma_broad`, `10` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **63** | `31` `adjacent_respiratory_or_allergy`, `28` `non_asthma_broad`, `4` `direct_asthma` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **47** | `44` `adjacent_respiratory_or_allergy`, `3` `non_asthma_broad` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **206** | Exact `206 / 206` closure (`202` `flags` + `4` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `206 / 206` exact closure):**
- `tier1_title_abstract_keyword_table`: **`117`** (`56.8%`)
- `tier2_body_high_signal`: **`51`** (`24.8%`)
- `tier3_incidental_or_reference_only`: **`38`** (`18.4%`)

**Cumulative `broad` context (`1..10,000`):** Across `10,000` screened broad records (`84` flagged articles, `457` items), only **`2 / 84` (`2.4%`)** flagged documents are `direct_asthma` (`1` confirmed discrepancy in `broad-review-0000`, **`0`** in `broad-review-5000`).

**Document relevance, version, and notice status (`45 / 45` articles):**
- Unique documents by relevance: **`1`** `direct_asthma` (**`1 / 45 = 2.2%`**, `PMC10296305.1` — `4` binary-split parser FPs, **`0` confirmed errors**), `29` `adjacent_respiratory_or_allergy`, `11` `non_asthma_broad`, `4` `incidental_mention`. **35 / 45** documents carry at least one `confirmed_numerical_or_table_error` (`0` `direct_asthma`, `23` `adjacent_respiratory_or_allergy`, `8` `non_asthma_broad`, `4` `incidental_mention`). All **206 / 206** rows are rated `affects_conclusion = no` (including qualified `no_*` labels).
- **PMC version inventory & notices (`45 / 45`):** All **45 / 45** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **0 / 45** carry an erratum, expression of concern, or retraction in PubMed/Crossref records for the target article itself.

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations distinguish reporting discrepancies from study conclusions and remain conditional where raw data or software output are absent:

- **`PMC13243110.1`** (`2` confirmed, `adjacent_respiratory_or_allergy`): Table 3 `LDL` and `SII` `OR`/95% CI entries are transposed (`LDL`: `B = 0.746`, `exp(0.746) = 2.109`, printed `OR = 31.681`; `SII`: `B = 3.456`, `exp(3.456) = 31.690`, printed `OR = 2.109`).
- **`PMC13600545.1`** (`16` confirmed, `adjacent_respiratory_or_allergy`, lung cancer + COPD): Table 3 shows `exp(B) != OR` on all `12` predictor rows (e.g., `Lymph node metastasis`: `B = -0.637`, `OR = 1.432 [1.264–1.646]`) plus `4` `beta_wald_p` conflicts (including `Constant`: `B = 7.654, SE = 0.674, P = 0.132`).
- **`PMC13190545.1`** (`4` confirmed, `adjacent_respiratory_or_allergy`, AECOPD): Table 3 `Sex`, `CAD`, `Trp`, and `Arg` all satisfy `exp(-B) == OR` (missing minus signs on `B`).
- **`PMC13574778.1`** (`8` confirmed, `non_asthma_broad`): Table 5 displays conflicts across `B`, `SE`, `Wald`, `OR`, and `P` (e.g., `Vd12 mm`: `B = -0.943`, `exp(-0.943) = 0.389` vs `OR = 0.997 [0.993, 1.001]`; `Constant`: `B = -2.094, SE = 1.494, Wald = 14.530, P = 0.000`).
- **`PMC13820339.1`** (`42` benign, `1` confirmed, `adjacent_respiratory_or_allergy`): `42` rows reflect integer-truncated `.0%`, sum-to-100%, or complete-case rounding; Table 2 R57 C6 prints `Nondepolarizing NMBA 488/566 (91.0%)` vs exact `86.22%`.
- **`PMC13634563.1`** (`12` confirmed, `non_asthma_broad`), **`PMC11856687.1`** (`9` confirmed, `adjacent_respiratory_or_allergy`, header `N` vs unstated smaller valid denominators), **`PMC13683020.1`** (`7` confirmed, `incidental_mention`, including `Asthma 4/93 [4.2%]`), **`PMC12876254.1`** (`2` impossible correlations: `r = -13.44`, `r = 4.37`), **`PMC12955231.1`** (`t_pairs`, `Oral Exams t = 1.060, P = 0.0602` vs `p = 0.292`), **`PMC12113837.1`** (`p = 9.2766`), **`PMC12193676.1`** (`18.22 [9.45–5.16]`), **`PMC12303343.1`** (`19/28 [37.9%]` vs `67.86%`), and **`PMC12440901.1`** (`SIRI` repeating `Random glucose` with `p < 0.001`).
- **Parser false positives (`63`):** Led by **`PMC13334349.1`** (`27` `yes/no, %` binary splits), **`PMC13881626.1`** (`17` `n/n` binary splits explicitly defined in Table 1 footnote), **`PMC13881943.1`** (`7` standardized `Beta` paired with unstandardized `B` CI), **`PMC10296305.1`** (`4`, **lone `direct_asthma` doc**, `Yes/No` binary splits), **`PMC13599106.1`** (`4`), **`PMC12988805.1`** (`3`), and **`PMC13592000.1`** (`1`).
- **Other benign (`5`):** `PMC11977463.1` (`2`), `PMC13258717.1` (`1`), `PMC13433384.1` (`1`), and `PMC13793456.1` (`1`).
