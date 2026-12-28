# Trial Overlap, Endpoint Verification, and Disclosures in `PMC12162592` Fig 2

**Access date:** 2026-12-28
**Target umbrella review:** Xiao Q, Huang Y, Xue B, Wang M. *The efficacy and safety of biologics for patients with severe asthma: an umbrella review of systematic reviews and meta-analyses.* **Front Med (Lausanne).** 2025;12:1573596 (`PMID:40520782`, `PMCID:PMC12162592`, `DOI:10.3389/fmed.2025.1573596`, PROSPERO `CRD42024607393`).
**Scope:** Primary-trial overlap, endpoint-verified contributors (weighted vs. zero-weight plotted rows) vs. review-level rosters, effect-row vs. reference-level CCA (Pieper et al. 2014, **scenario-only**), whole-trial randomized proxies vs. subgroup/arm counts, provenance of matching rows, author disclosures, and dated (`2026-12-28`) access limits across all 27 Fig 2 rows (`F2-01..F2-27`). Pooled umbrella recomputation and leave-one-out sensitivity are intentionally excluded.
**Analytical boundary:** Confirmed primary-source facts are separated from overlap scenarios. Omissions, rounding effects, internal abstract-vs-body inconsistencies, and repeated cohorts are documented neutrally without inferring intent.

---

## 1. Deliverables & Reproducibility

All files live inside `research/clinical/umbrella-overlap/` with zero dependency on external caches or raw downloads:

| File | Description | Shape |
|---|---|---|
| [report.md](report.md) | This standalone synthesis report | — |
| [dupilumab_overlap_audit.py](dupilumab_overlap_audit.py) | Pure Python 3 stdlib generator for dupilumab matrix & identical-row audit | Clean-copy verified |
| [dupilumab_trial_matrix.csv](dupilumab_trial_matrix.csv) | `F2-08..F2-14` × `4` primary dupilumab RCTs (`endpoint_verified` vs `abstract_arithmetic`) | `21 cols × 28 rows` |
| [identical_rows_audit.csv](identical_rows_audit.csv) | Identical `(logRR, SE)` pair, identical-`logRR` groups, and Agache/`F2-17` checks | `12 cols × 8 rows` |
| [dupilumab_notes.md](dupilumab_notes.md) | Detailed dupilumab endpoint verification, `Xiong 2019` sum check, and row provenance | — |
| [biologics_overlap_audit.py](biologics_overlap_audit.py) | Pure Python 3 stdlib generator for all-biologics matrix & scenario/fact metrics | Clean-copy verified |
| [fig2_reviews_inventory.csv](fig2_reviews_inventory.csv) | All `27` Fig 2 rows (`99.8%` wt), ref assignment, evidence scope, endpoint `k`/`N` | `24 cols × 27 rows` |
| [all_biologics_trial_matrix.csv](all_biologics_trial_matrix.csv) | Review × trial entries separating weighted vs. zero-weight vs. absent-from-Fig-2-cited-Tables-1-to-3 vs. unverified (`NA` for missing) | `19 cols × 94 rows` |
| [overlap_metrics.csv](overlap_metrics.csv) | Confirmed facts separated from weighted/plotted effect-row & ref-level CCA scenarios | `14 cols × 40 rows` |
| [biologics_notes.md](biologics_notes.md) | Class-by-class endpoint vs. roster differences, proxies, and repeated cohorts | — |
| [disclosures_and_limits.md](disclosures_and_limits.md) | Author disclosures, supplement checks, internal inconsistencies, and access summary | — |
| [source_access_limits.csv](source_access_limits.csv) | Dated (`2026-12-28`) access ledger for `PMC12162592` + `23` included SRs | `15 cols × 24 rows` |

Reproduce from `research/clinical/umbrella-overlap/` (Python 3 stdlib only):

```bash
python3 dupilumab_overlap_audit.py
python3 biologics_overlap_audit.py
```

---

## 2. Executive Summary

1. **Reference and row accounting:** Fig 2 contains `27` rows representing **`14 assigned references across 26 rows plus F2-17`** (`17 rows for refs 25–28 and 30`: `Ref 25` = `4`, `Ref 26` = `5`, `Ref 27` = `3`, `Ref 28` = `1`, `Ref 30` = `4`). `PMC12162592` contains `0` mentions of `overlap`, `CCA`, `corrected covered area`, or `double`, and Results 3.1 sums Table 1 `N` values arithmetically to `112,513` (`sum(k) = 276`). `Normansell 2014` (`Ref 33`) lists outcome `(1)` in Table 1 yet is absent from Fig 2.
2. **Primary full-text & forest-plot verification (`2026-12-28`):** Retrieving `all.14221`, `all.14235`, and `all.14268` (Sfera OA PDFs), `Data_Sheet_1.docx` (PMC OA S3), `ERR-0238-2023.02.jpg` (`Kyriakopoulos 2024` Fig 2), `srep08191-f2.jpg` (`Lai 2015` Fig 2), `12931_2019_1065_Fig9_HTML.jpg` (`Xiong 2019` Fig 9), and `PMC5813202` (`Casale 2018`, `all.13302`) brings full-text endpoint verification to **`19` of `27` Fig 2 rows** (`7` unique refs: `Refs 18, 22, 25, 26, 27, 28, 30`).
   - **`F2-02` (`Lai 2015`, `srep08191-f2.jpg`):** Pools **`5` weighted rows (`1,243 / 911 = 2,154`)**: `Buhl 2002` (`254/229 = 483`), `Busse 2011` (`208/211 = 419`), `Lanier 2003` (`245/215 = 460`), `Lanier 2009` (`421/207 = 628`), and `Niven 2008` (`115/49 = 164`). **`Finn 2003` (`Ref 44`) is absent from Fig 2, but IS cited in Tables 1–3 (including Table 3 `"All trials"`).** No endpoint duplication claim applies to `F2-02`.
   - **`F2-05` (`Agache 2020O a`, `all.14221` Table 6):** Cohort mapping links `ref 51` (`Casale 2018`, `PMC5813202`, Methods refs 22–23) to **`Busse 2001` (`Oma_Study008`, `525`)** and **`Solèr 2001` (`Oma_Study009`, `546`)** — **distinct from unresolved per-study `n` / weight**: `Casale 2018` Fig 2 (`ALL-73-490-g002.jpg`) gives eosinophil subgroup counts **`664` (`≥200`), `442` (`≥300`), and `260` (`≥400`)**; `Agache` Table 6 prints **`779` total only** (`footnote j` attaches to `% prebronchodilator FEV1`, not exacerbations); **`414` (`Hanania`) and `51` (`Busse 2013`, parent mITTe `328` [`157/171`]) are subgroup proxies only**, and no exact per-study `n` is inferred (do not back-calculate `314`).
   - **`F2-07` (`Kyriakopoulos 2024O`, `ERR-0238-2023.02.jpg`):** Separates **`9` weighted rows (`2,166 / 1,853 = 4,019`, `100.00%` wt)** from **`1` zero-weight plotted row (`Solèr 2001`, `546`, `(Insufficient data)`)** inside the displayed subtotal **`2,440 / 2,125 = 4,565`**. Both `Busse 2001` (`16+12` wk, `11.21%` wt) and `Lanier 2003` (`24`-wk ext, `14.03%` wt) are weighted (repeated participants across different follow-up periods, **not proof of duplicated events**).
   - **`F2-25` (`Kyriakopoulos 2024MRB`, `ERR-0238-2023.02.jpg`):** Separates **`10` weighted rows (`2,031 / 1,837 = 3,868`, `100.00%` wt)** from **`1` zero-weight plotted row (`Nowak 2015`, `72`, `(Insufficient data)`)** inside the displayed subtotal **`2,067 / 1,873 = 3,940`**. Six Table 1 rows are absent from Fig 2a; `Castro 2015` is absent from both.
   - **`F2-11` (`all.14221`) & `F2-06` (`all.14235`) are CORRECT in Fig 2:** `F2-11` matches Results 3.3.1 (p. 1027) & Table 4 (p. 1032) (`0.44 [0.32–0.59]`, `n = 1,712`, `refs 42–44`; abstract `0.43`). `F2-06` matches Results 3.3.1 (p. 1047) & Table 3 (p. 1050) (`0.56 [0.45–0.69]`, `n = 2,772`, `6 RCTs`; abstract `0.42–0.73`).
   - **`F2-12` (`all.14235`):** `QUEST` allergic subgroup only (`ref 38`, `Corren 2019/2020`, `PMID 31521831`, `n = 1,083` = `721/362`).
   - **`F2-14` (`Kyriakopoulos 2024D`, Fig 2a):** Pools `3` trials only (`QUEST 954`, `VENTURE 210`, `Wenzel 2016 314` = **`1,478`**); `Wenzel 2013` appears only in Fig 2b hospitalizations.
   - **`F2-21` (`all.14221`):** Abstract (p. 1024), Results 3.3.1 (p. 1027), and Table 5 GRADE (p. 1033) all print **`0.49 [0.38–0.66]`** (`n = 1,071`, `3 RCTs`) vs `PMC12162592` Fig 2 `0.50 [0.38; 0.66]`.
   - **`F2-23` (`all.14221` Table 7) & `F2-20` (`Lee 2022R`):** `Castro 2015` is split into **`NCT01287039` (`N = 489`, `245/244`)** and **`NCT01285323` (`N = 464`, `232/232`)** (`953` combined). Table 7 prints **`n = 1,059`** (`Castro 2011` `106` + `489` + `464`), footnote `c` distinguishing **15-week risk (`ref 52`) vs. 52-week rate (`ref 53`)**. Conditional reslizumab rosters: **`2 vs 3` RCTs (`CCA = 66.67%`)** or **`2 vs 2` for 52-week rate (`CCA = 100.00%`)**. `Lee 2022R` `log = −0.7695` rounds to `0.46`; **an identical rounded estimate (`0.46 [0.37, 0.58]`) alone cannot prove identical inputs.**
   - **`F2-17` (`Data_Sheet_1.docx`, Table S4):** Table S4 row 13 `Jinfeng Li (2019)` (`Low`) aligns with Table 1 row 13 (`Li et al. (8)`, reslizumab, `PMID 27435534`); S3A repeats `RR 0.63 [0.53; 0.74]`; S4A/B `FEV1 0.16 [0.10, 0.23]` and `ACQ −0.26 [−0.36, −0.16]` match published SMDs in `PMID 27435534`; `OR 0.46 -> RR 0.63` is plausible at baseline risk `~0.50`; year label ambiguous (`2019` vs `2016/2017`); the scale used is unresolved. At a baseline risk of 0.50, transforming the lower odds limit of 0.35 gives 0.519, which rounds to 0.52, compared with 0.53 shown. See the [rounding sensitivity check](../dupilumab-citations/li-conversion.md).
3. **Publication aliases and primary preprints:** Overlap attribution depends on resolving publication aliases — distinct author/year citations (and any primary preprints or secondary post-hoc reports) that map to the same underlying trial/NCT (e.g., `Casale 2018` -> `Busse 2001` + `Solèr 2001`; `Hanania 2013` -> `Hanania 2011`; `Corren 2019/2020` -> `QUEST`; `Weinstein 2018` -> `Wenzel 2016`; `Chipps 2018` -> `SIROCCO + CALIMA`; `Finn 2003` / `Lanier 2003` -> `Study 008`; `Buhl 2002` -> `Study 009`; `Niven 2008` -> `ETOPA`; `Castro 2015` -> `NCT01287039 + NCT01285323`).

---

## 3. Overlap Scenarios (Strictly Separated from Confirmed Facts)

All CCA values below are **scenario-only** (effect rows are **not** independent reviews). Both **weighted-only** and **all-plotted-including-zero-weight** (`Solèr 2001` in `F2-07`, `Nowak 2015` in `F2-25`) scenarios appear where they differ. Full confirmed-fact rows live separately in [overlap_metrics.csv](overlap_metrics.csv).

| Scope (**scenario-only**) | `c` | `r` | `N` | CCA (band) | Whole-trial `N` **proxy** | Verified endpoint `N` (`NA` rows) |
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

\*`F2-08` (`Xiong 2019`) Fig 9 omits a printed total; Table 1 printed counts sum to `3,369` (`3,374` with primary `QUEST 1,902`), giving a **reconstructed** total excluding `Wenzel 2013` of `3,265` (printed) / `3,270` (primary) — adding `3,265`/`3,270` to `9,743` yields `13,008`/`13,013`.
\*\***Benralizumab missing-totals footnote:** In `CCA-BEN-EP4-WT`/`-PLOT`, `rows_with_missing_n = 2` reflects `F2-22` (`Agache 2020B a`, `all.14221` Table 3 pooled subgroup `n = 1,373` across `refs 39–41`) and `F2-24` (`Agache 2020B b`, `all.14235` Table 1 pooled subgroup `n = 297` across `Chipps 2018` `SIROCCO+CALIMA`), where per-trial subgroup counts are **not printed** (`NA`, never coerced to `0`). Adding those two pooled totals to the `4,202` per-trial verified weighted sum (`F2-18` `1,687` + `F2-25` `2,515`) yields `5,872` (or `5,944` with zero-weight `Nowak 2015` `72`). Two additional benralizumab rows (`F2-15` Tian, `F2-16` Liu T) remain paywalled/unavailable.

Whole-trial proxy highlights (confirmed primary facts): **`Busse 2013` (`328` mITTe [`157/171`] vs `51` subgroup proxy)**, **`ZONDA` (`220` vs `148`)**, **`DREAM` (`621` vs `308`)**, `SIROCCO` (`1,205` vs `805`/`534`), `CALIMA` (`1,306` vs `734`), `QUEST` (`1,902` vs `1,083` allergic / `954` 300 mg), `Agache 2020D a` (`2,888` vs `1,712`), `Agache 2020B a` (`2,731` vs `1,373`), `Agache 2020B b` (`2,511` vs `297`), `Agache 2020M a` (`1,262` vs `1,071`).

---

## 4. Within-Review Repeated Cohorts (`four directly identified rows from three papers`, plus `F2-13` conditional)

*(After verifying `srep08191-f2.jpg`, `F2-02` `Lai 2015` excludes `Finn 2003` from Fig 2 and is removed from this list. `F2-13` is classified separately as conditional given its Methods 2.6 shared-placebo SE adjustment.)*

- **`F2-07` `Kyriakopoulos 2024O` (`Ref 30`, Fig 2a):** `4,019` vs `3,559` weighted (`Busse 2001` `16+12` wk, `525`, `11.21%` wt and `Lanier 2003` `24`-wk ext, `460`, `14.03%` wt — **repeated participants across different follow-up periods, not proof of duplicated events**; zero-weight `Solèr 2001` `546` excluded from weights).
- **`F2-08` `Xiong 2019` (`Ref 18`, Fig 9):** **reconstructed** `3,270` (`3,265` from Table 1 printed counts) vs `2,881` unique treated — **not** a printed verified patient `N` (includes post-hoc `Weinstein 2018` `389` alongside parent `Wenzel 2016`).
- **`F2-10` `Lee 2022D` (`Ref 25`, Fig 2 `1.1.2`):** `2,735` vs `2,577` (`Wenzel 2016` shared placebo `158` in both dose-arm totals).
- **`F2-19` `Lee 2022M` (`Ref 25`, Fig 2 `1.1.4`):** `1,822` vs `1,631` (`MENSA` shared placebo `191` in both IV/SC arm totals).

**Conditional entry (`F2-13`):**
- **`F2-13` `Agache 2020D c` (`Ref 28`, `all.14268` Table 3):** AER `2,735` vs **`FEV1` analysis count `2,577`** (**not** an established deduplicated AER `N`; diff `158`; conditional given Methods 2.6 stating SEs were adjusted for shared placebo).

*(Conditional note on `F2-06` `Agache 2020O b` `all.14235` Table 3: the **six cited sources (`refs 42, 44, 51, 54, 55, 68`) may overlap** [`Ayres 2004` `ref 42` & `Niven 2008` `ref 55`], **footnote `f` describes a pooled risk-ratio analysis at 24–28w and 48–52w (also citing `ref 63` `Vignola 2004` and listing `ref 68` `Lanier 2009` twice) rather than direct IRR proof**, exact study weights cannot be determined from Table 3 alone, and `2,608` is only a conditional proxy.)*

---

## 5. Access Limits & Remaining Gaps (`2026-12-28`)

Across the `24` rows of [source_access_limits.csv](source_access_limits.csv): **`15` full-text sources retrieved** (`12` PMC/EPMC incl. `Data_Sheet_1.docx`, `ERR-0238-2023.02.jpg`, `srep08191-f2.jpg`, `Xiong 2019` Fig 9; plus **`PMC5813202`** `Casale 2018` EPMC XML + `ALL-73-490-g002.jpg` cited by `Ref 26`; **`3` Sfera OA PDFs** for `Agache 2020` `all.14221`, `all.14235`, `all.14268` after Wiley HTTP 403; plus Danish Medicinrådet PDF pp. 192 & 195 `HTTP 200` for `Busse 2013` mITTe `328`, while `PMID 23591271` E-utilities returned `HTTP 429` and ERS `1800730` returned `HTTP 403`), `2` HTTP 200 landing redirects (`Refs 7, 23`), `5` HTTP 403 publisher blocks (`Refs 8, 15, 19, 21, 24`), and `2` HTTP 503 Springer unavailable (`Refs 16, 29`). Author disclosures and internal inconsistencies are detailed verbatim in [disclosures_and_limits.md](disclosures_and_limits.md).
