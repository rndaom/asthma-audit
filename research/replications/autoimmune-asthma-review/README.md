# Replication and Table Audit: `PMC11450442` and `PMC11982636`

**Access date:** 2026-12-28
**Scope:** Full main-table, supplementary-workbook, and prose cross-checks for two *Allergy, Asthma & Immunology Research* articles flagged in `research/supplements/batch10000/`:
1. **`PMC11450442`** (`PMID:39363768`, `DOI:10.4168/aair.2024.16.5.490`, 2024;16(5):490): main `Tables 1–3` + `aair-16-490-s001.xls` through `s004.xls` + Abstract/Results/Discussion/Conclusions.
2. **`PMC11982636`** (`PMID:40204510`, `DOI:10.4168/aair.2025.17.2.271`, 2025;17(2):271): main `Tables 1–3` + `aair-17-271-s001.xls` + Abstract/Results/Discussion.

**Files:** [check_autoimmune_review.py](check_autoimmune_review.py), [table_checks.csv](table_checks.csv), [alternative_explanations.csv](alternative_explanations.csv), [notices_and_citations.csv](notices_and_citations.csv).

## 1. `PMC11450442` (Early-Life Wheezing and Childhood Autoimmune Diseases)

### `s002.xls` (`Supplementary Table S2`) Findings

- **Polymyositis/dermatomyositis (`R22`, `R22 C5 aHR = '-'`):**
  - Exposed (`C3`): prints `40/49.1 (0.29)`, whereas `40 / 49.1 = 0.8147` (PY `±0.05` band `[0.814, 0.815]`, `diff = -0.5247`). `0.29` matches unexposed PM/DM (`14 / 49.2 = 0.2846`).
  - Unexposed (`C4`): prints `14/49.2 (0.75)`, whereas `14 / 49.2 = 0.2846` (band `[0.284, 0.285]`, `diff = +0.4654`). `0.75` matches adjacent `R21` SLE unexposed (`37 / 49.1 = 0.754`).
  - Neither rate appears in Abstract, Results prose, or Conclusions.
- **Guillain-Barré syndrome (`R43 C3`, newly identified, `aHR = '-'`):** prints `15/49.1 (0.26)`, whereas `15 / 49.1 = 0.3055` (band `[0.305, 0.306]`). `0.26` matches row below `R44` Myasthenia gravis (`13 / 49.1 = 0.2648`).
- **IgA nephropathy (`R53 C3`):** prints `443/48.7 (9.82)`, whereas `443 / 48.7 = 9.0965` (band `[9.087, 9.106]`, `diff = +0.7235`). A denominator giving `9.82` would be `45.11` (outside the `48.2–49.2` range of all rows in `s002.xls`); a numerator would be `478`. The crude IRR using `9.097 / 7.82 = 1.163` matches `aHR = 1.152 (1.002–1.325)` (vs `9.82 / 7.82 = 1.256`), indicating `9.82` is an isolated rate typo.
- **Additional minor `s002.xls` rate mismatches:** `R51 C4` Acute rheumatic fever/chorea unexposed (`19/49.1`: printed `0.41` vs `0.3870`, `aHR = '-'`); `R38 C4` Any nervous disease unexposed (`83/49.1`: printed `1.68` vs `1.6904`, `aHR = 1.212 [0.906–1.622]` NS).
- **Sjögren's syndrome (`R24 C5`):** `aHR = 1.668 (0.982–2.333)` (`1.579×` log-CI asymmetry; log-symmetric upper `2.833`; linear midpoint `1.6575`). The implied `SE_log = 0.2207` is narrower than the unadjusted two-group Poisson `SE = sqrt(1/39 + 1/23) = 0.2629`, consistent with either a `2.833 → 2.333` digit typo or a linear-scale CI display. Already non-significant (`0.982 < 1.0`) and not cited in prose.
- **Juvenile idiopathic arthritis (`R11 C5`; repeated verbatim in Results prose):** `aHR = 1.235 (1.084–1.452)` (`1.241×` log-CI asymmetry; log-symmetric upper `1.407`; `SE_log = 0.0746` vs two-group Poisson `SE = 0.0658`). Remains statistically significant (`>1.0`) under both bounds; non-Wald/bootstrap CI vs digit typo cannot be distinguished without model output.
- **`s001.xls`, `s003.xls`, `s004.xls`:** All percentages in `s001.xls` (`<=0.02 pp`) and all incidence rates in `s003.xls`/`s004.xls` fall within the `±0.05` PY rounding band.

### Main Tables (`Tables 1–3`) Cross-Checks

- **`Table 1` (`Outpatient visits ≥10/year`, Unexposed):** prints **`28,907 (54.10)`** — `16,052 + 28,907 = 44,959` (`+10,000` digit typo for **`18,907`**; `18,907 / 34,959 = 54.08%`).
- **`Table 2` (`All`, repeated in Abstract as `1.15 [1.09–1.23]`):** `aHR = 1.147 (1.091–1.230)` (`1.396×` log-CI asymmetry; symmetric upper `1.206`); significance intact (`1.091 > 1.0`).
- **`Table 2` (`Residence area at birth`):** `18,309 + 13,043 + 3,597 = 34,949` (`-10` vs `34,959`; no `Missing` row; `Seoul/metropolitan` is `18,304` in `Table 1` vs `18,309` in `Table 2`, `+5`, alongside `15` exposed missing in `Table 1`). `Rural` prints `1.134 (0.936–1.334)` (linear midpoint `1.135`, NS).
- **`Table 3` (`Asthma` diagnostic code):** prints **`1.171 (1.009–1.248)`** — **`2.338×` log-CI asymmetry**; symmetric lower bound is **`1.099`**, consistent with a `1.099 → 1.009` single-digit typo (cf. `s003.xls` independent asthma cohort `1.159 [1.079–1.245]`).
- **`Table 3` header & sum:** header prints `Matched unexposed group (n = 34,969)` (`+10` typo for `34,959`); `Duration ≥ 6 days` prints `n = 16,648` (`18,310 + 16,648 = 34,958`, `-1` vs `s001.xls` `16,649`).

### Impact on `PMC11450442` Conclusions

Main headline findings (`aHR = 1.15` for any autoimmune disease; elevated JIA, Kawasaki, HSP, psoriasis, ITP, IgA nephropathy) retain their direction and significance, while `s002.xls` contains adjacent-row/column rate swaps (`PM/DM`, `GBS`) and isolated typos (`IgA 9.82`, `Table 1 28,907`, `Table 3 1.009` and `34,969`).

## 2. `PMC11982636` (Korean Allergen Immunotherapy Practice Survey)

### `s001.xls` (`Supplementary Table`) Findings

- **Leukotriene antagonist (`R7 C3`, `Cluster or rush`, `n = 48`):** prints **`10 (10.8)*`** vs **`10/48 = 20.83%`** (`-10.03 pp`). Exact comparison against Conventional (`1/38 = 2.63%`) yields `Pearson χ² = 6.30 (p = 0.0121)`, `Yates p = 0.0289`, and **`Fisher exact p = 0.0196`**, matching the printed `* P < 0.05`. A hypothetical count of `5/48 (10.42%)` yields `Fisher p = 0.2216` (NS), confirming `10` is the count and `10.8` is a typo for `20.8`. Qualitative Results text ("significantly higher") holds.
- **SLIT premedication denominator (`R5 C4 / R9 C4`):** `s001.xls` lists header `n = 74` alongside `28 (38.4)` and `45 (61.6)` (`28/73 = 38.36%`, `45/73 = 61.64%`). **Main `Table 3` footnote `‡Total n = 73` explicitly discloses the missing response** (`28/73 [38.4]‡`). SLIT vs Conventional tests are non-significant (`p ≥ 0.16`) under both `n = 73` and `n = 74`.

### Main Tables (`Tables 1–3`) and Prose Cross-Checks

- **`Table 1` (`2009` `Otolaryngology`):** prints `30 (32.4)` vs `30 / 145 = 20.69%` (copied `32.4%` from `Pediatrics 47/145 = 32.41%` directly above; 2009 specialty percentages sum to `111.8%`). `2017` `Age` percentages divide by `141` (2 undisclosed missing from `143`).
- **`Table 3` (`2022` `Adverse reactions during SLIT`; repeated in Abstract & Results):** prints `Local reaction 37/74 (63.8)` and `Systemic reaction 21/74 (36.2)`. Percentages divide by **`58`** (responders reporting adverse reactions: `37/58 = 63.79%`, `21/58 = 36.21%`), not `74` (`50.0%` and `28.4%`). Abstract and Results cite `36.2%` without clarifying the `n = 58` denominator.
- **`Table 3` (`2022` `Fungus` SCIT):** prints `10 (4.7)` vs `10 / 255 = 3.92%` (copied `4.7%` from adjacent `2017` `10 / 213 = 4.69%`).
- **`Table 3` (`2022` `≥ 5` mixed allergens; Abstract & Discussion):** `36 / 86 = 41.86%`; Table 3 and Abstract print `42.8%`, while Discussion prints `42.5%`.
- **Results prose:** writes `"SCIT: 51 [59.3%] vs. SCIT: 28 [38.4%]"` (`SLIT` mislabeled `"SCIT"`) and `"SCIT: 12 [14.1%]"` (`12/86 = 13.95%`, vs `12/85 = 14.12%`).

## 3. Notices, Citations, and Limits ([notices_and_citations.csv](notices_and_citations.csv))

- **`PMC11450442` (`PMID:39363768`):** `0` corrections, expressions of concern, or retractions in PubMed, CrossRef (`update-to/updated-by: None`, `1` citation), or OpenAlex (`is_retracted: False`, `1` citation). The OpenAlex citing-works listing returned `HTTP 429` on `2026-12-28`, so the single citing article's text could not be inspected. PubMed `citedin` returns `0`.
- **`PMC11982636` (`PMID:40204510`):** `0` corrections, expressions of concern, or retractions; `0` citations in PubMed, CrossRef, and OpenAlex on `2026-12-28`.
- **Limits:** Original patient-level data and statistical model outputs are unavailable publicly, so exact adjusted CIs (`JIA`, `Sjögren's`, `Table 2 All`, `Table 3 Asthma`) cannot be recomputed beyond unadjusted bounds and symmetry diagnostics. No inference of intent is made.

## 4. Reproducibility

Run the standalone stdlib script from a clean copy with no `scratch/` directory:

```bash
python3 -B research/replications/autoimmune-asthma-review/check_autoimmune_review.py
```
