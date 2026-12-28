# BIFF8 Continued-SST Resolution Note (`batch4000` Item `440` and `batch6000` Item `229`)

Access date of cached metadata and static checks: **2026-12-28**. All checks were executed offline against previously cached public *Allergy, Asthma & Immunology Research* supplementary `.xls` workbooks and sibling tables, with zero additional S3 downloads and zero macro or formula execution.

## Scope and Safe Parsing Method

During static screening, `research/supplements/content/static_cells.py` (`legacy()`) raised `ValueError: Unsupported continued strings` on exactly two selected workbooks:

- **`batch4000` item `440`:** `PMC11982639.1/aair-17-196-s007.xls` (*Supplementary Table S6*, 2025; `54,784` bytes; SHA-256 `76a9ab51936184a2b76fb9c582089c1b44227bfbc9eeafbf68b0ca70de490f72`, matching `research/supplements/batch4000/digests.csv`).
- **`batch6000` item `229`:** `PMC7984952.1/aair-13-450-s005.xls` (*Supplementary Table S3*, 2021; `50,176` bytes; SHA-256 `d5c91f35ba0b0c6c6d32d8578421c1838c75f7f156aff960819c03519c349d8e`, matching `research/supplements/batch6000/digests.csv`).

`research/supplements/remainder/continued.py` resolves BIFF8 Shared String Table (`SST`, opcode `0xfc`) records that span contiguous `CONTINUE` (`0x3c`) blocks by streaming bytes across chunk boundaries, handling rich-text/extended-data byte skips, and decoding continuation option flags (`0x00` Latin-1, `0x01` UTF-16LE). Only literal value records are read (`LABELSST` `0xfd`, `MULRK` `0xbd`, `NUMBER` `0x203`, `RK` `0x27e`); encrypted workbooks (`0x2f`) are rejected, and formulas/macros are never executed.

### Implementation Note on `continued.py`

In `continued.py:parse()`, `for i, (kind, b) in enumerate(lines):` ignores the inner `i += 1` increment when advancing past `CONTINUE` records. On both workbooks here this has no effect because each contains exactly one `SST` record and `CONTINUE` (`0x3c`) is ignored on subsequent loop iterations.

### Integrity and Aggregate-Data Verification

| Batch / Item | PMCID | File | Bytes / SHA-256 Match | Worksheets | Populated Cells (Dims) | Formula (`0x06`) / Encrypt (`0x2f`) | SST Record & Crossing String |
|---|---|---|---|---:|---:|---:|---|
| `batch4000` / `440` | `PMC11982639` | `aair-17-196-s007.xls` | `54,784` / exact match | `1` (`aair-17-196-s007`) | `522` (`89 × 8`) | `0` / `0` | `SST#354` blocks `[8224, 1009]`, `cstTotal=452`, `cstUnique=358`; only `string[356]` (footnote `R89C1`, `rich=15`, `ext=16`, UTF-16LE `0x01`) crosses `(0,6543)->(1,845)`. No other `CONTINUE` records. |
| `batch6000` / `229` | `PMC7984952` | `aair-13-450-s005.xls` | `50,176` / exact match | `1` (`aair-13-450-s005`) | `198` (`33 × 7`) | `0` / `0` | `SST#326` blocks `[8224, 677]`, `cstTotal=169`, `cstUnique=151`; only `string[150]` (footnote `R33C1`, `rich=27`, `ext=16`, UTF-16LE `0x01`) crosses `(0,6907)->(1,677)`. One non-SST `CONTINUE` (`#357`, after `0x4d` print settings). |

Both workbooks contain strictly aggregate summary tables with no patient-level rows.

## Summary of Findings (`biff8_checks.csv`)

Across `48` structured checks written by `biff8_checks.py` (`12` columns, uniform width): `10` `material`, `2` `cross_table_discordance`, `6` `minor`, `2` `method_note`, `2` `resolved`, `1` `info`, and `25` `pass`.

### 1. `batch4000` Item `440` — `PMC11982639`, *Supplementary Table S6* (`aair-17-196-s007.xls`, `N = 292`)

Title: *The Phenotypes of Asthma-Bronchiectasis Overlap: Clinical Characteristics and Outcomes* (*Allergy, Asthma & Immunology Research*, 2025). Source metadata cached at `research/supplements/batch4000/scratch/xml_meta/PMC11982639.1.json`. Note: the main article XML is not cached locally, so cross-checks use the cached abstract metadata and sibling tables `s006` (Table S5), `s008` (Table S7), and `s009` (Table S8).

**Material and cross-table findings:**

1. **`R47C4:C8` `FEV1/FVC (%)` — Internal total mean exceeds every cluster mean; summary ANOVA disagrees with `P < 0.001`:**
   - Reported Total: **`67.5 ± 15.3`**; clusters: `60.3 ± 15.5†‡` (`n=89`), `57.6 ± 14.1*` (`n=100`), `58.4 ± 22.0*` (`n=103`); printed `P < 0.001`.
   - Weighted pooled mean ± SD from the printed clusters (`N = 292`): **`58.71 ± 17.64`** (`diff = +8.79 pp` mean, `−2.34 pp` SD). Cross-table (qualified): sibling `s006` `R45` (ABO) prints **`61.6 ± 15.5`** (also above all three cluster means) and `s006` `R42` lists `No. for spirometry = 292`, whereas `s007` omits a spirometry-denominator row; full comparability requires confirming identical cohort/measurement windows from the uncached main text.
   - One-way ANOVA from the printed cluster summaries yields **`F(2, 289) = 0.574, p = 0.564`** (pairwise Bonferroni-adjusted Welch `p = 0.637, 1.000, 1.000`), disagreeing with printed `P < 0.001` and pairwise significance markers (`†‡`, `*`, `*`). Non-parametric rank tests on strongly skewed distributions cannot be ruled out without raw data, though spirometry is presented as `mean ± SD`.
2. **`R48C4:C7` `FEF25–75% predicted` — Internal total mean exceeds every cluster mean:**
   - Reported Total: **`41.6 ± 25.2`**; clusters: `31.4 ± 21.1†‡`, `21.8 ± 15.0*‡`, `18.1 ± 18.7*†`.
   - Weighted pooled mean ± SD (`N = 292`): **`23.42 ± 19.08`** (`diff = +18.18 pp` mean, `+6.12 pp` SD). Cross-table (qualified): sibling `s006` `R46` (ABO) prints **`31.1 ± 22.1`** (`+7.68 pp` above `23.42`, `−10.5 pp` below `s007` Total `41.6`), subject to the same omitted spirometry-denominator qualification above.
   - Overall summary ANOVA matches `< 0.001` (`F(2, 289) = 13.160, p = 3.39 × 10⁻⁶`). Cluster 2 vs Cluster 3 carries pairwise Bonferroni markers despite summary Welch Bonferroni `p ≈ 0.358` (method note: pooled-variance post-hoc or skew may differ).
3. **`R77C4:C7` `Anti-fungal medicine` — Internal count sum and percentage mismatch:**
   - Reported Total: **`24 (7.5)`**. Cluster counts sum to `2 + 5 + 14 =` **`21`** (`21/292 = 7.19%`), numerically matching sibling `s006` `R30` ABO (`21 [7.2]`, subject to the medication-window qualification below). Using `24` gives `24/292 = 8.22%` (`−0.72 pp` vs printed `7.5%`). Exact Fisher–Freeman–Halton (FFH) on `[2, 5, 14]/[89, 100, 103]` gives `p = 0.00732`, matching printed `0.007`.
4. **`R78C4` `Oral antibiotics` and `R79C4` `Intravenous antibiotics` — Qualified cross-table discordance vs `s006` (*Table S5*) and internal `0.24 pp` percentage mismatch:**
   - **Window/definition qualification:** `s006.xls` (*Table S5*) title explicitly specifies *"medication, and examination **during hospitalization**"*, whereas `s007.xls` (*Table S6*) title, `Medications` section header (`R71`), and footnote (`R89`) specify **no medication time window** (and list `Glucocorticoids` rather than `s006`'s `Oral`/`IV corticosteroids`, though `ICS`, `LABA`, `LAMA`, and `leukotriene modifiers` match identically across both tables). Cross-table comparability of antibiotic windows/definitions is therefore not established from the cached supplements alone.
   - `Oral antibiotics`: `s007` Total `206 (70.5)` (`58 + 66 + 82 = 206`, `206/292 = 70.55%`) vs `s006` `R31` ABO `168 (57.5)` (`+38` patients, `+13.0 pp`).
   - `Intravenous antibiotics`: `s007` Total `194 (66.2)` (`48 + 67 + 79 = 194`, `194/292 = 66.44%`, internal `−0.24 pp` vs printed `66.2%`) vs `s006` `R32` ABO `99 (33.9)` (`+95` patients, `+32.3 pp`). Note that the complement of `s006`'s `99/292` (`33.9%`) is `193/292` (`66.1%`), within one patient of `194`; whether indicator coding, time windows, or definitions differed cannot be verified without main text/raw data.
5. **Context cross-table label mismatch (`s006` `R40:R41` vs `s007` `R42:R43`):** `s007` labels `0.6 (0.3)` and `7.8 (3.6)` as `Monocyte`, while sibling `s006` prints those exact values under `Basophils`.

**Minor and method-note items (`s007`):**
- `R52C4` `Moderate–Severe`: `103 (35.5)` vs `103/292 = 35.27%` (rounds to `35.3%`, matching `R03C7`), yielding `64.7% + 35.5% = 100.2%`; `R52C8` P-value cell is blank.
- `R82C4` `Hospitalization expenditure (CNY)`: `12,224 (6,265)` vs `12,224 (6,562)` in both `s006` `R63` and `s008` `R24` (IQR digit transposition; `s006` `R64` prints `n=291` for cost estimates, while both `s007` and `s008` omit explicit cost-denominator rows).
- `R39C4:C7` `No. of eosinophils > 300 uL`: omits assay denominator row; printed `%` imply `Total=287`, `C1=89`, `C2=100`, `C3=101` (`sum=290`), vs `s006` `R33` (`286` blood-count assays).
- `R56C4:C7` `PCT > 0.05 ng/mL`: omits assay denominator row; `s006` `R49` (`n=250`) reconciles `73 + 83 + 94 = 250` and `36/250 = 14.40%`.
- `R10C8` `Family history of asthma` (`[4, 0, 7]/[89, 100, 103]`): printed `0.036` matches asymptotic Pearson `χ²(2) = 6.651, p = 0.03595` rather than exact FFH (`p = 0.01861`), whereas other sparse rows (`R14`, `R15`, `R17`, `R22`, `R77`, `R84`, `R86`) match exact FFH to 3 decimals.

**Passed checks (`s007`):** cluster totals (`89 + 100 + 103 = 292`); `FVC%` (`83.6` vs weighted `83.28`, ANOVA `p = 5.29 × 10⁻⁷`) and `FEV1%` (`64.3` vs weighted `64.25`, ANOVA `p = 2.19 × 10⁻¹⁰`); all other binary counts/percentages within `±0.05 pp`; sparse rows `R14`, `R15`, `R17`, `R22`, `R84`, `R86` exact FFH match to 3 decimals; abstract neutrophils `%` (`55.8 / 59.1 / 64.4`, `P < 0.001`) and hospital stay (`6.0 / 7.0 / 7.0`, `P = 0.004`) match `s007` directly, while abstract `FEV1%` (`79.1 / 67.5 / 50.1`) matches **medians** in `s009` (*Table S8*) rather than means in `s007`.

### 2. `batch6000` Item `229` — `PMC7984952`, *Supplementary Table S3* (`aair-13-450-s005.xls`, `N = 365`)

Title: *Hemopexin: A Novel Anti-inflammatory Marker for Distinguishing COPD From Asthma* (*Allergy, Asthma & Immunology Research*, 2021). Source metadata cached at `research/supplements/batch6000/scratch/xml_meta/PMC7984952.1.json`. Note: the main article XML is not cached locally, so cross-checks use the cached abstract metadata and sibling `s006` (*Table S4*).

**Material findings:**

1. **`R08C4:C6` `Current smoker** (n = 158)` — Percentages use wrong denominators:**
   - Footnote `**` defines this variable as *"Measured only in asthma participants"*. Column `n` values (`25 + 75 + 15 + 43 = 158`) match the header `n = 158`.
   - Printed `4 (3.6) (n = 75)`, `1 (3.9) (n = 15)`, `5 (5.8) (n = 43)` do **not** match asthma-only denominators (`4/75 = 5.33%`, `1/15 = 6.67%`, `5/43 = 11.63%`; diffs `−1.73`, `−2.77`, `−5.83 pp`). They closely track full-phenotype denominators (`4/112 = 3.57%`, `1/26 = 3.85%`, `5/86 = 5.81%`, vs `R03` counts `113, 26, 88`).
2. **`R08C7` `Current smoker**` P value — Includes non-asthma groups as `0`:**
   - Exact FFH on the 4 asthma-only columns `[0, 4, 1, 5]/[25, 75, 15, 43]` yields **`p = 0.255`** (Pearson `χ²(3) = 3.854, p = 0.278`).
   - Exact FFH on all 5 full-sample columns entering Controls and COPD as zero smokers `[0, 0, 4, 1, 5]/[71, 67, 113, 26, 88]` yields **`p = 0.0892`**, matching printed **`0.09`**.
3. **`R15C1` `ACQ score** (n = 154)` — Header `n` mismatch:** subgroup `n` values (`25 + 75 + 15 + 43`) sum to **`158`** (`4` more than header `154`).
4. **`R22C1` `Exacerbation history past 12 months (n = 321)` — Header `n` mismatch:** subgroup `n` values (`67 + 112 + 26 + 88`) sum to **`293`** (`28` fewer than header `321`; note abstract total disease `N = 141 + 127 + 54 = 322`).
5. **`R09C6` `Ex-smoker` (Pauci-granulocytic):** prints `65 (74.1) (n = 87)`, whereas `65/87 = 74.71%` (`−0.61 pp`) and `65/88 = 73.86%` (`+0.24 pp`); neither yields `74.1%`.

**Minor items (`s005`):**
- `R05C5` `Female sex` (Mixed granulocytic): `14 (53.9)` vs `14/26 = 53.85%` (`+0.054 pp`, rounds to `53.8%`).
- `R11C6` `ICS use` (Pauci-granulocytic): `81 (92.1)` vs `81/88 = 92.05%` (`+0.055 pp`, rounds to `92.0%`).
- `R06C2:C6` `Age (yr)`: formatted as `median (min–max)` while footnote `R33` only documents `median (Q1, Q3)`.

**Passed checks (`s005`):** `R03` sample total `365` (`28` fewer than abstract total `393`, consistent with sputum availability; cf. `s006` `R03` total `346`); all `18` remaining header-`n` rows match subgroup `n` sums (`R7–R14`, `R17–R21`, `R28–R32`); `χ²` P values for `R05` (`0.838` vs `0.84`), `R09` (`< 0.0001`), `R11` (`0.129` vs `0.12`), `R28` (`0.155` vs `0.19`); one-way ANOVA F-tests for `R13` (`F(3,236) = 0.891, p = 0.446` vs `0.45`), `R17` (`p = 7.17 × 10⁻²⁹`), `R18` (`p = 3.59 × 10⁻⁹`), `R19` (`p = 6.24 × 10⁻²⁴`), and `R29` (`p = 1.38 × 10⁻²⁶`), all matching `< 0.0001`.

## Ordinary Explanations and Caveats

- Manual table assembly, copy-pasting between cohort drafts (e.g., total vs ABO-only or un-updated rows), spreadsheet formula/denominator mismatches (e.g., dividing asthma-only counts by total phenotype `N`), differing medication/measurement time windows across supplements (`s006` states *"during hospitalization"*; `s007` and `s008` omit that qualifier and several explicit denominator rows), digit transpositions (`6,265` vs `6,562`), and mixing exact FFH with asymptotic `χ²` or rounded displays can produce all observed patterns. No claim is made that any paper's clinical outcomes or main conclusions changed, and no inference about intent is made.
- Main-article XML/PDF files for `PMC11982639` and `PMC7984952` are not cached locally in `batch4000/` or `batch6000/`; verifying whether the main texts cite corrected figures or errata requires separate full-text retrieval.
- Parametric ANOVA and pairwise Welch checks from printed `mean ± SD` assume approximate normality and cannot reproduce non-parametric Kruskal–Wallis or post-hoc rank tests if applied to skewed variables without raw data.
- Item `229` `R08` percentages (`3.6%`, `3.9%`, `5.8%`) approximate full-phenotype denominators (`112`, `26`, `86`) rather than `R03` (`113`, `26`, `88`), leaving minor uncertainty about the exact intermediate spreadsheet denominators used.

## Reproduction

From the repository root (offline, stdlib only, no bytecode written to sibling directories):

```bash
python3 -B research/replications/korean-supplements/biff8_checks.py
```

If the cached workbooks under `research/supplements/batch4000/scratch/` or `research/supplements/batch6000/scratch/` are absent, the script prints the exact missing repository-relative paths and exits cleanly with status `0` without making network requests.
