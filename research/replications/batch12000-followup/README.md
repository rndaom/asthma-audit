# Follow-Up Verification: `PMC8563101`, `PMC10186125`, and `PMC10442585`

This folder documents bounded, read-only follow-up checks on three open-access articles flagged in [flags.csv](../../supplements/batch12000/flags.csv) (`2026-12-28`). All workbook coordinates below are true 1-based Excel coordinates matching `static_cells.legacy()` and [flags.csv](../../supplements/batch12000/flags.csv). Findings record observed numerical and reporting discrepancies only, without inferring intent.

## Files

- [check_batch12000_followup.py](check_batch12000_followup.py): standalone Python 3 standard-library script with embedded source values (no `scratch/` dependency) that reproduces all three CSVs deterministically. Accepts `--out DIR`.
- [table_checks.csv](table_checks.csv): 60 checks across main XML tables, prose, and supplementary `.xls` workbooks (11 columns).
- [alternative_explanations.csv](alternative_explanations.csv): 33 quantitative hypothesis checks comparing candidate explanations (10 columns).
- [notices_and_citations.csv](notices_and_citations.csv): 3 target notice summaries, 1 related preprint record, and 31 PubMed-indexed citing articles (17 columns).

Reproduce in any isolated directory:

```bash
python3 -B check_batch12000_followup.py --out /path/to/out
```

## Summary of Findings

### 1. `PMC8563101` (`PMID:34786372`, `DOI:10.5415/apallergy.2021.11.e42`, *Asia Pac Allergy* 2021;11:e42)

- **Main finding (`apa-11-e42-s001.xls`, `R14C6–R23C6`, `SCCA2`):** While all 10 `SCCA1` rows (`R4C6–R13C6`) match `10^|C3|` (`RMSE = 0.0387`, `log10` OLS slope `0.9970`, intercept `+0.0032`), none of the 10 `SCCA2` rows match `10^|C3|` (`RMSE = 5.9971`, residuals up to `+10.41`). Instead, `SCCA2` column `C6` matches **`10^|CI_lo|`** (the back-transformed lower 95% CI bound in `C4`):
  - All 10 `SCCA2` rows vs `10^|CI_lo|`: `RMSE = 0.1439` (vs `5.9971` for `10^|C3|`, `10.0963` for `10^|CI_hi|`, `16.8085` for `exp(|C3|)`, `17.5863` for `2^|C3|`).
  - Excluding `R18` (`BA vs. AR`, which has positive `C3 = +0.05`, `95% CI −0.07 to 0.17`, `p = 0.7893`, printed `C6 = 1.0`), the remaining 9/10 rows match `10^|CI_lo|` within `±0.30` (ratios `0.982–1.033`, `log10` OLS slope `0.9990`, intercept `+0.0017`, `RMSE_log10 = 0.0057`). For example, `R23` (`AD 1 vs. AD 2`) prints `20.0` vs `10^|−1.30| = 19.95` (vs `10^|−1.14| = 13.80`).
  - Adding each pair's Tukey half-width (`0.08–0.17` in `log10`, `max |log10(C6) − |C3| − hw| = 0.014` across the 9 rows) accounts for all 7 multiplicative-transitivity breaks (`1.22–1.43×`) in `SCCA2` `C6` without invoking a single constant multiplier.
- **Prose unit and column mismatch:** Results prose writes: *"The differences in their geometric means were 6.6 ng/mL for SCCA1 and 20.0 ng/mL for SCCA2."* Column `C6` reports dimensionless geometric mean ratios (fold changes), not arithmetic differences in ng/mL, and `20.0` corresponds to `10^|CI_lo|` (`19.95`) rather than the point estimate `10^|−1.14| = 13.80`.
- **Additional main-table check (`Table 1`, `AR group`, `n = 181`):** Comorbidity `Allergic rhinitis (AR)` prints `65 (100)` (`65/181 = 35.9%`). The adjacent `AD group 1` (`n = 129`) prints `65 (50)`.
- **Consistent items checked:** `apa-11-e42-s002.xls` age-weighted healthy GMs (`0.927` vs `0.93`; `0.632` vs `0.63`) and `±2SD` log symmetry (`|asymmetry| ≤ 0.0091`); `Table 2` PPV/NPV against volunteer `AD 1` prevalence (`129/547 = 0.2358`, within `±0.006`).
- **Impact on conclusions:** Main qualitative conclusions (higher SCCA1/SCCA2 in AD groups than in healthy/BA/AR, `p < 0.0001`, and ROC AUCs in `Table 2`) rest on ANOVA/Tukey p-values and ROC analysis rather than `C6`, so they are unaffected. The quoted `20.0 ng/mL` comparison overstates the `AD 1 vs. AD 2` geometric-mean ratio (`13.8×`) by `44.9%` and mislabels its units.

### 2. `PMC10186125` (`PMID:37075795`, `DOI:10.4168/aair.2023.15.3.348`, *Allergy Asthma Immunol Res* 2023;15(3):348)

- **`aair-15-348-s001.xls`, `R9C10` (`Total HC Total`):** Printed `0.96 ± 0.8`. Main `Table 1`, Abstract, Results prose, and pooled sex-stratified SD (`0.0839` from `0.97 ± 0.07`, `n = 284` and `0.95 ± 0.09`, `n = 515`) confirm `0.96 ± 0.08` (dropped zero).
- **`aair-15-348-s001.xls`, `R4C6` (`19–39 NC Female`):** Printed `0.97 ± 0.54` (neighbors `Male 0.99 ± 0.03`, `Total 0.98 ± 0.04`). Pooled variance cannot reconcile `SD = 0.54` with `Total SD = 0.04` (even allowing `≤ 0.045`) unless female share in `19–39 NC` is `≤ 0.35%`; at the cohort female share (`64.5%`), `SD = 0.54` yields `Total SD = 0.4342`, whereas `0.04` yields `0.0381` and `0.05` yields `0.0451`. Consistent with a decimal/digit typo.
- **`aair-15-348-s002.xls`, `R23C3:C5` (`Duration of cough, mon`):** Printed `34.6 ± 5.2` (newly referred CC, `n = 137`) vs `54.1 ± 13.7` (RUCC, `n = 63`), `P = 0.107`. Methods specifies `mean ± SD` and Student's t-test, which under SD yields `t = −14.566, P = 3.81e-33` (Welch `P = 7.80e-17`). Treating `5.2` and `13.7` as **SE** in the Student's t-test reproduces `P = 0.107` to three decimals: `t = −1.621, df = 198, P = 0.1067` (using `R24/R25` sums `n = 135, 62`: `t = −1.621, df = 195, P = 0.1066`). Welch under SE gives `P = 0.1870`. Non-parametric skew tests cannot be evaluated without raw data. These duration values do not appear in the main text or main tables.
- **`aair-15-348-s002.xls`, minor items:** `R11C3:C4` (`Asthma`): `8 (5.8)` vs `14 (22.6)` (`14/62 = 22.58%`, 1 missing RUCC record omitted from footnote `*`; Fisher exact `P = 0.001` matches printed); `R36C4` prints bare `0.0` instead of `0 (0.0)`; `R38C3:C5` (`100/135 = 74.1%` vs `47/61 = 77.05%`, rounded `77.1%`; Fisher exact `P = 0.7238` matches printed `0.724`); `R51C3` prints `0.83 ± 0.14` while Results prose prints `0.84 ± 0.14` (`P = 0.023`; both yield `P < 0.05`).
- **`aair-15-348-s003.xls`:** Caption `R1C1` reads `"laboOAratory"`.
- **Additional main-table checks:**
  - `Table 1`: adjacent comorbidity rows `Hypertension` (`51/198` vs `256/800`, printed `P = 0.521`, computed Pearson `χ² = 0.088`) and `Diabetes mellitus` (`19/199` vs `89/800`, printed `P = 0.088`, computed Pearson `χ² = 0.521`) have exactly swapped p-values.
  - `Table 1` `EQ-VAS` (`0–100` scale): `63.7 ± 18.0` (`n = 200`), `77.5 ± 57.6` (`n = 800`), `77.5 ± 36.8` (`n = 799`), printed `P = 0.005`; one-way ANOVA from rounded summary stats gives `F = 8.008, df = (2, 1796), P = 0.00034`. The wide NC/HC SDs on a `0–100` scale are not explained in the text.
  - `Table 2`: `IHD` (`β = −0.045`, printed `−0.083 to 0.009`, `P = 0.020`) and `Stroke` (`β = −0.079`, printed `−0.126 to 0.031`, `P = 0.001`) appear to omit minus signs on the upper 95% CI bounds (negating them gives symmetric midpoints `−0.046` and `−0.0785`).
  - `Table 4` (`Others`): prints `0.88 ± 0.80` vs `0.82 ± 0.14`, `P = 0.174`; `0.80` is unusually large on the EQ-5D index scale, though subgroup `n` is not tabled.
- **Impact on conclusions:** Core primary conclusions (lower EQ-5D index in CC vs NC/HC and in RUCC vs newly referred CC, plus regression determinants) are unaffected by the `s001` dropped zero, `R4C6`, `R23` SD/SE mismatch, or `Table 2` CI sign omissions. The `Table 1` p-value swap affects only the bivariate comparison annotations for hypertension and diabetes.

### 3. `PMC10442585` (`PMID:37614337`, `DOI:10.35371/aoem.2023.35.e26`, *Ann Occup Environ Med* 2023;35:e26)

- **`aoem-35-e26-s007.xls`, `R4C9` (`Machine`, `Female`):** Prints `No. = 2`, `% = 2.6` vs `2/2 = 100.00%` (`−97.40 pp`). Main `Table 1` row `Specialized construction`, column `Female (n = 78)` prints literally `2 (2.6)` (`2/78 = 2.564%`). Sibling rows `R5` and `R6` inside `s007.xls` correctly divide by `n = 2` (`1/2 = 50.0%`), matching a cross-table copy of `2.6%` from `Table 1`.
- **Cohort count swap (`Table 1` vs `s004.xls`/`s005.xls`):** `Civil engineering` is `142 (137 M, 5 F)` in `Table 1` vs `143 (138 M, 5 F)` in `s004.xls` (`+1 M`); `Plant` is `72 (66 M, 6 F)` in `Table 1` vs `71 (65 M, 6 F)` in `s005.xls` (`−1 M`). Total cohort cancels identically to `1,027 (949 M, 78 F)`.
- **Minor items:** `s005.xls` `R21C1` footnote `a` repeats `n = 71` (table total) instead of `Others n = 14`; `s006.xls` `R7C1` footnote `a` repeats `n = 29` instead of `Others n = 2`; `s007.xls` prints `0.85%` on 6 single-count rows (`R21, R22, R24, R25, R29, R30`, `C5/C7`) where `1/120 = 0.833%` (other 15 single-count rows print `0.8%`; `1.7%/2 = 0.85%`); `Table 1` `Age 60–69 Female` prints `42 (53.4%)` vs `42/78 = 53.85%` (`−0.45 pp`).
- **Consistent items checked:** All 14 disease rows × 3 sex strata in `Table 2` reconcile identically (event sums, person-year sums, and `IR = 1000 × events / PY` within rounding).
- **Impact on conclusions:** Main conclusions on occupational disease incidence rankings (`Table 2` and `Table 3`) are unaffected by the `s007.xls` `R4C9` copied percentage, footnote counts, rounding differences, or the `±1` male count swap between `Civil engineering` and `Plant`.

## Public Notices and Downstream Citations (`2026-12-28`)

No retractions, errata, or expressions of concern were listed in PubMed (`CommentsCorrections`), CrossRef (`update-to`/`updated-by`), or OpenAlex (`is_retracted = False`) for any of the three articles on `2026-12-28`.

| Target | Citation counts (`PM / CR / OA`) | PubMed citing XMLs (`HTTP 200` on S3) | Flagged numbers repeated in citing contexts |
| --- | --- | --- | --- |
| `PMC8563101` | `4 / 12 / 14` | `4 / 4` | `0 / 4` |
| `PMC10186125` | `24 / 24 / 25` | `18 / 24` (`6` without PMCID) | `0 / 18` (`PMC11139303` quotes correct `0.96 ± 0.08`) |
| `PMC10442585` | `3 / 4 / 6` | `3 / 3` | `0 / 3` |

`PMC8563101` has a CrossRef `has-preprint` link to `10.21203/rs.3.rs-83731/v1` (posted `2020-10-01`, `is-referenced-by-count = 0`). Full details for all 31 PubMed-indexed citing papers are in [notices_and_citations.csv](notices_and_citations.csv).

## Limits

- `PMC10186125`: 6 of 24 PubMed-indexed citing articles had no PMCID and were checked via PubMed abstracts only (no flagged numbers appeared). One PMC XML (`PMC11551855`) listed `PMC10186125` as reference `C9` without an inline body `<xref>` tag pointing to `C9`.
- CrossRef and OpenAlex report slightly higher total citation counts than PubMed `elink` (by `1–10` records per paper); non-PubMed citing records were not fetched because OpenAlex list endpoints were not queried.
- Individual-level data were unavailable, so non-parametric tests (e.g., `s002.xls` `R23`), age-by-sex counts (`s001.xls` `R4C6`), and subgroup `n` (`Table 4` `Others`) could not be independently recomputed.
- `PMC10442585` `aoem-35-e26-s001.xls` and `s002.xls` were excluded in [status.csv](../../supplements/batch12000/status.csv) as non-quantitative definition/equipment lists and were not re-audited.
- Preprint `10.21203/rs.3.rs-83731/v1` was checked via CrossRef metadata only; full preprint text was not fetched.
- This review covers only the three named articles and their cached tables/workbooks; it makes no claim regarding unexamined figures, other supplements, or other records in the source corpus.
