# Vitamin D and Asthma Systematic Review Audit Report

**Access date:** 2026-12-28<br>
**Scope:** Replication and extension audit of published systematic reviews, meta-analyses, and umbrella/overview reviews evaluating vitamin D supplementation for established asthma (exacerbations, lung function, asthma control, FeNO, and adverse events).<br>
**Primary artifacts (repo-relative):**
- [screened_bibliography.csv](screened_bibliography.csv) — 61 minimal PubMed bibliographic records (IDs, year, author, journal, query source, scope, title; no abstracts or full texts) enabling standalone offline reproduction
- [reviews_inventory.csv](reviews_inventory.csv) — 65 screened records with IDs, scope classifications, access status, and audit dispositions
- [trial_audit.csv](trial_audit.csv) — 31 arm-by-arm extraction comparisons against primary trials and reference meta-analyses
- [recalculations.csv](recalculations.csv) — 444 recalculated effect rows across Phase 1 and Phase 2 (IV-FE, MH-FE, Peto-FE OR, DL, REML, PM, REML-HKSJ truncated/raw, and Hedges' *g* / MD)
- [liu2022_recalculations.csv](liu2022_recalculations.csv) — 246 Liu (2022) replication, subgroup, sensitivity, and leave-one-out rows
- [replicate_liu2022.py](replicate_liu2022.py) — pure Python 3 stdlib replication script for Liu (2022)
- [audit_vitd_reviews.py](audit_vitd_reviews.py) — pure Python 3 stdlib generator for `reviews_inventory.csv`, `trial_audit.csv`, and `recalculations.csv`

---

## 1. Search Queries and Screened-vs-Checked Summary

Targeted PubMed E-utilities queries (executed 2026-12-28; no bulk corpus scans) and citation-snowball checks from two 2026 umbrella/overview reviews (`PMC13210331`, `PMC13246613`) identified **65 inventory records**:

1. **Primary PubMed query** (`55` hits, all retrieved):<br>
   `("vitamin D"[ti] OR cholecalciferol[ti] OR calcitriol[ti] OR "25-hydroxyvitamin D"[ti]) AND (asthma[ti] OR asthmatic[ti]) AND ("meta-analysis"[ti] OR "meta analysis"[ti] OR "systematic review"[ti] OR "umbrella review"[ti] OR "overview of systematic"[ti] OR "meta-analysis"[pt] OR "Cochrane Database Syst Rev"[ta])`
2. **Broader PubMed query** (`53` hits; `6` additional PMIDs not in primary query):<br>
   `("vitamin D"[tiab] OR cholecalciferol[tiab]) AND (asthma[ti]) AND ("systematic review"[ti] OR "meta-analysis"[ti] OR "meta analysis"[ti] OR "umbrella"[ti] OR "overview"[ti])`
3. **Non-PubMed Chinese reviews cited by `PMC13246613`**: `2` records (Jing 2017 *WJIM*; Yang & Zhang 2025 *J Health Sci*).
4. **Named literature leads without distinct matching records**: `2` records ("Xiao 2015", "Jia 2020" — no distinct PubMed or OpenAlex vitamin D + asthma SR/MA located; nearest co-author match for Xiao is Wang M, Liu M, ..., Xiao Y, et al. 2019, PMID `30961957`).

### Accounting by disposition (n = 65)

| Category | Count | Details |
|---|---:|---|
| Full-text & forest-plot audited — confirmed major discrepancies | 7 | Liu 2022 (`PMC9300755`), Luo 2015 (`PMC5058899`), Riverin 2015 (`PMC4556456`), Hao 2022 (`PMC9277022`), Wang 2022 (`PMC9754066`), Sobczak 2023 (`PMC10276459`), Fedora 2024 (`PMC11492411`) |
| Full-text & forest-plot audited — confirmed minor discrepancies | 2 | Kumar 2022 (`PMC8819253`), Li 2026 (`PMC13226577`) |
| Full-text audited — propagates unaudited reviews | 2 | Liu 2026 *Nutrients* umbrella (`PMC13210331`), Liu 2026 *Front Med* overview (`PMC13246613`) |
| Full-text audited — commentary repeating error | 1 | Chaudhary 2025 *Ann Med* letter (`PMC12404074`, repeats Fedora 2024 FEV1 claim) |
| Full-text audited — reference / consistent / secondary | 5 | Williamson 2023 Cochrane (`PMC9899558`), Jolliffe 2017 IPD (`PMC5693329`, June 2018 erratum PMID `29856328` noted), Fares 2015 (`PMC4328422`), El Abd 2024 (`PMC10965564`), Salameh 2023 (`PMC10255490`) |
| Unresolved — access limited / paywalled / stub-only | 8 | Martineau 2016 Cochrane (`PMC6457769` stub), Wang 2019 (`30961957`), Chen 2021 (`34274554`), Pojsupap 2015 (`25365192`), Nitzan 2022 (`35347665`), Niu 2024 (`PMC11612934` stub), Jing 2017 (non-PubMed), Yang 2025 (non-PubMed) |
| Screened out (off-target scope / protocol / not found) | 40 | Observational (`12`), prenatal/early-life prevention (`10`), VDR/genetic (`7`), Mendelian randomization (`1`), mixed observational (`1`), narrative reviews (`2`), broad non-pharmacological/diet/risk reviews (`3`), transcriptomics (`1`), protocol only (`1`), no matching record (`2`) |
| **Total** | **65** | |

---

## 2. Executive Summary of Findings

Across **high-rigor, double-blind, placebo-controlled syntheses** of vitamin D supplementation for established asthma, exacerbation risk is consistently **null**:

- **Williamson et al. (2023) Cochrane CD011511.pub3** (20 DB-RCTs, *n* = 2,225; PMID `36744416`, `PMC9899558`): systemic corticosteroid (SCS) exacerbations OR **1.04** (95% CI 0.81–1.34; *I*² = 0%; 14 trials, *n* = 1,778); rate ratio **0.86** (0.62–1.19); time-to-first HR **0.82** (0.59–1.15).
- **Kumar et al. (2022) *ERJ Open Res*** (6 DB-RCTs, *n* = 445; PMID `35141325`, `PMC8819253`): pediatric SCS exacerbations RR **1.13** (0.86–1.48; *I*² = 0%; verified exact).
- **Wang et al. (2022) *J Thorac Dis*** (11 asthma RCTs; PMID `36520525`, `PMC9754066`): asthma exacerbations Fig 2 OR **0.98** (0.76–1.27; *I*² = 2%); our recalculated RR **1.02** (0.86–1.20; *I*² = 0%).
- **Hao et al. (2022) *Front Pediatr*** (4 pediatric RCTs; PMID `35844729`, `PMC9277022`): exacerbations Fig 3C M-H fixed RR **0.92** (0.68–1.25; *I*² = 1%).
- **Liu et al. (2022) SCS-only double-blind subset** (Castro first-events + Martineau + Thakur + Forno; excluding Yadav high RoB, Musharraf open-label, Dodamani ABPA, Majak 0 SCS events): **RR 1.01 (0.82–1.24), *p* = 0.927, *I*² = 0%** (MH-FE 0.98 [0.80–1.21]; Peto OR 0.97 [0.71–1.32]).

By contrast, **every audited review claiming a statistically significant benefit** for exacerbations, adult ACT change, or FEV1 contained **concrete, verifiable data-extraction, coding, or statistical-handling discrepancies**:

1. **Liu et al. (2022), *Front Nutr* 9:860628** (PMID `35873428`, `PMC9300755`, doi:`10.3389/fnut.2022.860628`): total-vs-first-event conflation in Castro 2014 (VIDA), omission of Forno 2020 (VDKA) despite citing it as Ref 109, wrong DOI on Ref 81 (Musharraf 2017), abstract estimator splicing, heterogeneity *p*-values reported as effect *p*-values, and multiple Table 3 GRADE errors.
2. **Luo et al. (2015), *Medicine* 94:e2185** (PMID `26683927`, `PMC5058899`, doi:`10.1097/MD.0000000000002185`): Fig 4 denominator mismatch (+90 denominator excess in Castro 2014: `28/291` vs `37/207`); Figs 5 & 6 triple-count Martineau 2015 (87.3% / 94.5% weight) with placeholder SDs `1.40–1.43` (≈ √2).
3. **Riverin et al. (2015), *PLoS One* 10:e0136841** (PMID `26322509`, `PMC4556456`, doi:`10.1371/journal.pone.0136841`): Fig 2 uses `2/117` vs `12/113` for Urashima 2010 instead of the asthma subgroup (`43` vs `56` in Jolliffe 2017 IPD); Table 1 prints `Budesonide 800 mg/d` (1000× unit typo, later appearing in Liu 2022 Table 1); Table 3 claims 6 RCTs (*n* = 257 vs 250) while Fig 2 pools 3 RCTs (*n* = 191 vs 187).
4. **Hao et al. (2022), *Front Pediatr* 10:840617** (PMID `35844729`, `PMC9277022`, doi:`10.3389/fped.2022.840617`): all five continuous forest plots (Figs 3A, 3B, 4A, 4B, 4C) pool Baseline and After-intervention subgroups into one combined Total diamond (double-counting participants); Table 2 Nausea (`7/249` vs `8/249`) copy-pastes Vomiting's RR `0.82 [0.53, 1.27], p = 0.38` (true `0.88 [0.32, 2.38], p = 0.793`).
5. **Wang et al. (2022), *J Thorac Dis* 14:4349–4365** (PMID `36520525`, `PMC9754066`): Fig 2 exacerbations is well-extracted, **but** Fig 3 FEV1% change yields *I*² = 100% (*χ*² = 6,745.44) due to collapsed SDs (e.g., Arshi 2014 `0.15 / 0.17`; Shabana 2019 `0.99 / 0.64`) and double-counts the Sanjari 2016 COPD placebo arm (*n* = 42 twice).
6. **Sobczak & Pawliczak (2023), *BMC Pulm Med* 23:211** (PMID `37330474`, `PMC10276459`, doi:`10.1186/s12890-023-02514-4`): imputes pre-post change SDs using `r ≈ 0.99` computed from Jat 2021 (where implied *r* actually exceeds 1.0 in three rows: `1.043`, `1.143`, `1.135`), collapsing variance across 12/12 rows in Emami Ardestani 2020 and Martineau 2015 (*I*² = 94–99%); also flips the sign on two Emami Ardestani 2020 FEV1 mean changes in Fig 5B.
7. **Fedora et al. (2024), *Ann Med* 56:2400313** (PMID `39421966`, `PMC11492411`, doi:`10.1080/07853890.2024.2400313`): reverses the direction of Fig 9 FEV1 (`SMD = −0.23 [−0.46, −0.01], p = 0.04` favors **placebo**, yet reversed x-axis label and text/conclusion claim vitamin D **improves** FEV1 — repeated by Chaudhary 2025 `PMC12404074` and Liu 2026 `PMC13246613`); swaps Jat 2021 exacerbation arms (`38/125` vs `44/125` instead of `44/125` vs `38/125`) and FEV1 sample sizes (`84/90` vs `90/84`); uses the entire Urashima 2010 schoolchildren influenza trial denominator (`2/167` vs `12/167`); uses `27/54` vs `23/35` for Tachimoto 2016 (incompatible with SCS `1/54` vs `0/35`); misclassifies VDKA as not receiving steroids; mis-dates Jat/Thakur/Tachimoto; prints Thakur control FEV1 as `7.56` instead of `75.6`; and cites the four **null** trials (Refs 18, 20–22) as the four significant ones.

Neither 2026 umbrella/overview review (`PMC13210331`, `PMC13246613`) detected any of these primary-extraction discrepancies.

---

## 3. Detailed Phase 1 Audit: Liu et al. (2022) (`PMC9300755`)

**Citation:** Liu M, Wang J, Sun X. *A Meta-Analysis on Vitamin D Supplementation and Asthma Treatment.* Front Nutr. 2022 Jul 6;9:860628. PMID `35873428`, `PMC9300755`, doi:`10.3389/fnut.2022.860628` (received 2022-01-23, accepted 2022-05-25; INPLASY `2022.6.0049`).

### 3.1 Verified arm-by-arm inputs & discrepancies

| Trial (ID & primary locator) | Plotted in Liu Fig 4B | Primary trial record | Discrepancy & impact |
|---|---|---|---|
| **Majak 2011** (PMID `21315433`; Cochrane 2023 Table 2) | `4/24` vs `11/24` | `4/24` vs `11/24` ARI-triggered; **0 SCS events** | Not SCS exacerbations (confirmed with authors by Williamson 2023). Table 1 prints `Budesonide 800 mg/d` (1000× typo for `800 μg/d`). |
| **Castro 2014 VIDA** (PMID `24838406`, `PMC4217655` Table 2, `NCT01248065`) | `28/201` vs `45/207` | First events: **`28/201` vs `37/207`**; overall events: `28` (103.9 py) vs `45` (106.4 py) | **Total-vs-first-event conflation.** Placebo arm divides 45 total events by 207 persons. Single-trial RR shifts from `0.64 [0.42, 0.99], p=0.043` to **`0.78 [0.50, 1.22], p=0.279`**. Person-year rate ratio is `0.64 [0.40, 1.02], p=0.061` (adjusted HR `0.63 [0.39, 1.01], p=0.05`). |
| **Yadav 2014** (PMID `24193954`) | `14/50` vs `30/50` | Exacerbation undefined in manuscript; **high RoB** (Cochrane 2023) | Excluded from Cochrane 2023 primary SCS analysis. Primary full text paywalled (abstract confirms *p* = 0.011 for exacerbation count reduction). |
| **Martineau 2015 ViDiAs** (PMID `25724847`, `NCT00978315`) | `50/108` vs `47/114` | Randomized `N = 125/125`; analyzed `108/114` | Denominator mismatch vs Table 1 and Figs 4A/4C/4D (`125/125`), though `50/108` vs `47/114` also appears in Luo 2015 Fig 4 and Wang 2022 Fig 2. Randomized-N sensitivity tested below. |
| **Musharraf 2017** ([JPMI 31(3):310–3](https://jpmi.org.pk/index.php/jpmi/article/view/2111), Table 2) | `9/40` vs `21/40` | `9/40` vs `21/40` exacerbated (31 vs 19 prevented); **open-label, no placebo, unregistered** | Counts match Table 2, but Liu text states controls received placebo (false for Musharraf). **Ref 81 wrong DOI:** `10.1002/rmv.1909` resolves to Zdrenghea et al. (*Rev Med Virol*, online 2016-10-07 / print Jan 2017, 27(1):e1909). **Musharraf primary *p*-value discrepancy:** printed `p = 0.003` vs Pearson *χ*² `7.680` (*p* = `0.00558`), Yates *χ*² `6.453` (*p* = `0.01107`), LR *G*² `7.845` (*p* = `0.00510`), Fisher two-sided *p* = `0.01049` (one-sided `0.00525`). |
| **Dodamani 2019** (PMID `30561849`, `NCT03133299`) | `0/15` vs `2/15` | `0/15` vs `2/15`, **ABPA complicating asthma**, open-label, prednisolone taper | Indirect population; excluded by Cochrane 2023. |
| **Thakur 2021 ViDASTA** (PMID `33522698`) | `4/28` vs `7/28` | `4/28` vs `7/28` analyzed (matches Kumar 2022 Fig 2); `30/30` randomized | Table 1 lists `30/30`; Fig 4A converts median [IQR] `25 [24–26]` to mean `25.00`, SD `1.60/1.56`. |
| **Forno 2020 VDKA** (PMID `32840597`, `PMC7448830`, `NCT02687815`) | **Omitted** | **`36/96` vs `33/96`** severe exacerbations (48 wk; stopped early for futility; aHR `1.13 [0.69, 1.85], p=0.63`) | Published Aug 2020 (17 mo before Liu submission) and **cited as Ref 109 in Discussion**, yet omitted from pooling. Search string required literal `RCTs [Title/Abstract]`. |

### 3.2 Exact replication and sensitivity scenarios (Liu 2022 Fig 4B)

Re-run via `python3 research/clinical/vitamin-d/replicate_liu2022.py`. Our REML implementation matches Liu 2022 Figs 4A–D and 6A–B verbatim (confirming R `meta` REML with Wald CIs; minor `~3e-6` to `1e-5` CI differences vs fixed `z = 1.96` approximations reflect exact `z_0.975 = 1.959964`; Fig 4D FEV1 `τ² = 0.184578` vs printed `0.1842` reflects standard Hedges' *g* exact-*J* variance convention).

| Scenario | *k* | MH-FE RR [95% CI] | DL RR [95% CI] (*p*) | REML RR [95% CI] (*p*) | PM RR [95% CI] | REML-HKSJ-trunc RR [95% CI] (*p*) | *I*² (%) |
|---|---:|---|---|---|---|---|---:|
| Castro as plotted (total `28/201` vs `45/207`) | 1 | 0.64 [0.42, 0.99] | 0.64 [0.42, 0.99] (0.043) | 0.64 [0.42, 0.99] (0.043) | 0.64 [0.42, 0.99] | 0.64 [0.42, 0.99] (0.043) | 0.0 |
| Castro first events (`28/201` vs `37/207`) | 1 | 0.78 [0.50, 1.22] | 0.78 [0.50, 1.22] (0.279) | 0.78 [0.50, 1.22] (0.279) | 0.78 [0.50, 1.22] | 0.78 [0.50, 1.22] (0.279) | 0.0 |
| Children as plotted (Fig 6A) | 3 | 0.46 [0.30, 0.69] | 0.46 [0.30, 0.70] (0.00023) | 0.46 [0.30, 0.70] (0.00023) | 0.46 [0.30, 0.70] | **0.46 [0.19, 1.14] (0.067)** | 0.0 |
| Children + VDKA (Forno 2020) | 4 | 0.72 [0.54, 0.94] | 0.62 [0.34, 1.10] (0.104) | **0.62 [0.36, 1.08] (0.090)** | 0.63 [0.39, 1.04] | 0.62 [0.25, 1.52] (0.189) | **68.4** |
| Children + VDKA, excl. Yadav (high RoB) | 3 | 0.86 [0.62, 1.20] | 0.69 [0.34, 1.42] (0.318) | 0.70 [0.34, 1.41] (0.316) | 0.71 [0.37, 1.37] | 0.70 [0.15, 3.29] (0.421) | 58.5 |
| Follow-up >6 mo + Castro first + VDKA | 3 | 1.01 [0.81, 1.24] | 1.03 [0.84, 1.27] (0.781) | 1.03 [0.84, 1.27] (0.781) | 1.03 [0.84, 1.27] | 1.03 [0.65, 1.63] (0.807) | 0.0 |
| Full as plotted (Fig 4B) | 7 | 0.69 [0.56, 0.84] | 0.59 [0.39, 0.88] (0.011) | 0.60 [0.41, 0.88] (0.0083) | 0.62 [0.44, 0.86] | 0.60 [0.37, 0.96] (0.039) | 64.4 |
| Full + Castro first events | 7 | 0.72 [0.59, 0.88] | 0.61 [0.41, 0.92] (0.018) | 0.62 [0.42, 0.91] (0.016) | 0.64 [0.45, 0.90] | **0.62 [0.38, 1.01] (0.053)** | 63.4 |
| Full + Castro first + VDKA | 8 | 0.79 [0.66, 0.94] | 0.69 [0.49, 0.97] (0.034) | 0.69 [0.48, 0.98] (0.037) | 0.70 [0.50, 0.97] | **0.69 [0.45, 1.05] (0.075)** | 63.4 |
| Full + first + VDKA, excl. Musharraf | 7 | 0.83 [0.69, 1.00] | 0.75 [0.53, 1.06] (0.103) | 0.74 [0.52, 1.07] (0.108) | 0.75 [0.53, 1.06] | 0.74 [0.47, 1.17] (0.159) | 59.6 |
| Full + first + VDKA, excl. Yadav | 7 | 0.85 [0.70, 1.03] | 0.76 [0.54, 1.07] (0.115) | 0.74 [0.51, 1.08] (0.119) | 0.75 [0.53, 1.07] | 0.74 [0.47, 1.18] (0.170) | 55.2 |
| Double-blind asthma-only (5 trials) | 5 | 0.93 [0.76, 1.14] | 0.90 [0.67, 1.21] (0.482) | 0.92 [0.70, 1.20] (0.524) | 0.87 [0.62, 1.23] | 0.92 [0.59, 1.42] (0.606) | 41.2 |
| **SCS-only double-blind (4 trials, excl. Majak)** | **4** | **0.98 [0.80, 1.21]** | **1.01 [0.82, 1.24] (0.927)** | **1.01 [0.82, 1.24] (0.927)** | **1.01 [0.82, 1.24]** | **1.01 [0.72, 1.41] (0.933)** | **0.0** |

*Additional continuous checks:* Fig 4A ACT REML *g* = `0.039 [−0.132, 0.210], p = 0.655, I² = 0%`; Fig 4C FeNO REML *g* = `−0.014 [−0.224, 0.195], p = 0.893, I² = 23.3%`; Fig 4D FEV1 REML *g* = `0.041 [−0.349, 0.432], p = 0.835, I² = 78.1%` (excluding Shabana 2019 baseline <70% outlier drops *I*² to `30.8%` and yields *g* = `−0.121 [−0.341, 0.099]`). Randomized-denominator sensitivities for Martineau (`125/125`) and Thakur (`30/30`) leave the full pooled RR essentially unchanged (`0.593` and `0.596`).

### 3.3 Internal reporting and editorial errors in Liu et al. (2022)

- **Abstract estimator splicing:** prints `RR = 0.69, 95% CI = 0.41 to 0.88`, splicing the common-effect point estimate (`0.69` in Fig 4B) onto the random-effects 95% CI (`[0.41, 0.88]`; true random-effects point estimate `0.60`).
- **Heterogeneity *p*-values reported as effect *p*-values:** abstract and results print `P = 0.87` (ACT), `P < 0.01` (FEV1), `P = 0.27` (FeNO), `P = 0.83` (children), and `P = 0.95` (<6 mo) — all are Cochran *Q* heterogeneity *p*-values, not overall effect *p*-values.
- **Self-contradictory prose:** Discussion opening sentence says vitamin D "did not improve major health outcomes including ACT scores, FEV1, FENO, and asthma exacerbations," contradicting the Abstract and Conclusion; Sensitivity Analysis similarly claims no significant correlation.
- **Table 3 (GRADE) errors:** (a) asthma exacerbations row prints `140 fewer per 1,000 (from 208 fewer to 38 more)` — sign error for **`38 fewer`** (`(0.89 − 1) × 341 = −37.5`); (b) FEV1 row copies the ACT 95% CI (`0.13 lower to 0.21 higher`) instead of Fig 4D's `−0.35 to 0.43`; (c) ACT row prints `261` vs `261` instead of Fig 4A's `265` vs `261`; (d) FeNO row prints `SMD 0.63 higher (4.77 lower to 6.03 higher)` (apparently an MD mislabeled as SMD; Fig 4C SMD is `−0.01 [−0.22, 0.20]`); (e) baseline FEV1 ≥70% printed as `=V0%`; (f) single trial *n* = 79 (Shabana 2019) rated `Moderate` certainty.

---

## 4. Phase 2 Extension: Multi-Review Extraction & Recalculation Audit

### 4.1 Luo et al. (2015) — *Medicine* 94:e2185 (`PMC5058899`, PMID `26683927`)
- **Fig 4 (Exacerbations):** `Castro 2014` entered as **`28/291` vs `37/207`** (+90 denominator excess in vitamin D arm; RR `0.54 [0.34, 0.85], p = 0.008` vs true `28/201` vs `37/207`, RR `0.78 [0.50, 1.22], p = 0.279`). Correcting Castro shifts pooled DL RR from **`0.66 [0.33, 1.35]` (*I*² = 79.4%)** to **`0.84 [0.52, 1.38]` (*I*² = 59.8%)** (REML-HKSJ `0.86 [0.25, 2.96]`). Also enters Yadav 2014 as `2/50` vs `8/50` instead of `14/50` vs `30/50` (correcting both yields DL RR `0.76 [0.46, 1.27]`, *I*² = 77.8%).
- **Figs 5 (FEV1) & 6 (FeNO):** **triple-counts Martineau 2015** (`n = 125/125` at 2, 6, and 12 months inside the same overall Total, giving Martineau **87.3%** weight in FEV1 and **94.5%** in FeNO). Every SD across all 6 FEV1 rows and 4 FeNO rows is **`1.40–1.43`** (≈ √2), suggesting placeholder/default SDs.

### 4.2 Riverin et al. (2015) — *PLoS One* 10:e0136841 (`PMC4556456`, PMID `26322509`)
- **Fig 2 (Exacerbations):** enters Urashima 2010 as `2/117` vs `12/113` (*N* = 230) instead of the asthma subgroup (`43` vs `56` in Jolliffe 2017 IPD; `110` randomized). Correcting Urashima shifts DL RR minimally (`0.41 [0.27, 0.62]` → `0.42 [0.27, 0.64]`), while REML-HKSJ crosses 1.0 (`0.42 [0.16, 1.06], p = 0.057`).
- **Internal mismatches:** Table 3 states **6 RCTs (*n* = 257 vs 250)** for exacerbations whereas Fig 2 pools **3 RCTs (*n* = 191 vs 187)**; Table 1 prints `Budesonide 800 mg/d` for Majak 2011 (1000× unit typo later seen in Liu 2022 Table 1).

### 4.3 Hao et al. (2022) — *Front Pediatr* 10:840617 (`PMC9277022`, PMID `35844729`)
- **Figs 3A (CACT), 3B (FeNO), 4A (FEV1%), 4B (FVC%), 4C (FEV1/FVC):** all five continuous forest plots pool **Baseline** and **After-intervention** rows into one combined Total diamond, double-counting participants. Post-intervention-only recalculations: CACT DL MD `0.15 [−0.43, 0.74]`, FEV1% DL MD `−4.77 [−9.35, −0.19]` (*p* = 0.041; REML-HKSJ `[−14.83, 5.29], p = 0.178`), FVC% DL MD `−5.01 [−9.99, −0.02]` (*p* = 0.049; REML-HKSJ `[−37.34, 27.33], p = 0.299`).
- **Table 2 (Adverse effects):** Nausea (`7/249` vs `8/249`) copies Vomiting's RR `0.82 [0.53, 1.27], p = 0.38` (`28/249` vs `34/249`); exact Nausea RR is **`0.875 [0.322, 2.376], p = 0.793`**.
- **Fig 3C (Exacerbations):** `RR = 0.92 [0.68, 1.25]` (null, matches literature); enters Jensen 2016 as `7/11` vs `8/11` (cf. `7/11` vs `5/11` SCS in Kumar 2022 and `8/11` vs `7/11` in Wang 2022).

### 4.4 Wang et al. (2022) — *J Thorac Dis* 14:4349–4365 (`PMC9754066`, PMID `36520525`)
- **Fig 2 (Asthma exacerbations, *k* = 11):** properly includes Castro first-events (`28/201` vs `37/207`), Forno 2020 (`36/96` vs `33/96`), and Jat 2020/2021 (`44/125` vs `38/125`, matching Cochrane 2023 text `30.4% placebo vs 35.5% vitamin D`); reports null OR `0.98 [0.76, 1.27]` (*I*² = 2%; our RR `1.02 [0.86, 1.20], I² = 0%`). Minor issues: Castro duration labeled `32 weeks` (actual `28 weeks`); Jensen 2016 entered `8/11` vs `7/11` (reversed vs Hao 2022 `7/11` vs `8/11`).
- **Fig 3 (FEV1% change, COPD + asthma):** extreme *I*² = **100%** (*χ*² = 6,745.44, df = 16) driven by implausibly tiny change SDs (Arshi 2014 `0.15 / 0.17` → MD `8.47 [8.41, 8.53]`; Shabana 2019 `0.99 / 0.64` → MD `9.31 [8.95, 9.67]`, cf. end-study SD `11.35 / 9.90`). Also **double-counts the Sanjari 2016 COPD placebo arm** (*n* = 42 in both `(1)` and `(2)`).

### 4.5 Sobczak & Pawliczak (2023) — *BMC Pulm Med* 23:211 (`PMC10276459`, PMID `37330474`)
- **Imputed *r* ≈ 0.99 variance collapse:** Methods state *"Correlation coefficient was calculated using the study by Jat et al."* Back-solving `r = (SD_pre² + SD_post² − SD_chg²) / (2 × SD_pre × SD_post)` reveals mathematically impossible correlations **> 1.0** in three pediatric rows (Jat C-ACT E: **`1.043`**; Thakur C-ACT E: **`1.143`**; Thakur C-ACT C: **`1.135`**) and `0.981–0.994` in the other three. All **12/12** adult rows for Emami Ardestani 2020 (`PMC8088147` Table 2) and Martineau 2015 match `r = 0.99` to within `0.05` (e.g., Martineau ACT `SD_chg = 0.60` vs `3.95–4.06` at *r* = 0.50).
- **Two mean-change sign flips (Fig 5B):** Emami Ardestani 2020 Insufficient Case (`72.85 − 73.52 = −0.67`) entered as **`+0.67`**, and Deficient Control (`72.00 − 73.12 = −1.12`) entered as **`+1.12`**.
- **Recalculation:** Fig 5A Adult ACT printed REML MD `1.80 [0.12, 3.49], p = 0.036, I² = 99%` is **non-significant** under DL (`1.82 [−0.31, 3.94], p = 0.094`) and REML-HKSJ (`1.80 [−0.93, 4.54], p = 0.127`), and remains null at *r* = 0.50 (DL `1.84 [−0.43, 4.12]`, *I*² = 94.4%; HKSJ `1.85 [−1.06, 4.76]`, *p* = 0.136). Fig 5B FEV1 remains null after fixing both sign flips and setting *r* = 0.50 (REML `2.10 [−1.56, 5.76]`, HKSJ `2.10 [−2.75, 6.95]`).
- *Primary-source note:* Emami Ardestani 2020 (`PMC8088147`) Table 1 itself shows internal inconsistencies (Case Total mean age `42.77 ± 12.55` vs subgroup means `12.37` and `11.48`; Control Male `14/33` printed `47.4%` instead of `42.4%`).

### 4.6 Fedora et al. (2024) — *Ann Med* 56:2400313 (`PMC11492411`, PMID `39421966`)
- **Fig 9 FEV1 direction reversal:** plots `SMD = −0.23 [−0.46, −0.01], p = 0.04` (vitamin D **lower** than placebo: Majak 2011 `−0.35`, Jat `−0.28`, Thakur `−0.33`, Majak 2009 `+0.32`). Fig 9's x-axis labels `Placebo` on the left and `Supplementation` on the right (matching a higher-is-better outcome, unlike Fig 4/5/7 where the same labels appear inverted for a lower-is-better RR), yet the text and conclusion still claim vitamin D **improves FEV1**. Under DL (`−0.23 [−0.46, 0.001], p = 0.051`) and REML-HKSJ (`−0.23 [−0.60, 0.14], p = 0.137`) it is non-significant. This inverted claim was echoed by Chaudhary et al. (2025, `PMC12404074`) and Liu et al. (2026, `PMC13246613`).
- **Fig 4 Exacerbations (`RR = 0.62 [0.44, 0.87]`):**
  - **Jat 2021 arm swap:** plots `38/125` vs `44/125` (favoring vitamin D); Cochrane 2023 reports placebo `30.4%` (`38/125`) vs vitamin D `35.5%` (`44/125`), matching Wang 2022 Fig 2 (`44/125` vs `38/125`).
  - **Jat 2021 Fig 9 *n* swap:** plots `84` (vitamin D) vs `90` (placebo), reversed vs Liu 2022, Hao 2022, and Li 2026 (`90` vs `84`).
  - **Urashima 2010 wrong denominator:** plots `2/167` vs `12/167` (total influenza cohort, *N* = 334) instead of asthma subgroup (`43` vs `56` in Jolliffe 2017 IPD).
  - **Tachimoto 2016 endpoint mismatch:** plots `27/54` vs `23/35` (50% vs 66% — incompatible with SCS `1/54` vs `0/35` in Kumar 2022 or `2/50` vs `4/33` in Hao 2022).
  - **Forno 2020 (VDKA) misclassification:** Table 1 states "Not receiving steroid treatment" and Fig 7 places VDKA outside the steroid-adjunct subgroup (all VDKA participants were maintained on fluticasone propionate `176/220 μg/d`).
  - **Other errors:** Thakur Table 2 control FEV1% `7.56` (10× decimal typo for `75.6`); mis-dated Jat (`2019`), Thakur (`2020`), Tachimoto (`2018`); Results text cites Refs `18, 20–22` (the four **null** trials) as the four significant trials.
- **Stepwise recalculation (Fig 4):** fixing Urashima → Tachimoto SCS + Thakur `28/28` → Jat arm swap yields DL RR **`0.61 [0.39, 0.97]` (*I*² = 67.0%)** and REML-HKSJ **`0.61 [0.34, 1.08], p = 0.078`**. Excluding Yadav (high RoB) and Kang (unverified Chinese trial) yields DL RR **`0.79 [0.50, 1.24], p = 0.305`** and REML-HKSJ **`0.74 [0.37, 1.50], p = 0.325`**.

### 4.7 Kumar et al. (2022) — *ERJ Open Res* 8:00662-2021 (`PMC8819253`, PMID `35141325`)
- **Fig 2 SCS exacerbations:** exact replication (`RR = 1.13 [0.86, 1.48], p = 0.380, I² = 0%, k = 6, n = 445`; REML-HKSJ `[0.79, 1.61], p = 0.420`).
- **Minor errors:** Table 3 hospitalization row (`RR 1.38 [0.52–3.66]`, placebo `70/1,000`) prints `18 per 1,000 (22–124)` instead of **`97 per 1,000 (36–256)`**. Table 1 lists Majak 2009 co-intervention as `"inhaled prednisone 20 mg"` (oral).

### 4.8 Li et al. (2026) — *Front Nutr* (`PMC13226577`, PMID `42239713`)
- **Fig 2 (FEV1) & Fig 7 (FVC):** pools absolute **Liters** (Bashir 2023, Liu WJ 2018, Zhu H 2022 — all positive, SMD `+0.36` to `+1.55`) with **% predicted** (5 trials, mostly null/negative), yielding *I*² = **91.8%** (FEV1) and **94%** (FVC). Stratifying Fig 2: `% predicted`-only (*k* = 5) DL SMD = **`−0.08 [−0.42, 0.25], p = 0.633, I² = 50.5%`**; `Liters`-only (*k* = 3) DL SMD = **`+1.03 [0.33, 1.73], p = 0.004, I² = 91.7%`** (REML-HKSJ `[−0.50, 2.56], p = 0.101`).

### 4.9 Downstream propagation in 2026 overviews
- **Liu et al. (2026) *Nutrients* (`PMC13210331`, PMID `42197022`)** and **Liu et al. (2026) *Front Med* (`PMC13246613`, PMID `42272678`)** include Liu 2022, Hao 2022, Riverin 2015, and Fedora 2024 without flagging any of the extraction, denominator, double-counting, or direction-reversal errors documented above.
- `PMC13246613` repeats Liu 2022 `RR = 0.60 [0.41, 0.88]`, repeats Fedora 2024's inverted `"improves FEV1"` claim, and in its GRADE table mislabels Ref 26 (Jing 2017, Chinese meta-analysis, OR `3.37`) as `"Pojsupap et al."` (Ref 24).

---

## 5. Ordinary Explanations and Non-Intent Framing

All discrepancies documented here are treated strictly as **extraction, coding, methodological, or editorial errors**; no intent or misconduct is inferred:

- **Total vs first events & endpoint drift:** published trial tables (e.g., VIDA Table 2) display both first-event participants and total events side by side; trials vary widely in exacerbation definitions (SCS ≥3 d vs ARI-triggered wheeze vs composite treatment failure).
- **Search-filter misses:** Liu 2022 required literal `RCTs [Title/Abstract]`, which commonly misses trials phrased as `"randomized clinical trial"` (e.g., VDKA).
- **Copy-paste / spreadsheet drift:** `800 mg/d` vs `800 μg/d` (Riverin 2015 → Liu 2022), `291` vs `201` (Luo 2015), Nausea copying Vomiting (Hao 2022), Table 3 GRADE row copying (Liu 2022), `7.56` vs `75.6` and inverted RevMan axis labels (Fedora 2024), and `r = 0.99` correlation miscalculation from a single reference trial (Sobczak 2023).
- **Small-*k* Wald CI anti-conservatism:** several reviews used default Wald CIs with *k* = 3–8 and high *I*², where HKSJ intervals routinely widen past 1.0 even without data corrections.
- **Unresolved reporting-unit ambiguity:** primary full texts of Yadav 2014, Majak 2011, Thakur 2021, Jat 2021, and Andújar-Espinosa 2021 are paywalled, so minor count differences across secondary reviews (e.g., Luo's `2/50` vs `8/50` for Yadav; Hao's `2/50` vs `4/33` for Tachimoto; complete-case `84/75` vs `90/84` for Jat FEV1) may reflect different unpublished author-supplied endpoints or follow-up windows rather than transcription mistakes.

---

## 6. Caveats and Unresolved / Access-Limited Records

1. **Paywalled primary trials:** Majak 2011, Yadav 2014, Martineau 2015 (ViDiAs), de Groot 2015, Shabana 2019, Dodamani 2019, Jat 2021 (ESDAC), Thakur 2021 (ViDASTA), Tachimoto 2016, Kerley 2016, and Andújar-Espinosa 2021 (ACVID) were verified via PubMed abstracts, ClinicalTrials.gov records, Cochrane 2023 Table 2/author-supplied data, and cross-review comparison rather than publisher PDFs.
2. **Paywalled / stub-only reviews:** Wang 2019 (`30961957`, Elsevier JS challenge), Chen 2021 (`34274554`, *Nutr Res* — abstract also mislabels continuous ACT effect `0.04 [−0.19, 0.27]` as `"RR"`, and paywall prevents checking VDKA inclusion), Pojsupap 2015 (`25365192`), Nitzan 2022 (`35347665`), Martineau 2016 (`PMC6457769` stub; superseded by Williamson 2023), Niu 2024 (`PMC11612934` stub), Jing 2017 (non-PubMed), and Yang & Zhang 2025 (non-PubMed).
3. **Cochrane 2023 (`PMC9899558`) forest plots:** PMC CDN blob URLs serve low-resolution thumbnails (`tCD011511-*`); summary statistics were verified directly from the full text and Table 2.
4. **Statistical scope:** all recalculations use pure Python 3 stdlib two-stage inverse-variance, MH, Peto, DL, REML, PM, and HKSJ estimators; one-step IPD GLMM estimates from Jolliffe 2017 cannot be re-fit without participant-level data.

---

## 7. Reproducibility

Run from the repository root (Python 3 stdlib only; no external packages required):

```bash
python3 research/clinical/vitamin-d/replicate_liu2022.py
python3 research/clinical/vitamin-d/audit_vitd_reviews.py
```

`replicate_liu2022.py` regenerates `liu2022_recalculations.csv` (246 rows) using only embedded primary-trial inputs. `audit_vitd_reviews.py` reads the tracked minimal bibliographic file `screened_bibliography.csv` (61 PubMed records, no abstracts or full texts) in the same directory to regenerate `reviews_inventory.csv` (65 rows), `trial_audit.csv` (31 rows), and `recalculations.csv` (444 rows) with no dependency on `scratch/`.
