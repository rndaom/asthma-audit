# Full-Text Numerical Audit Review (Rows `35001..37500`: `18` Articles, `49` Items)

Check date: `2026-12-28`
Input: 1-based data rows `35001..37500` of [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv), yielding **18** unique flagged documents and **49** exact candidates (**35** `flags` + **14** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**49** rows, `REV35000-001`..`REV35000-049`, exact **25** columns matching `review-2500`–`review-32500`; `18/18` S3 OA `.1` XMLs `sha256_verified = true`; exact `49/49` closure; zero patient-identifying data).

## 1. Verdict Summary (`49` Items across `18` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **26** | `15` `direct_asthma`, `9` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **13** | `7` `direct_asthma`, `6` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **10** | `9` `direct_asthma`, `1` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **49** | Exact `49 / 49` closure (`35` `flags` + `14` `pairs`) |

**Document, version, notice, and overlap status (`18 / 18` articles):**
- Unique documents by relevance: `8` `direct_asthma`, `8` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad`. **14 / 18** documents carry at least one `confirmed_numerical_or_table_error` (`4` `direct_asthma`, `8` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad`). All **49 / 49** rows are rated `affects_conclusion = no` (including qualified `no_*` labels).
- **PMC version inventory (`18 / 18`):** All **18 / 18** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and **0 / 18** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices & overlaps:** **0 / 18** carry an erratum, expression of concern, or retraction in PubMed/Crossref records for the target article itself, and **0 / 18** overlap prior review or notice inventories.

## 2. Reporting Conflicts vs Reevaluation-Supported Conclusions

Where adjacent columns disagree, reevaluation identifies which cells conflict without attributing intent; absent raw data or software output, specific error mechanisms remain conditional hypotheses:

- **`PMC3919950.1`** (`REV35000-037..046`, `direct_asthma`, 10/10 confirmed `t_pairs`, SCIT RCT `N = 90`, `df = 88`): All 10 flagged cells in Tables III–V fail both two-sided and one-sided Student `t(df = 88)` bounds (e.g., Table IV baseline `t = 0.941` gives two-sided `p = 0.349` / one-sided `p = 0.175` vs printed `0.074`; Table V Year 1 `t = 0.818` gives two-sided `p = 0.416` / one-sided `p = 0.208` vs printed `0.073`; Table III Year 1 Day `t = 1.945` gives two-sided `p = 0.055` / one-sided `p = 0.028` vs printed `0.013`). Additionally, Table I prints identical `t = 0.074`, `P = 0.941` on both `Serum IgE` and `PEF value (%)`.
- **`PMC12878049.1`** (`REV35000-001..007`, `non_asthma_broad`, 6 parser FP, 1 confirmed): On 6 rows (`REV35000-001..006`), the parser shifted the `SE` column into `Beta` while `exp(Beta)` matches `OR`. On Table 5 `Poorer social support` (`REV35000-007`), printed `Beta = 0.10` conflicts with `OR = 2.71 (1.63–4.51)` (`ln(2.71) = 0.997`, consistent with a `1.00` typo).
- **`PMC3595660.1`** (`REV35000-025..026`, `adjacent_respiratory_or_allergy`, 2 confirmed): Table 6 prints `Eosinophils = -0.113 (-1.247 to -0.118)` and `Pack years = -0.259 (-0.162 to -0.076)` (both point estimates outside their printed CIs; standardized vs unstandardized mismatch remains an unconfirmed hypothesis without source output).
- **`PMC3432556.1`** (`REV35000-011`, `direct_asthma`, Table 3): `T. trichiura 1000–9999` prints `OR = 1.39 (1.61–11.9)`, `p = 0.765` — missing `0.` on `0.161` (`sqrt(0.161 × 11.9) = 1.384`).
- **`PMC4359599.1`** (`REV35000-047..048`, `adjacent_respiratory_or_allergy`, 1 confirmed, 1 benign): `Copper` (`REV35000-048`) prints negative `P = -0.05` (`t = 1.966`, `df = 203` gives `p = 0.051`); `IgG` (`REV35000-047`) `t = -0.039` (`p = 0.969`) is consistent with 1-dp truncation to `0.9`.

## 3. Additional Confirmed Errors (`12`), Parser FPs (`13`), and Benign Explanations (`10`)

- **Other confirmed errors (`12`):** `PMC3296721.1` (`1.98 [1.45–1.90]`), `PMC3298836.1` (`3/17 [29%]` vs `17.6%`), `PMC3342106.1` (`1.53 [1.13–1.08], p = 0.006*`), `PMC3487817.1` (`2`: `22/65 [32%]` vs `33.8%`, `5/25 [52%]` vs `20.0%`), `PMC3523147.1` (`2`: `97/182 [54%]` vs `53.3%`, `159/182 [88%]` vs `87.4%`), `PMC3530490.1` (`BMI` `b = +0.001, t = -0.215`), `PMC3804463.1` (`13/73 [19.2%]` vs `17.8%`; `14/73 = 19.2%`), `PMC3888625.1` (`HR = 0.88 [0.92–0.97], p = 0.017`), and `PMC6733431.1` (`RR = 0.22 [0.5–0.91]`, missing `0` in `0.05`).
- **Parser false positives (`13`):** **`PMC12878049.1`** (`6` column-shifted `SE` cells noted above) and **`PMC3706625.1`** (`7/7` Table 8 rows pairing standardized `beta` with unstandardized `SE`, while printed `t` and `p` match).
- **Benign (`10`):**
  - **`PMC3605255.1`** (`5/5`, sum-to-zero / effect coding): Table 4 binary predictors reproduce `exp(2b)` and `exp(2[b ± 1.96·SE])` (`ICS regular`: `exp(2 × 0.4322) = 2.374 [1.506–3.740]`; `No education`: `1.653`; `No follow-up`: `1.726`), and 3-level ACT matches `b_ref = -(0.8778 + 0.2477) = -1.1255` (`Uncontrolled`: `exp(2.0033) = 7.413` vs `7.414`; `Partially controlled`: `exp(1.3732) = 3.948`).
  - **`PMC3672916.1`** (`3/3`, `t_pairs`): Table 1 caption explicitly specifies `(one-sided test)` (`miR-30e`: `t = 1.89, p = 0.032`; `miR-21`: `t = 1.75, p = 0.043`; `miR-215`: `t = 0.33, p = 0.37`).
  - **`PMC3441097.1`** (`1`: `290/301 = 96.346% -> 96.4%`, 2-step rounding) and **`PMC4359599.1`** (`1`: `IgG` noted above).
