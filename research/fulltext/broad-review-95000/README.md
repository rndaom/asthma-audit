# Broad Full-Text Numerical Audit Review (Partial Tail Rows `95001..96263`: `14` Articles, `42` Items)

Check date: `2026-12-28`
Input: 1-based data rows `95001..96263` (**1,263** partial-tail rows; `1,216` parsed, `42` `case_report_skipped`, `5` `HTTP_404`) of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **14** unique flagged documents and **42** exact candidates (**39** `flags` + **3** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**42** rows, `BREV95000-001`..`BREV95000-042`, exact **25** columns matching `review-2500`–`broad-review-90000`; `14/14` S3 OA `.1` XMLs `sha256_verified = true`, plus `.2.xml` for `PMC8801057` and `PMC10273095`; exact `42/42` closure; zero patient-identifying data).

## 1. Verdict Summary (`42` Items across `14` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **18** | `12` `adjacent_respiratory_or_allergy`, `5` `incidental_mention`, `1` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **18** | `16` `non_asthma_broad`, `2` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **6** | `5` `incidental_mention`, `1` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **42** | Exact `42 / 42` closure (`39` `flags` + `3` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `42 / 42` exact closure):**
- `tier1_title_abstract_keyword_table`: **`10`** (`23.8%`)
- `tier2_body_high_signal`: **`11`** (`26.2%`)
- `tier3_incidental_or_reference_only`: **`21`** (`50.0%`)

**Cumulative `broad` context (`1..96,263`):** Across all `96,263` screened broad records (`1,069` flagged articles, `3,704` items; `T1 = 1,469`, `T2 = 1,051`, `T3 = 1,184`; `discrepancy = 2,102`, `explanation = 515`, `parser = 1,080`, `unresolved = 7`; `845` articles with confirmed discrepancies), **`3 / 1,069` (`0.28%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`14 / 14` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`0/14` mention asthma in title, abstract, or keywords), `6` `adjacent_respiratory_or_allergy`, `6` `incidental_mention`, `2` `non_asthma_broad`. **10 / 14** documents carry at least one `confirmed_numerical_or_table_error` (`5` `adjacent_respiratory_or_allergy`, `4` `incidental_mention`, `1` `non_asthma_broad`).
- `affects_conclusion`: **`yes_secondary_claim = 6`** (`PMC10539680.1` Table 10 non-null predictors: `Sex`, `Comorbidities`, `Weight`, `HIV`, `Age`, `Smoking`), `no_subgroup_p_error = 1` (`PMC11202323.1`), `no = 35`.
- **PMC version inventory & notices (`14 / 14`):** **12 / 14** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **2 / 14** have `versions = 1|2` (`current = 2`), and their tables are identical across versions: **`PMC8801057.1/.2`** (`T1r32c2 = '157/380 (40.7)'` persists unchanged) and **`PMC10273095.1/.2`** (all `16` negative `p value`-column cells persist unchanged). **0 / 14** carry PubMed or Crossref retractions, errata, or expressions of concern as of `2026-12-28` (Crossref returned HTTP 404 on `PMC9937672`; PubMed clean with 0 notices).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC10539680.1`** (`7 / 7` confirmed, **`yes_secondary_claim = 6`**, `adjacent_respiratory_or_allergy`): All 7 flagged Table 10 Cox PH rows show `exp(Estimate)` discordant with `HR` (e.g., `Sex` `3.343 vs 2.651`, `HIV` `4.735 vs 3.599`, `Smoking` `3.825 vs 4.457`), while Wald tests from the estimates and SEs reproduce the printed probabilities to the displayed precision. The CI geometric midpoints approximate six of the seven hazard ratios. The `Age` row prints `HR = 0.986` outside its own CI `[1.008, 1.965]` (`Estimate = -0.02669, p = 0.0192`).
- **`PMC10273095.1/.2`** (`16 / 16` parser FPs, multi-version `1|2`, `non_asthma_broad`): Tables are identical in `.1.xml` and `.2.xml`. Table 1 swaps `Spearman's r` and `p value` headers (consistent with a t approximation at `N = 20, df = 18`: all 8 distinct pairs match two-sided `t(18)` p within `≤0.001`, e.g., `r = -0.226 → p = 0.338`, `r = -0.444 → p = 0.050`). Separately, an **unflagged row-duplication issue** persists: `r5–r6` (`NONPCS`) duplicates `r3–r4` (`CONTROLS`), and `r9–r10` repeats `NONPCS`.
- **`PMC8801057.1/.2`** (`BREV95000-003`, confirmed, multi-version `1|2`, `incidental_mention`): `T1r32c2 = '157/380 (40.7)'` persists unchanged in `.2.xml` (`157/380 = 41.316%`, printed minus exact `-0.616 pp`; `±0.5` bounds `[41.13%, 41.50%]` exclude `40.7%`).
- **`PMC11202323.1`** (confirmed, `no_subgroup_p_error`, `adjacent_respiratory_or_allergy`): `PM2.5-10` unhealthy subgroup CI `[0.988, 1.040]` crosses `1.0` (`p = 0.288`), contradicting printed `P < 0.001`.
- **`PMC10174430.1`** (`2` confirmed + `3` benign, `incidental_mention`): `208/283 = 73.5%` printed `83.5%` (`+10.00 pp`) and `184/283 = 65.0%` printed `64.0%` (`-1.02 pp`); 3 `partition_percent` flags are `0.07–0.09 pp` rounding adjustments toward `100.0%`.
- **Additional standout confirmed errors:** `PMC12451571.1` (stroke volume CI `(8.3 to 9.1)` may reflect a sign and order error; `(-9.1 to 8.3)` gives exact midpoint `-0.4` and `t(21) p = 0.929` matching `0.931`), `PMC10249251.1` (`28/51 [60.9%]` copies Overall `60.9%` vs `54.9%`), `PMC10648873.1` (`5/40 [8%]` vs `12.5%`), `PMC10681115.1` (`1/31 [3.57%]` would fit `/28` in place of `/31`), `PMC11726727.1` (reversed CI `0.9 [0.8–0.3]`), and `PMC9014110.1` (`CD4+` `t = 0.492, P = 0.113` and `CD8+` `t = 0.753, P = 0.102` disagree with `t(58)` p `0.625, 0.455`).
- **Parser false positives (`18`):** `PMC10273095.1/.2` (`16`: swapped Spearman `r`/`p` headers) and `PMC9937672.1` (`2`: standardized `β` under header `'B'` paired with unstandardized CI).
- **Benign (`6`):** `PMC10174430.1` (`3`: `0.07–0.09 pp` partition rounding), `PMC10359183.1` (`2`: `0.05 pp` partition rounding), and `PMC12141721.1` (`1`: `t(185) p = 0.9984` truncated to `0.99`).
