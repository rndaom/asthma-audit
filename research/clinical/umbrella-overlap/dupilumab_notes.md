# Dupilumab Trial Overlap and Identical-Row Provenance in `PMC12162592` Fig 2

**Access date:** 2026-12-28
**Target umbrella review:** `PMC12162592` (`PMID 40520782`, `doi:10.3389/fmed.2025.1573596`, *Frontiers in Medicine* 2025), *"The efficacy and safety of biologics for patients with severe asthma: an umbrella review of systematic reviews and meta-analyses"*.
**Scope:** Primary-trial overlap, endpoint-verified vs. review-level rosters, effect-row and reference-level CCA (scenario-only), whole-trial proxy vs. subgroup/arm counts, and provenance of identical `(logRR, SE)` / `logRR` rows. Pooled umbrella recomputation and leave-one-out sensitivity are intentionally excluded.

---

## 1. Exact Mathematical Fingerprint of `PMC12162592` Fig 2

Across **27/27** rows of `PMC12162592` Fig 2 (`fmed-12-1573596-g002.jpg`), the plotted inputs match:
- `logRR == ln(printed 2-decimal RR)` (`27/27` within `< 0.0001`), and
- `SE(logRR) == (ln(CI_hi) − ln(CI_lo)) / (2 × 1.959964)` (`27/27` within `< 0.0005`).

Fig 2 assigns **`14` references across `26` rows plus `F2-17`** (`17` rows come from `Refs 25–28 and 30`).

---

## 2. Provenance of Identical `(logRR, SE)` and Key Agache / Supplement Checks

Full table: [`identical_rows_audit.csv`](identical_rows_audit.csv) (8 rows).

### 2.1 Same rounded summary row: `F2-20` `Lee (2022R)` and `F2-23` `Agache (2020R)a`

- **Fig 2 values:** Both rows print `logRR = −0.7765`, `SE(logRR) = 0.1147`, `RR = 0.46 [0.37; 0.58]`, weight `3.5%` each (`7.0%` combined).
- **Drug:** Reslizumab (not dupilumab).
- **Primary-text verification (`2026-12-28`):**
  - `Lee 2022R` (`PMC9171665`, Fig 2 subgroup `1.1.5`): single pooled publication `Castro 2015` (`PMID 25736990`), comprising **two separate trials**: `NCT01287039` (`245/244 = 489`) and `NCT01285323` (`232/232 = 464`; combined `477/476 = 953`). Unrounded `log[Rate Ratio] = −0.7695`, `SE = 0.1147` (`exp(−0.7695) = 0.4632`, rounds to `RR = 0.46 [0.37, 0.58]`).
  - `Agache 2020R a` (`all.14221`, Sfera OA PDF, **Table 7**, pp. 1036–1037): prints **`n = 1,059` (`3 RCTs`, refs 52–53: `Castro 2011` `n = 106` + `NCT01287039` `n = 489` + `NCT01285323` `n = 464`)**, `Rate ratio 0.46 (0.37 to 0.58)`. **Footnote `c`** states: *"The pooled effect of risk ratio was assessed at 15 wk,^52 and the rate ratio was evaluated at 52 wk.^53"* Conditional roster scenarios: **`2 vs 3` RCTs overall (`CCA = 66.67%`)**, or **`2 vs 2` RCTs for the 52-week rate (`CCA = 100.00%`)**.
- **Methodological caveat:** **An identical rounded estimate (`0.46 [0.37, 0.58]`) alone cannot prove identical inputs.**

### 2.2 Same `logRR = −0.8210`, different `SE`: `F2-09`, `F2-11`, `F2-14`

- `F2-09` `Zayed (2018)` (`Ref 19`, PubMed `PMID 30273510`, T&F HTTP 403): `0.44 [0.35; 0.55]` (`3.5%` wt); abstract prints typo `"0.35-0.055"` and reports 4 RCTs `N = 2,992` (`== 104 + 776 + 1,902 + 210`; full text unverified).
- `F2-11` `Agache (2020D)a` (`Ref 26`, `all.14221` Sfera PDF): `0.44 [0.32; 0.59]` (`2.5%` wt). **Primary-text correction:** `PMC12162592` Fig 2 is **CORRECT** — both **main Results 3.3.1 (p. 1027)** and **Table 4 (p. 1032)** print **`IRR 0.44 (0.32 to 0.59)`**, **`n = 1,712`**, **`3 RCTs` (`refs 42–44`: `Wenzel 2016`, `QUEST`, `VENTURE`)**. The earlier abstract (p. 1024) prints `0.43 (0.32 to 0.59)` — an internal abstract-vs-body inconsistency inside `all.14221`, not a `PMC12162592` transcription error.
- `F2-14` `Kyriakopoulos (2024D)` (`Ref 30`, `ERR-0238-2023.02.jpg` Fig 2a): `0.44 [0.32; 0.61]` (`2.4%` wt). Exacerbation plot **Fig 2a** includes **only 3 trials** (`QUEST 633/321 = 954`, `VENTURE 103/107 = 210`, `Wenzel 2016 156/158 = 314`; **total `1,478`**). **`Wenzel 2013` (`NCT01312961`, `52/52`) appears only in Fig 2b hospitalizations (`Insufficient data`)**, not in Fig 2a exacerbations.

### 2.3 Additional primary-text checks (`F2-06`, `F2-21`, `F2-17`)

- **`F2-06` (`Agache 2020O b`, `all.14235`, Ref 27):** **CORRECT** in `PMC12162592` Fig 2 — both Results 3.3.1 (p. 1047) and Table 3 (p. 1050) print **`IRR 0.56 (0.45–0.69)`**, **`n = 2,772`**, **`6` cited RCT sources (`refs 42, 44, 51, 54, 55, 68`) that may overlap** (`Ayres 2004` `ref 42` & `Niven 2008` `ref 55`). The abstract (p. 1044) prints `0.42–0.73` — an internal abstract-vs-body inconsistency inside `all.14235`, not a `PMC12162592` transcription error. Note **footnote `f` describes a pooled risk-ratio analysis at 24–28w and 48–52w (also citing `ref 63` `Vignola 2004` and listing `ref 68` `Lanier 2009` twice) rather than direct IRR proof**, and exact study weights cannot be determined from Table 3 alone.
- **`F2-21` (`Agache 2020M a`, `all.14221`, Ref 26):** Abstract (p. 1024), **main Results 3.3.1 (p. 1027)**, **AND Table 5 GRADE (p. 1033)** all print **`IRR 0.49 (0.38 to 0.66)`** (`n = 1,071`, `3 RCTs`, `refs 45–47`: `MUSCA 551 + SIRIUS 135 + MENSA SC/plc 385`), whereas `PMC12162592` Fig 2 prints `0.50 [0.38; 0.66]` (`0.01` difference; geometric midpoint `sqrt(0.38 × 0.66) = 0.5008`).
- **`F2-17` (`Jinfeng Li 2019`):** Unassigned in Fig 2, but `Data_Sheet_1.docx` **Table S4 (AMSTAR 2) row 13** lists `Jinfeng Li (2019)` (`Low`), aligning with Table 1 row 13 (`Li et al. (8)`, reslizumab, `PMID 27435534`); **S3A** repeats `RR 0.63 [0.53; 0.74]` in anti-IL-5/5Rα; **S4A/B** `FEV1 0.16 [0.10, 0.23]` and `ACQ −0.26 [−0.36, −0.16]` match published SMDs in `PMID 27435534`. Neutrally: class likely reslizumab, year label ambiguous (`2019` vs `2016/2017`), and `OR 0.46 -> RR 0.63` is plausible at baseline risk `~0.50`; no definitive claim of error is made.

---

## 3. Dupilumab Endpoint-Verified Overlap vs. Scenarios (`F2-08..F2-14`)

Full matrix: [`dupilumab_trial_matrix.csv`](dupilumab_trial_matrix.csv) (`7` rows × `4` primary RCTs = `28` rows). Generated by [`dupilumab_overlap_audit.py`](dupilumab_overlap_audit.py).

- **Combined Fig 2 weight of the 7 dupilumab rows:** `26.0%`.
- **Whole-trial randomized counts (proxies when subgroups/arms are used):**
  1. `NCT01312961` — `Wenzel 2013` (`PMID 23688323`, `N = 104`, 12w) — **absent** from all 6 endpoint-verified dupilumab exacerbation rows (only in `Kyriakopoulos 2024` Fig 2b hospitalizations; listed in `Xiong 2019` Table 1; inferred only in abstract-level `Zayed 2018`).
  2. `NCT01854047` — `Wenzel 2016` (`PMID 27130691`, `N = 776` randomized / `769` treated, 24w) — subset arms/subgroups used in `F2-10` (`623`), `F2-11` (part of `1,712`), `F2-13` (shared plc), `F2-14` (`156/158 = 314`), and `F2-08` (`769` + post-hoc `Weinstein 2018` `389`).
  3. `NCT02414854` — `Castro 2018 / QUEST` (`PMID 29782217`, `N = 1,902`, 52w) — `F2-12` (`Agache 2020D b`, `all.14235` Table 2) uses **QUEST only**: allergic asthma subgroup **`n = 1,083` (`721/362`, `Corren 2019/2020`, `PMID 31521831`: total serum IgE `≥30 IU/mL` & `≥1` perennial aeroallergen-specific IgE `≥0.35 kU/L`; non-allergic `n = 819`)**. `F2-14` uses `300 mg q2w` (`633/321 = 954`).
  4. `NCT02528214` — `Rabe 2018 / VENTURE` (`PMID 29782224`, `N = 210`, 24w, OCS-dependent).
- **Exact `Xiong 2019` (`F2-08`) Table 1 & Fig 9 arithmetic check:**
  - Table 1 printed counts sum exactly to **`3,369`**: `104` (`Wenzel 2013`) + `769` (`Wenzel 2016`) + `1,897` (`QUEST`: printed `631/313 + 632/321 = 944 + 953`, `5` below primary `1,902`) + `210` (`VENTURE`) + `389` (`Weinstein 2018`, `148 + 241`).
  - Using primary `QUEST = 1,902`: `104 + 769 + 1,902 + 210 + 389 = 3,374` (`+5` difference).
  - Excluding `Wenzel 2013` (`104`): `3,265` (printed Table 1 counts) / `3,270` (primary `QUEST`). Unique treated in Fig 9 (excluding duplicate `Weinstein 2018` `389`): `2,881` (primary) / `2,876` (printed). Note Fig 9 (`12931_2019_1065_Fig9_HTML.jpg`) is mislabeled as `"Fig. 8"` in `PMC6544936`'s body text.
- **Confirmed `Agache 2020D c` (`F2-13`, `all.14268`) internal total comparison:** Table 3 prints **`AER n = 2,735`** vs **`FEV1` analysis count `n = 2,577`** (not an established deduplicated AER `N`; difference `158` equals `Wenzel 2016` shared placebo; Methods 2.6 states SEs were adjusted for shared placebo). `Lee 2022D` (`F2-10`, Fig 2 `1.1.2`) also sums `1,674 + 1,061 = 2,735` (counting `Wenzel 2016` shared placebo `n = 158` in both arm totals; `2,577` unique).
- **CCA scenarios (strictly scenario-only; `dupilumab_overlap_audit.py`):**
  - **6 endpoint-verified rows (`F2-08, F2-10, F2-11, F2-12, F2-13, F2-14`, excl. HTTP-403 `Zayed 2018`):** `c = 6` rows (= `6` distinct references: `Refs 18, 25, 26, 27, 28, 30`), `r = 3` trials (`Wenzel 2016`, `QUEST`, `VENTURE`), `N = 16` occurrences -> **effect-row / reference-level CCA (scenario-only) = `13/15 = 86.67%` (very high)**. Summed endpoint-reported instances = `9,743` across the 5 rows printing an exact numeric total (`1` row `F2-08` missing total in Fig 9; using `3,265`/`3,270` gives `13,008`/`13,013` vs whole-trial proxy `2,888`).
  - **7-row sensitivity scenario adding abstract-only `F2-09` (`Zayed 2018`, `Ref 19`):** `c = 7` rows/refs, `r = 4` trials (adds `Wenzel 2013`), `N = 20` occurrences -> **effect-row / reference-level CCA (scenario-only) = `16/24 = 66.67%` (very high)**.

*Search-window note:* `Xiong 2019` (June 2018), `Zayed 2018/2019`, and all three `Agache 2020` papers (January 2019) predate the 2021 pediatric trial `VOYAGE` (`NCT02948959`). No claim is made regarding why `VOYAGE` is absent from later reviews.

---

## 4. Per-Source Access Status (`2026-12-28`)

- Full-text verified: `PMC12162592` (+ `Data_Sheet_1.docx` from PMC OA S3), `PMC6544936` (+ `Fig 9` JPEG), `PMC9171665` (+ `Fig 2` JPEG), `PMC11040390` (+ `ERR-0238-2023.02.jpg`), `all.14221` (Sfera PDF; Wiley HTTP 403), `all.14235` (Sfera & IRIS PDFs; Wiley HTTP 403), `all.14268` (Sfera PDF).
- Abstract-only (HTTP 403): `Zayed 2018/2019` (`PMID 30273510`, Taylor & Francis).
- Primary subgroup verified via PubMed E-utilities XML: `PMID 31521831` (`Corren 2019/2020`, `QUEST` allergic subgroup `n = 1,083`; direct HTML returned HTTP 203).

## 5. Reproduction

```bash
python3 dupilumab_overlap_audit.py
```

Generates `dupilumab_trial_matrix.csv` (`28` rows) and `identical_rows_audit.csv` (`8` rows).
