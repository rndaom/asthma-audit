# Broad Full-Text Numerical Audit Review (Rows `25001..30000`: `42` Articles, `135` Items)

Check date: `2026-12-28`
Input: 1-based data rows `25001..30000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **42** unique flagged documents and **135** exact candidates (**121** `flags` + **14** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**135** rows, `BREV25000-001`..`BREV25000-135`, exact **25** columns matching `review-2500`–`broad-review-20000`; `42/42` S3 OA `.1` XMLs `sha256_verified = true`; exact `135/135` closure; zero patient-identifying data).

## 1. Verdict Summary (`135` Items across `42` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **65** | `38` `adjacent_respiratory_or_allergy`, `22` `non_asthma_broad`, `5` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **41** | `24` `non_asthma_broad`, `12` `adjacent_respiratory_or_allergy`, `5` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **29** | `15` `incidental_mention`, `10` `adjacent_respiratory_or_allergy`, `4` `non_asthma_broad` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **135** | Exact `135 / 135` closure (`121` `flags` + `14` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `135 / 135` exact closure):**
- `tier1_title_abstract_keyword_table`: **`68`** (`50.4%`)
- `tier2_body_high_signal`: **`21`** (`15.6%`)
- `tier3_incidental_or_reference_only`: **`46`** (`34.1%`)

**Cumulative `broad` context (`1..30,000`):** Across `30,000` screened broad records (`294` flagged articles, `1,193` items; `T1 = 595`, `T2 = 436`, `T3 = 162`), **`3 / 294` (`1.0%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`42 / 42` articles):**
- Unique documents by relevance: **`0`** `direct_asthma`, `22` `adjacent_respiratory_or_allergy`, `14` `non_asthma_broad`, `6` `incidental_mention`. **28 / 42** documents carry at least one `confirmed_numerical_or_table_error` (`15` `adjacent_respiratory_or_allergy`, `9` `non_asthma_broad`, `4` `incidental_mention`). `affects_conclusion` is `yes` (`1`, `BREV25000-042`) and `no` or qualified `no_*` (`134`).
- **PMC version inventory & notices (`42 / 42`):** All **42 / 42** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **`PMC13102646.1`** carries `ErratumIn PMID:42318423` (`10.3389/fmed.2026.1884988`), and `PMC10733627.1` carries editorial `CommentIn PMID:38124523`; **0 / 40** others carry notices.

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations distinguish reporting discrepancies from study conclusions and remain conditional where raw data or software output are absent:

- **`PMC12331818.1`** (`8` confirmed, `adjacent_respiratory_or_allergy`, *Environ Geochem Health* 2025): **`BREV25000-042`** (`affects_conclusion = yes`, Table 7 `Dwelling location` univariate COPD row) prints `OR = 2.440 (0.133–0.396), P <= 0.001*`, where the OR contradicts its protective CI direction (`sqrt(0.133 × 0.396) = 0.229`); the adjusted estimate on the same row is null (`1.022 [0.988–1.057], P = 0.581`), consistent with the paper's overall conclusion of no significant association.
- **`PMC13628491.1`** (`10` `t_pairs` confirmed, `adjacent_respiratory_or_allergy`, *Front Psychiatry* 2026): All 9 Table 2 rows (`n = 152`) print discordant `t`/`p` pairs (e.g., `t = .31, p = 0.03` vs `0.757`; `t = .52, p = 0.04` vs `0.604`; `t = 1.28` with both `p = 0.04` and `p = 0.05` vs `0.203`); large reported `M/SD` separations suggest possible dropped leading digits on `t` (conditional without source output).
- **`PMC12893946.1`** (`8` confirmed, `non_asthma_broad`, *Front Endocrinol* 2026): All 8 Table 3 rows show `exp(B)` differing from printed `OR` (e.g., `Glucose excursion`: `exp(0.9571) = 2.604` vs `3.0207`; `PDR`: `exp(1.2990) = 3.666` vs `3.1658`; `DCP-VD`: `exp(-1.6291) = 0.196` vs `0.1679`).
- **`PMC12971427.1`** (`2` confirmed, `1` parser FP, `non_asthma_broad`): **`BREV25000-053`** (`T1 R13 MSI-H`: `0.74, P = 0.39`) was harmonized during QA from confirmed error to **`parser_false_positive_column_or_unit_mismatch`** because Pearson `chi2(1) = 0.74` gives `p = 0.3897` in the shared `t` column (matching earlier batches). `Left hemicolon` (`-0.06, P = 0.07`) and `Age` (`0.004, P = 0.992` vs `0.9968`) remain confirmed errors.
- **Additional standout confirmed findings:** `PMC11610897.1` (`3`: `286/304 [83%]`, `67/103 [60%]`, `61/103 [60%]`), `PMC10870523.1` (`3`), `PMC11365017.1` (`3`), `PMC12250926.1` (`2`: `3.20 [20.35; 4.48]`, `p = 0.003` vs `0.032`), `PMC12465711.1` (`B = 0.234, SE = 0.788, t = 2.873, P = 0.003, CI 0.797–0.388`), `PMC12259705.1` (`2` reversed CIs excluding estimates), `PMC13754199.1` (`2`: `ΔP 1.04 [0.08–0.99]`, `Charlson 1.16 [0.21–1.08]`), `PMC11601026.1` (`2`: `FEF25–75%` repeating `FVC` CI/`P`), `PMC13050742.1` (`2`), `PMC12125651.1` (`2`: swapped `76/146 [48%]`, `70/146 [52%]`), `PMC13695795.1` (`6/139 [11.5%]` for `16/139`), `PMC12615528.1` (`43/114 [3.7%]`), `PMC13279400.1` (`-3.50 [-2.24–1.54]`), `PMC10629013.1` (`14/109 [13.0%]`), `PMC10224726.1` (`p = -0.798`), and `PMC12297874.1` (`p = 71`).
- **Parser false positives (`41`):** `PMC13169474.1` (`12` `Y/N` binary splits), `PMC13553660.1` (`10` ratio rows labeled `B [95% CI]`), `PMC13102646.1` (`7` extra reference-range column shifting `F` into `P`, `ErratumIn PMID:42318423`), `PMC13511794.1` (`5` stacked `Panel B` `%` column under Panel A `p-Value`), `PMC12250377.1` (`4` log-odds `B` labeled `Correlation Coefficient`), `PMC12165995.1` (`1`), `PMC12971427.1` (`1`, QA harmonized), and `PMC13861510.1` (`1`).
- **Benign (`29`):** `PMC12235083.1` (`15`: `13` × `p = 0.00001` omitting `<` + `2` 3-dp truncations), `PMC11246859.1` (`4`), `PMC12581832.1` (`4`), `PMC10744233.1` (`2`), `PMC10733627.1` (`1`), `PMC11591596.1` (`1`), `PMC12125651.1` (`1`), and `PMC13436969.1` (`1`).
