# Broad Full-Text Numerical Audit Review (Rows `35001..40000`: `65` Articles, `325` Items)

Check date: `2026-12-28`
Input: 1-based data rows `35001..40000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **65** unique flagged documents and **325** exact candidates (**312** `flags` + **13** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**325** rows, `BREV35000-001`..`BREV35000-325`, exact **25** columns matching `review-2500`–`broad-review-30000`; `65/65` S3 OA `.1` XMLs `sha256_verified = true`; exact `325/325` closure; zero patient-identifying data).

## 1. Verdict Summary (`325` Items across `65` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **176** | `125` `adjacent_respiratory_or_allergy`, `40` `non_asthma_broad`, `11` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **140** | `109` `adjacent_respiratory_or_allergy`, `31` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **9** | `6` `non_asthma_broad`, `3` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **325** | Exact `325 / 325` closure (`312` `flags` + `13` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `325 / 325` exact closure):**
- `tier1_title_abstract_keyword_table`: **`160`** (`49.2%`)
- `tier2_body_high_signal`: **`49`** (`15.1%`)
- `tier3_incidental_or_reference_only`: **`116`** (`35.7%`)

**Cumulative `broad` context (`1..40,000`):** Across `40,000` screened broad records (`413` flagged articles, `1,649` items; `T1 = 801`, `T2 = 528`, `T3 = 320`), **`3 / 413` (`0.73%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`65 / 65` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`PMC11812910.1` studies post-RSV wheezing costs with `0` abstract asthma mentions and remains `adjacent_respiratory_or_allergy`), `34` `adjacent_respiratory_or_allergy`, `24` `non_asthma_broad`, `7` `incidental_mention`. **54 / 65** documents carry at least one `confirmed_numerical_or_table_error` (`29` `adjacent_respiratory_or_allergy`, `18` `non_asthma_broad`, `7` `incidental_mention`). All **325 / 325** rows are rated `affects_conclusion = no` (including qualified `no_*` labels).
- **PMC version inventory & notices (`65 / 65`):** All **65 / 65** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **0 / 65** carry an erratum, expression of concern, or retraction in PubMed/Crossref records (`PMC13426384.1` Crossref lookup returned HTTP 404).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC12323848.1`** (`47 / 47` confirmed, `adjacent_respiratory_or_allergy`, *Brazilian Oral Research* 2025): Systematic `10×`/`100×` decimal-place shift across Tables 3–6 (e.g., Table 3 `Sex`: `B = 0.347, OR = 14.149 [100.497–1.992]` vs `exp(0.347) = 1.4149`; Table 4 `Z = 21.432` vs `0.402/0.188 = 2.138`; Table 6 `Intercept = -27.127` vs `-2.7127`), while `SE`, `p`, and `VIF` match the unshifted model.
- **`PMC12384857.1`** (`23 / 23` confirmed, `adjacent_respiratory_or_allergy`, *Medicine* 2025): Published Table 2 typesetting error in which all `23` flagged `P value` cells repeat the upper bound of `OR (95% CI)` (e.g., `MR-Egger`: `1.0920 [0.5352–2.2279] | P = 2.2279`; `WME`: `0.8461 [0.7069–1.0126] | P = 1.0126`).
- **`PMC10182616.1`** (`56` parser FPs + `1` confirmed, `adjacent_respiratory_or_allergy`, *Allergy Asthma Clin Immunol* 2023): `56/57` `yes/no` binary counts match `a/(a+b)%`; **`BREV35000-070`** (`IC > 1.5 mg/mL`) prints `6/26 (25.7%)` vs `6/(6+26) = 18.75%`.
- **`PMC12944150.1`** (`37` parser FPs + `1` confirmed, `adjacent_respiratory_or_allergy`, *Tomography* 2026): `37/38` `R/L` counts match `(a+b)/N`; **`BREV35000-059`** (`Onodi Cell`) prints `2/3 (20%)` vs `25%`.
- **Additional standout confirmed findings:** `PMC11883075.1` (`8`: `Age B = -0.046` vs sign-flipped `OR = 1.05 [0.923–0.987]`; `Pneumoconiosis B = -2.984` vs `0.742 [1.298–1.847]`), `PMC11925275.1` (`7`, including `Asthma` covariate row `p = 0.003` vs `4.5e-5` and `Vaccination p = 0.182` vs `0.495`), `PMC11232315.1` (`6`: `(B/SE)²` vs `Wald`/`P`), `PMC12738962.1` (`6`: `1.35 [0.14–0.87]`, `1.38 [0.14–1.00]`), `PMC12366927.1` (`5`), `PMC12023381.1` (`5`: `2/2 [33%]`, `19/75 [23%]`, `11/26 [40%]`), `PMC13353085.1` (`5` T5 confirmed + `5` T2 `chi2`/`F` parser FPs), `PMC11287505.1` (`4`: dropped minus signs on `B`), `PMC12351332.1` (`3` confirmed, `2` benign: `564/6,697 [1.4%]` vs `8.42%`), `PMC12461231.1` (`3` `t_pairs`), `PMC12625768.1` (`3`: `27/36 [47.2%]` matching `17/36`), `PMC13578951.1` (`2`: `10×` shift on `B`), `PMC13777679.1` (`2`), `PMC11752931.1` (`2`: `P = 1.677, 1.808`), `PMC12321928.1` (`P = 1.8`), `PMC11188932.1` (`P = 1.139`), `PMC12217923.1` (`p = 1.1989`), `PMC12515860.1` (`p`/`r` swapped), and `PMC11293014.1` (`25.71 [11.48, 7.54]`).
- **Other parser false positives (`47`):** `PMC12708989.1` (`13`: M6→M1 `% change` under `"p Value"`), `PMC11667967.1` (`12`: Stata `logistic` OR + delta-method SE), `PMC12210793.1` (`12`: post-hoc values in `Pearson's r`), `PMC13353085.1` (`5`: `chi2`/`F` in `t`), `PMC13617601.1` (`3`: `F/M` ratios), `PMC12538732.1` (`1`), and `PMC13018934.1` (`1`).
- **Benign (`9`):** `PMC11660579.1` (`2`), `PMC12351332.1` (`2`), `PMC12007244.1` (`1`), `PMC12679295.1` (`1`), `PMC13506301.1` (`1`), `PMC13563351.1` (`1`), and `PMC13776488.1` (`1`, Firth profile-likelihood).
