# All-Biologics Trial Overlap, Endpoint Verification, and CCA Scenarios (`PMC12162592` Fig 2)

**Access date:** 2026-12-28
**Target umbrella review:** `PMC12162592` (`PMID:40520782`, `doi:10.3389/fmed.2025.1573596`, *Frontiers in Medicine* 2025).
**Scope:** Primary-trial overlap, endpoint-verified contributors (separating weighted from zero-weight plotted rows) vs. review-level trial rosters, effect-row vs. reference-level CCA (Pieper et al. 2014, **scenario-only**), whole-trial randomized proxies vs. subgroup/arm counts, internal repeated cohorts/shared placebos, and reference accounting across all 27 rows (`F2-01..F2-27`) of Fig 2. Pooled umbrella recomputation and leave-one-out sensitivities are excluded.

---

## 1. Exact Reference & Row Accounting

- **Inventory:** [`fig2_reviews_inventory.csv`](fig2_reviews_inventory.csv) — `27` Fig 2 rows (`99.8%` summed rounded weight):
  - **`14 assigned references across 26 rows plus F2-17`** (`F2-17` is unassigned in Fig 2 / Table 1 name column, linked to `Data_Sheet_1.docx` Table S4 row 13).
  - **`17 rows for refs 25–28 and 30`**: `Ref 25` (`Lee 2022`: `4`), `Ref 26` (`Agache 2020` `all.14221`: `5`), `Ref 27` (`Agache 2020` `all.14235`: `3`), `Ref 28` (`Agache 2020` `all.14268`: `1`), `Ref 30` (`Kyriakopoulos 2024`: `4`). Remaining `9` assigned references contribute `1` row each (`9 + 17 = 26`, plus `F2-17` = `27`).
- **Evidence scope across 27 rows:**
  - **`19` full-text endpoint-verified rows** (`7` unique refs: `Refs 18, 22, 25, 26, 27, 28, 30`).
  - **`4` abstract-arithmetic rows** (`F2-01`, `F2-04`, `F2-09`, `F2-26`; full text HTTP 403/503).
  - **`3` unverified paywalled/unavailable rows** (`F2-03`, `F2-15`, `F2-16`).
  - **`1` supplement-linked ambiguous attribution** (`F2-17`, neutral reslizumab match).
- **Trial matrix:** [`all_biologics_trial_matrix.csv`](all_biologics_trial_matrix.csv) — `94` rows (`19` cols incl. `endpoint_weight_pct` & `is_zero_weight_row`). Missing numeric totals/weights use **`NA`** (never `0`).
- **Metrics table:** [`overlap_metrics.csv`](overlap_metrics.csv) — `40` rows separating **`confirmed_primary_fact`** from **`scenario_effect_row_cca`** and **`scenario_reference_level_cca`**.

---

## 2. Confirmed Primary-Source Facts vs. Overlap Scenarios

### 2.1 Overlap scenarios: weighted vs. all-plotted, effect-row vs. ref-level (scenario-only)

Pieper et al. (2014) `CCA = (N − r) / (r·c − r)`. **All CCA values are scenario-only; effect rows are NOT independent reviews.**

| Scope (all **scenario-only**) | Unit (`c`) | Cohorts (`r`) | Entries (`N`) | CCA (band) | Whole-trial `N` **proxy** | Verified endpoint `N` (`NA` rows) |
|---|---:|---:|---:|---:|---:|---:|
| All classes — 19 verified, weighted (effect-row) | 19 rows | 32 | 72 | **`6.94%`** (moderate) | 17,428 | 33,099 (`1`) |
| All classes — 19 verified, weighted (ref-level) | 7 refs | 32 | 72 | **`20.83%`** (very high) | 17,428 | 33,099 (`1`) |
| All classes — 19 verified, incl. zero-wt (effect-row) | 19 rows | 33 | 74 | **`6.90%`** (moderate) | 17,502 | 33,717 (`1`) |
| All classes — 19 verified, incl. zero-wt (ref-level) | 7 refs | 33 | 74 | **`20.71%`** (very high) | 17,502 | 33,717 (`1`) |
| All classes — +4 abstract, weighted (effect-row) | 23 rows | 34 | 85 | **`6.82%`** (moderate) | 17,866 | 33,099 (`5`) |
| All classes — +4 abstract, weighted (ref-level) | 11 refs | 34 | 85 | **`15.00%`** (high) | 17,866 | 33,099 (`5`) |
| Omalizumab — 4 verified, weighted | 4 rows/refs | 12 | 22 | **`27.78%`** (very high) | 5,481 | 9,724 (`0`) |
| Omalizumab — 4 verified, incl. zero-wt `Solèr` | 4 rows/refs | 12 | 23 | **`30.56%`** (very high) | 5,481 | 10,270 (`0`) |
| Omalizumab — pediatric abstract pair (`F2-01,04`) | 2 rows/refs | 3 | 6 | **`100.00%`** (very high) | 1,380 | `NA` (`2`) |
| Dupilumab — 6 verified (`excl. Zayed`) | 6 rows/refs | 3 | 16 | **`86.67%`** (very high) | 2,888 | 9,743 (`1`)\* |
| Dupilumab — 7-row sensitivity (`incl. Zayed`) | 7 rows/refs | 4 | 20 | **`66.67%`** (very high) | 2,992 | 9,743 (`2`)\* |
| Benralizumab — 4 verified, weighted | 4 rows/refs | 5 | 13 | **`53.33%`** (very high) | 3,831 | 4,202 (`2`)\*\* |
| Benralizumab — 4 verified, incl. zero-wt `Nowak` | 4 rows/refs | 6 | 14 | **`44.44%`** (very high) | 3,905 | 4,274 (`2`)\*\* |
| Mepolizumab — 3 verified | 3 rows/refs | 5 | 12 | **`70.00%`** (very high) | 1,944 | 3,782 (`0`) |
| Reslizumab — conditional `2 vs 3` RCTs (split `Castro 2015`) | 2 rows/refs | 3 | 5 | **`66.67%`** (very high) | 1,059 | 2,012 (`0`) |
| Reslizumab — conditional `2 vs 2` (52w rate only) | 2 rows/refs | 2 | 4 | **`100.00%`** (very high) | 953 | 1,906 (`0`) |
| Anti-IL-5/5R — 8 verified, weighted (effect-row) | 8 rows | 14 | 31 | **`17.35%`** (very high) | 7,298 | 12,130 (`0`) |
| Anti-IL-5/5R — 8 verified, weighted (ref-level) | 4 refs | 14 | 31 | **`40.48%`** (very high) | 7,298 | 12,130 (`0`) |
| Anti-IL-5/5R — 8 verified, incl. zero-wt (effect-row) | 8 rows | 15 | 32 | **`16.19%`** (very high) | 7,372 | 12,202 (`0`) |
| Anti-IL-5/5R — 8 verified, incl. zero-wt (ref-level) | 4 refs | 15 | 32 | **`37.78%`** (very high) | 7,372 | 12,202 (`0`) |
| Tezepelumab — `F2-26` abstract + `F2-27` full text | 2 rows/refs | 3 | 6 | **`100.00%`** (very high) | 1,761 | 1,502 (`1`) |

\*`F2-08` Fig 9 omits a printed total; reconstructed `3,265` (printed minus `Wenzel 2013`) / `3,270` (primary `QUEST`) gives `13,008` / `13,013`.
\*\*`F2-22` (`1,373` pooled) and `F2-24` (`297` pooled) omit per-trial subgroup `N` (`NA`, never `0`); adding those pooled totals to `4,202` gives `5,872` (or `5,944` with zero-weight `Nowak 2015`).

### 2.2 Confirmed primary-source fact: whole-trial randomized counts are proxies

| Primary trial / review table | Whole-trial randomized proxy `N` | Endpoint / subgroup `N` | Primary-source locator |
|---|---:|---:|---|
| **`Busse 2013` (`PMID 23591271`, `F2-05`)** | **`328`** (`157/171`, mITTe) | **`51`** (subgroup proxy) | Medicinrådet PDF pp. 192 & 195 (`HTTP 200`); `all.14221` Table 6 (`ref 50`) |
| **`ZONDA` (`NCT02075255`, Nair 2017)** | **`220`** | **`148`** | `Lee 2022B` Fig 2 (`1.1.1`) & `Kyriakopoulos 2024MRB` Fig 2a (`73/75`) |
| **`DREAM` (`NCT01000506`, Pavord 2012)** | **`621`** | **`308`** | `Lee 2022M` Fig 2 (`1.1.4`) & `Kyriakopoulos 2024MRB` Fig 2a (`153/155`) |
| `SIROCCO` (`NCT01928771`, Bleecker 2016) | `1,205` | `805` / `534` | `Lee 2022B` (`805`) vs `Kyriakopoulos 2024MRB` Fig 2a (`534`, Eos `≥300`) |
| `CALIMA` (`NCT01914757`, FitzGerald 2016) | `1,306` | `734` | `Lee 2022B` & `Kyriakopoulos 2024MRB` Fig 2a (`868` in Table 1) |
| `QUEST` (`NCT02414854`, allergic subgroup) | `1,902` | `1,083` | `Agache 2020D b` (`all.14235` Table 2, `ref 38`, `PMID 31521831`; `721/362`) |
| `Agache 2020D a` (`refs 42–44`) | `2,888` | `1,712` | `all.14221` Table 4 (p. 1032) eosinophilic subgroup |
| `Agache 2020B a` (`refs 39–41`) | `2,731` | `1,373` | `all.14221` Table 3 (p. 1031) eosinophilic subgroup |
| `Agache 2020B b` (`ref 34`, `Chipps 2018`) | `2,511` | `297` | `all.14235` Table 1 (p. 1048) atopy/IgE subgroup of `SIROCCO + CALIMA` |
| `Agache 2020M a` (`refs 45–47`) | `1,262` | `1,071` | `all.14221` Table 5 (p. 1033): `MUSCA 551 + SIRIUS 135 + MENSA SC/plc 385` |

---

## 3. Endpoint-Verified Forest-Plot Checks (`Lai 2015`, `Kyriakopoulos 2024`, `Agache 2020`, `Casale 2018`)

- **`F2-02` `Lai 2015` (`PMC4314644`, `srep08191-f2.jpg`):** Actually pools **`5` weighted rows (`1,243 / 911 = 2,154`, `100.0%` wt)**: `Buhl 2002` (`254/229 = 483`, `22.6%`; Table 1 prints `299` instead of `229`), `Busse 2011` (`208/211 = 419`, `27.3%`), `Lanier 2003` (`245/215 = 460`, `28.5%`), `Lanier 2009` (`421/207 = 628`, `4.1%`), and `Niven 2008` (`115/49 = 164`, `17.5%`). **`Finn 2003` (`Ref 44`) is absent from Fig 2, but IS cited in Tables 1–3 (including Table 3 `"All trials"`).**
- **`F2-05` `Agache 2020O a` (`all.14221` Table 6):** Cites `refs 48, 50, 51` (**printed total `n = 779` only**). Cohort mapping via `ref 51` **`Casale 2018` (`PMC5813202`, `10.1111/all.13302`, Methods refs 22–23)** links to **`Busse 2001` (`Oma_Study008`, `525`)** and **`Solèr 2001` (`Oma_Study009`, `546`)** -> `4` underlying RCTs in `F2-05` (`Oma_Hanania2011`, `Oma_Busse2013`, `Oma_Study008`, `Oma_Study009`), collapsing unique omalizumab cohorts across `F2-02/05/06/07` to **`r = 12`** (`CCA = 27.78%` weighted / `30.56%` incl. zero-weight `Solèr`). **Separate from cohort mapping, per-study `n` / weight inside `779` is unresolved:** `Casale 2018` Fig 2 (`ALL-73-490-g002.jpg`) gives eosinophil subgroup counts **`664` (`≥200`), `442` (`≥300`), and `260` (`≥400`)**; `footnote j` in `Agache` Table 6 attaches to `% prebronchodilator FEV1` (not exacerbations); **`414` (`Hanania`) and `51` (`Busse 2013`, parent mITTe `328` [`157/171`]) are subgroup proxies only**; and no exact per-study `n` is inferred (do not back-calculate `314`).
- **`F2-07` `Kyriakopoulos 2024O` (`ERR-0238-2023.02.jpg` Fig 2a):** **`9` weighted rows (`2,166 / 1,853 = 4,019`, `100.00%` wt)** + **`1` zero-weight plotted row (`Solèr 2001`, `274/272 = 546`, `(Insufficient data)`)** = displayed subtotal `2,440 / 2,125 = 4,565`. Both `Busse 2001` (`16+12` wk, `11.21%` wt) and `Lanier 2003` (`24`-wk ext, `14.03%` wt) are weighted (**repeated participants across different follow-up periods, not proof of duplicated events**). `Finn 2003`, `Buhl 2002`, and `NCT00870584` appear in Table 1 only.
- **`F2-14` `Kyriakopoulos 2024D` (`ERR-0238-2023.02.jpg` Fig 2a):** Pools `3` weighted trials (`QUEST 954`, `VENTURE 210`, `Wenzel 2016 314` = `1,478`); `Wenzel 2013` appears only in Fig 2b hospitalizations.
- **`F2-25` `Kyriakopoulos 2024MRB` (`ERR-0238-2023.02.jpg` Fig 2a):** **`10` weighted rows (`2,031 / 1,837 = 3,868`, `100.00%` wt)** + **`1` zero-weight plotted row (`Nowak 2015`, `36/36 = 72`, `(Insufficient data)`)** = displayed subtotal `2,067 / 1,873 = 3,940`. Six Table 1 rows are absent from Fig 2a; `Castro 2015` is absent from both.
- **`F2-20` & `F2-23` (Reslizumab, `Castro 2015` split):** `NCT01287039` (`245/244 = 489`) and `NCT01285323` (`232/232 = 464`) are tracked as separate trials (`953` combined). `F2-23` (`all.14221` Table 7) prints `n = 1,059` (`Castro 2011` `106` + `489` + `464`), footnote `c` distinguishing 15-week risk vs. 52-week rate. Conditional roster scenarios: **`2 vs 3` RCTs (`66.67%`)** or **`2 vs 2` for 52-week rate (`100.00%`)**. Rounded estimate `0.46 [0.37, 0.58]` alone cannot prove identical inputs.
- **`F2-21` (`all.14221`):** Abstract, Results 3.3.1, and Table 5 all print `0.49 [0.38–0.66]` (`n = 1,071`, `3 RCTs`) vs Fig 2 `0.50 [0.38; 0.66]`.
- **`F2-11` (`all.14221`) & `F2-06` (`all.14235`):** Both confirmed **CORRECT** in Fig 2 (`0.44 [0.32–0.59]`, `n = 1,712`; `0.56 [0.45–0.69]`, `n = 2,772`).

---

## 4. Within-Review Repeated Cohorts (`four directly identified rows from three papers`, plus `F2-13` conditional)

| Row / Paper | Summed vs. ref/dedup `N` | Confirmed primary-source detail & caveat |
|---|---:|---|
| `F2-07` `Kyriakopoulos 2024O` (`Ref 30`, Fig 2a) | `4,019` vs `3,559` | Both `Busse 2001` (`16+12` wk, `525`, `11.21%` wt) and `Lanier 2003` (`24`-wk ext, `460`, `14.03%` wt) are weighted (**repeated participants across different follow-up periods, not proof of duplicated events**). |
| `F2-08` `Xiong 2019` (`Ref 18`, Fig 9) | `3,270`\* vs `2,881` | **Reconstructed** `3,270` (not a printed verified patient `N`; Table 1 printed sum `3,369`, minus `Wenzel 2013` `104` = `3,265`). Includes post-hoc `Weinstein 2018` (`389`) alongside `Wenzel 2016`. |
| `F2-10` `Lee 2022D` (`Ref 25`, Fig 2 `1.1.2`) | `2,735` vs `2,577` | `Wenzel 2016` shared placebo (`158`) counted in both `200 mg` and `300 mg` arm totals. |
| `F2-19` `Lee 2022M` (`Ref 25`, Fig 2 `1.1.4`) | `1,822` vs `1,631` | `MENSA` shared placebo (`191`) counted in both IV `75 mg` and SC `100 mg` arm totals. |

**Conditional entry (`F2-13`):** `Agache 2020D c` (`Ref 28`, `all.14268` Table 3) prints AER `2,735` vs `FEV1` analysis count `2,577`\* (not an established deduplicated AER `N`; diff `158`; conditional given Methods 2.6 stating SEs were adjusted for shared placebo).

*(Conditional note on `F2-06` `Agache 2020O b` `all.14235` Table 3: the six cited sources [`refs 42, 44, 51, 54, 55, 68`] may overlap [`Ayres 2004` `ref 42` & `Niven 2008` `ref 55`]; footnote `f` describes a pooled risk-ratio analysis at 24–28w and 48–52w [also citing `ref 63` `Vignola 2004` and listing `ref 68` `Lanier 2009` twice] rather than direct IRR proof; exact study weights cannot be determined from Table 3 alone; `2,608` is only a conditional proxy.)*

---

## 5. Reproduction

```bash
python3 biologics_overlap_audit.py
```

Generates `fig2_reviews_inventory.csv` (`27` rows), `all_biologics_trial_matrix.csv` (`94` rows), and `overlap_metrics.csv` (`40` rows).
