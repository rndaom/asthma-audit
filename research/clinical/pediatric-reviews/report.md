# Pediatric Asthma Clinical Trials & Systematic Review Audit

**Access date:** 2026-12-28
**Scope:** Pediatric clinical asthma trials, systematic reviews, and meta-analyses (non-Vitamin-D focus to avoid duplicating the parallel Vitamin D systematic-review audit; the retracted Vitamin C report `PMC3320558`/`PMC3339402` and multi-supplement trial `PMID:19154523` are examined strictly for downstream pooling).
**Analytical boundary:** Statistical, extraction, and reporting discrepancies are documented strictly separately from misconduct. No finding below infers intent. Ordinary explanations (rounding, transcription/transposition errors, unit mislabeling, SE-vs-SD confusion, mixed definitions, outdated search cutoffs, and copy-paste mistakes) are benchmarked alongside every discrepancy.

---

## Executive Summary

### Screened vs Checked Reconciliation

| Stream | Screened | Disposition Breakdown | Confirmed Major / Minor Discrepancies | Unresolved / Access Limit |
|---|---:|---|---:|---|
| Pediatric clinical trial replications (`PMC10698450`, `PMC12927119`, `PMC6122559`) | 3 primary trials (from 15 cached open-access pediatric PMC IDs plus 1 baseline record) | 3/3 checked in full-text XML | 3/3 show internal table/statistical contradictions | Patient-level data unavailable for all 3 |
| Retracted/withdrawn pediatric asthma records (local metadata index screen) | 19 pediatric-titled non-erratum records (154 retracted total in index) | 14 clinical/trial/review records checked via Europe PMC citations API (2 also via OpenAlex) | 1 review includes `PMID:19154523` unflagged in Table 3 (`PMC8223044`); 1 excludes it without noting retraction (`PMC4556859`) | Notice-level audit maintained in the separate notices directory |
| Systematic reviews & meta-analyses across 10 pediatric therapeutic classes | **179** unique records (60 Europe PMC OA + 119 PubMed-only PMIDs) | `15` deeply audited (`5` major, `4` minor, `1` caveat, `3` best practice, `1` consistent, `1` consistent w/ minor note); `1` unresolved unit ambiguity; `27` OA XML scanned with no flag; `31` PubMed-PMC metadata screened; `8` Europe PMC HTTP 500; `75` abstract-only/paywalled; `17` deferred Vitamin D; `3` protocols; `2` retracted records | **5 major** (`PMC8223044`, `PMC7607222`, `PMC8330866`, `PMC12519440`, `PMC12812725`); **4 minor** (`PMC10364120`, `PMC10696880`, `PMC3549681`, `PMC4556859`) | `75` abstract-only/paywalled; `8` HTTP 500 XML restrictions; `1` missing forest-plot images (`PMC9478312`); several 1987–2015 zinc/Chinese primaries paywalled |

*Exact sum check on `screened_reviews.csv`:* `75 + 8 + 1 + 3 + 1 + 1 + 5 + 4 + 17 + 3 + 2 + 27 + 31 + 1 = 179`.

### Reproducibility (Pure Python 3 Stdlib, Self-Contained)

Run from the repository root (zero external dependencies outside Python 3.9+ stdlib):
```bash
python3 research/clinical/pediatric-reviews/verify_phase1.py
python3 research/clinical/pediatric-reviews/verify_phase2.py
```

### Deliverable Files (`research/clinical/pediatric-reviews/`)

- [report.md](report.md) — this standalone audit report
- [screened_reviews.csv](screened_reviews.csv) — all 179 screened pediatric asthma SRs/MAs with record-level dispositions
- [extraction_audit.csv](extraction_audit.csv) — 111 audited item rows (Phase 1: 88; Phase 2: 23)
- [recalculated_effects.csv](recalculated_effects.csv) — 56 recalculated pooled-effect rows across FE, DL, REML, REML-HKSJ, DL-HKSJ, Pearson/Yates/Fisher (Phase 1: 36; Phase 2: 20)
- [verify_phase1.py](verify_phase1.py) & [phase1_extraction_audit.csv](phase1_extraction_audit.csv) & [phase1_recalculated_effects.csv](phase1_recalculated_effects.csv)
- [verify_phase2.py](verify_phase2.py) & [phase2_extraction_audit.csv](phase2_extraction_audit.csv) & [phase2_recalculated_effects.csv](phase2_recalculated_effects.csv)

---

## Search Queries (Access Date: 2026-12-28)

1. **Europe PMC OA (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`, `pageSize=100`, `resultType=lite`):** 10 targeted queries restricting `TITLE:asthma`, pediatric title terms (`child*`, `pediatric`, `paediatric`, `adolescen*`, `infant*`, `preschool`), class terms (biologics, macrolides, ICS/MART/formoterol/budesonide/fluticasone, magnesium, montelukast/leukotriene, probiotics/synbiotics/prebiotics, non-Vitamin-D supplements, allergen immunotherapy, bronchodilators/hypertonic saline, FeNO/exercise/breathing/telemedicine), `OPEN_ACCESS:y`, `NOT PUB_TYPE:"Retracted Publication"` → **60** unique OA records.
2. **PubMed E-utilities (`esearch.fcgi`, `esummary.fcgi`, `retmax=60`):** 10 parallel queries matching `asthma[ti]`, pediatric `[tiab]`/`[ti]` terms, class terms, and `("meta-analysis"[pt] OR "systematic review"[pt])` → **140** unique PMIDs (**119** not in the Europe PMC OA set).
3. **Citation lookups:** Europe PMC `MED/{pmid}/citations` and OpenAlex `works?filter=cites:{openalex_id}` for retracted Vitamin C/multi-supplement trials (`PMID:19154523`, `PMID:22409829`), `PMID:38078144` (`PMC10698450`), `PMID:41737154` (`PMC12927119`), and 11 additional retracted pediatric clinical/meta-analysis records.
4. **Scope exclusion:** Pure Vitamin D reviews (17 records) are marked `deferred_vitd_stream` and audited in the separate Vitamin D directory.

---

## Part 1 — Pediatric Clinical Trial Replications & Retracted-Trial Pooling

### Case 1A — `PMC10698450` (Cao et al., 2023, *World J Clin Cases*)

- **IDs & URL:** `PMC10698450` | `PMID:38078144` | `DOI:10.12998/wjcc.v11.i31.7610` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/`
- **Study:** Salmeterol + budesonide (`n=65`) vs budesonide alone (`n=65`) in pediatric cough variant asthma (*World J Clin Cases* 2023;11(31):7610–7618).
- **Verified discrepancies:**
  1. **Table 2 primary efficacy reversal (`n=65` per arm):** Printed `63/65 (96.92%)` vs `59/65 (90.77%)`, `chi2 = 9.562, P = 0.001` (both rows mislabeled `"Control group"`). Recomputed: Pearson `chi2 = 2.1311, p = 0.1443`; Yates `chi2 = 1.1988, p = 0.2736`; exact two-sided Fisher `p = 0.2735`; 3-category Pearson `chi2 = 3.2375, p = 0.1981`. Reversing row labels leaves all tests unchanged.
  2. **Table 1 baseline contradictions:** Four continuous variables (Age, Weight, Disease course, Vitamin D) are labeled `chi2` instead of `t`, and neither statistic nor `p` matches a two-sample `t`-test (e.g., Age `7.86+/-1.56` vs `8.36+/-1.28`: printed `chi2=1.893, P=0.562` vs `t=1.9977, p=0.0479`). Complementary sex counts (`Man 35/65 vs 36/65`; `Woman 30/65 vs 29/65`) print *different* `chi2` and `P` (`0.895, P=0.256` vs `0.968, P=0.527`; exact value for both: `chi2 = 0.0310, p = 0.8602`).
  3. **Tables 3–8 between-group `t`-tests (`df=128`):** **30 of 32** printed `t` statistics fall outside independent half-unit rounding bounds (**16/16** post-treatment). Post-treatment `IL-6`: printed `t=1.891, P=0.012` vs actual `t=1.7466, p=0.0831` (`p(t=1.891)=0.0609`). Post-treatment `CD8+`: printed `t=0.947, P=0.003` vs actual `t=3.3023, p=0.0012` (`p(t=0.947)=0.3454`). Balance note: 15 of 16 post-treatment comparisons remain below `p=0.05` unadjusted for multiple tests.
  4. **Tables 6–8 within-group paired `t`-tests (`df=64`):** Solving for the pre-post correlation `r` implied by each printed paired `t`, **7 of 14** require `|r| > 1` (mathematically impossible for any valid pairing): `T6 CD3+ Obs` (`r=-7.371`), `T6 CD3+ Ctrl` (`r=-20.958`), `T6 CD4+ Obs` (`r=-1.037`), `T7 IgA Ctrl` (`r=+1.162`), `T7 IgM Obs` (`r=-1.909`), `T8 AWT Obs` (`r=-1.716`), `T8 TAWA Obs` (`r=-4.170`). Printed `p`-values also diverge sharply from printed `t` (e.g., `TAWA Ctrl`: `t=11.56` yields `p=2.566e-17` vs printed `P=0.006`).
  5. **Table 3 cough score SD bound:** For a 0–3 score, pre-treatment control `2.26 +/- 1.63` exceeds the maximum possible sample SD `sqrt((65/64) * 2.255 * (3 - 2.255)) = 1.3062` (nominal `1.3033`) under half-unit rounding.
  6. **Table 4 spirometry plausibility note:** Printed `MVV (L/min)` is `4.26–7.36 L/min` (typical ~40–80 L/min in ~8-year-olds; plausibly resting minute ventilation mislabeled) and post-treatment `FEV1` is `3.43 L` (mean age 7.86 yr; typical ~1.3–1.8 L).
- **Downstream use:** Europe PMC (`3` citations) and OpenAlex (`4` citations) show **0 quantitative meta-analyses** pooling `PMC10698450`; the sole citing systematic review (`PMID:40469618` / `PMC12133952`) evaluates chronic cough QoL instruments. Separately, NICE/BTS/SIGN NG245 Review Q (Nov 2024, p. 874) screened `Cao 2023` and excluded it on protocol relevance (*"Study does not contain an intervention relevant to this review protocol"*), not integrity grounds.
- **Ordinary explanations & caveats:** An unreported wider composite cough score or spirometry unit mislabel could explain individual items, but not failing complement `chi2`, `30/32` between-group `t`-tests, and `7/14` paired `|r|>1` simultaneously. Patient-level data are stated unavailable.

### Case 1B — `PMC12927119` (He et al., 2026, *Pak J Med Sci*)

- **IDs & URL:** `PMC12927119` | `PMID:41737154` | `DOI:10.12669/pjms.42.1.12488` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC12927119/`
- **Study:** Spleen aminopeptide + budesonide nebulization (`n=60`) vs budesonide alone (`n=60`) in pediatric bronchial asthma (*Pak J Med Sci* 2026;42(1):46–51).
- **Verified discrepancies:**
  1. **Table-IV CD4+/CD8+/ratio Cauchy-Schwarz covariance bound:** All **4/4** cells fail `|E[X] - E[Y]E[R]| <= ((n-1)/n) * SD(Y) * SD(R)` even allowing loose half-unit rounding: Study Before (`5.2528` vs `0.9592`, **5.476x**), Study After (`11.1548` vs `1.3736`, **8.121x**), Control Before (`6.3881` vs `1.3144`, **4.860x**), Control After (`9.7944` vs `1.7956`, **5.455x**).
  2. **Continuous `t`-test checks (Tables I, III, IV):** `14/16` match pooled two-sample `t`-tests within rounding bounds; **2/16** lie outside: `Table-III CRP Post` (printed `t=2.81, p=0.00` vs actual `t=2.6190`, bounds `2.6117–2.6262`, `p=0.0100`) and `Table-IV CD3+ Post` (minor: printed `t=3.02` vs `2.9979`, bounds `2.9891–3.0068`). `CD4+ Post` matches `t=2.77` but prints `p=0.00` vs exact `p=0.0065`. `Table-II ORR` (`chi2=5.5511, p=0.0185`) and `Table-V ADR` (`chi2=0.2885, p=0.5912`) replicate cleanly.
  3. **Textual contradictions:** Abstract states `"randomly divided"` in a `"retrospective study"`, whereas Methodology p. 47 states assignment `"according to the treatment method"`. Methodology p. 48 retains a stray systematic-review sentence: `"The researchers independently assessed the risk of bias in the included studies and cross checked the results."`
- **Downstream use:** `1` citation in Europe PMC as of 2026-12-28; `0` meta-analyses pooling it.
- **Ordinary explanations & caveats:** Different assay denominators or gating panels could break the CD4/CD8 ratio identity; two-decimal truncation accounts for `p=0.00` when `p < 0.005`, but not `CRP Post` (`p=0.0100`) or `CD4+ Post` (`p=0.0065`).

### Case 1C — `PMC6122559` (Wu et al., 2018, *Exp Ther Med*)

- **IDs & URL:** `PMC6122559` | `PMID:30210590` | `DOI:10.3892/etm.2018.6485` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC6122559/`
- **Verified discrepancies:** Table I prints `"Control group"` `26/28 (92.85%)` vs `"Treatment group"` `19/28 (67.85%)` — opposite to the Results text claiming higher efficacy in the treatment group (`P<0.05`). Table I also labels categorical counts with `"t-test"` values `0.832, 0.126, 0.765, 0.693` and prints `P<0.05` on three of them; at `df=54`, `t=0.693` yields `p=0.4913` (raw counts yield Pearson `chi2=5.5434, p=0.0186`, Fisher `p=0.0403`). Figure 5 text and caption both state serum IgE *increased* after therapy (`P<0.01`).
- **Downstream use:** `7` citations in Europe PMC; `0` asthma efficacy meta-analyses pooling it.

### Case 1D — Downstream Pooling of Retracted Vitamin C / Multi-Supplement Trials & `PMC8223044`

- **Retracted primary records:**
  - `Hemilä, Al-Biltagi, Baset (2011)`: `PMID:22409829`, `PMC3339402`, `DOI:10.1186/2045-7022-1-9` (retracted 2012-03-16 via `PMC3320558`, `PMID:22423606`, `DOI:10.1186/2045-7022-2-6`: duplicated rows 1–30 and 31–60 across ages, C-ACT, FEV1, dampness).
  - `Al-Biltagi et al. (2009)`: `PMID:19154523`, `DOI:10.1111/j.1651-2227.2008.01213.x` (*Acta Paediatr* 2009;98(4):737–742; retracted 2012 via `PMID:22970440`, *Acta Paediatr* 2012;101(8):891).
  - **12 other retracted pediatric records screened** (`35720028`, `35785143`, `35388323`, `34970330`, `21490744`, `38500520`, `35463694`, `32265066`, `37169565`, `34699311`, `36845635`, `35401730`): `0` non-retraction pooling meta-analyses in Europe PMC citations.

| Review | IDs | Years post-2012 retraction | Handling of `Al-Biltagi 2009` (`PMID:19154523`) | Pooled impact |
|---|---|---|---|---|
| Cochrane CD010391.pub2 | `PMC6513466`, `PMID:24154977` | +1 yr | **Best practice:** excluded citing 2012 retraction (`PMID:22970440`); flagged `Hemilä 2011` as retracted | None |
| Cochrane CD010749.pub2 | `PMC6513032`, `PMID:24936673` | +2 yr | **Best practice:** excluded explicitly citing 2012 retraction (`PMID:22970440`) | None |
| Muley et al. 2015 | `PMC4556859`, `PMID:26357518` | +3 yr | Excluded in Table 1 for multi-ingredient regimen — **did not note retraction** | None on pooled `OR = 0.974 (0.646, 1.469)` |
| **Ghaffari et al. 2021** | **`PMC8223044`, `PMID:34221271`** | **+9 yr** | **Unflagged inclusion:** 1 of 3 intervention trials in Table 3 (`33%`), summarizing `P=0.001` gains without mentioning retraction | Narrative synthesis affected; Fig. 1 extraction discrepancies below |

#### `PMC8223044` (Ghaffari et al., 2021, *Caspian J Intern Med*) — Extraction & Uncertainty Calibration

- **IDs & URL:** `PMC8223044` | `PMID:34221271` | `DOI:10.22088/cjim.12.3.236` | `https://pmc.ncbi.nlm.nih.gov/articles/PMC8223044/`
- **Verified errors:**
  - `Bilan (2014)` Table 1 vs Fig. 1: Table 1 `20.12+/-10.14` vs `25.20+/-8.95` yields Cohen's `d = -0.531 (-0.930, -0.132)`, whereas Fig. 1 plots **`+1.87 (1.40, 2.35)`** (sign flip + 3.5x magnitude mismatch).
  - `Andino (2018/2019)` (`PMID:30380955`): Table 1 lists `759 (n=24)` vs `910 (n=2)` with no SDs; primary abstract states `24` total enrolled and *control higher* (`p=0.0111`). Fig. 1 plots **`+11.48 (9.07, 13.89)`**.
  - `AbdulWahab (2018)` (`PMC5867501`): Table 1 (matching primary Table 1) gives `12.69+/-1.80` vs `13.0+/-1.52` → `d = -0.186 (-0.625, 0.253)`, whereas Fig. 1 plots **`-0.02 (-0.46, 0.41)`**. Ordinary transposition hypothesis: `12.69 -> 12.96` gives `d = -0.024 (-0.46, 0.41)`.
  - `el-Kholy (1990)` (`PMID:2134100`): primary abstract has `22` asthmatic + `18` atopic dermatitis children; Tables 1–2 enter `n=40` with asthma-only means.
  - `Uysalol (2014)` (`PMC4286924`, `PMID:25318349`): primary study enrolled `73` wheezing **toddlers** (~20.8 mo, 3–24 mo eligibility nuance) vs `75` controls; Table 1 enters `n=46` vs `43` without units. Discussion also describes `P=0.07` as *"significantly lower"*.
  - `Khanbabaee (2014)` (`PMID:23312452`): primary abstract states `"100 paediatric asthmatic patients"`, whereas Table 1/Fig. 1 enter `n=150` vs `100` (full text needed for control arm).
  - `Ariaee (2016)` (`PMID:28070530`): mixed-age cohort (`10–50 yr`) pooled inside a pediatric review.
  - `Di Toro (1987)` (`PMID:3630679`): Table 2 hair zinc `100+/-8` vs `147+/-9` yields Fig. 2 `SMD = -5.54 (-6.92, -4.17)` (primary abstract: `99+/-6` vs `147+/-9`, `p<0.05`; implied `t ≈ 18` suggests SEM vs SD, pending 1987 full text).
  - **Methods vs Abstract/Figures wording:** Abstract uses `"standard mean differences"` (matching Figs. 1–2 Cohen's `d`), whereas Methods says `"mean difference"` (`MD`).

| Scenario (Serum Zinc, Fig. 1, Cohen's d) | k | DL SMD (95% CI) | DL p | REML-HKSJ SMD (95% CI) | HKSJ p | I² |
|---|---:|---:|---:|---:|---:|---:|
| As-printed Fig. 1 (digitized CIs) | 15 | **-0.091 (-0.658, 0.477)** | 0.7539 | 0.203 (-1.606, 2.013) | 0.8130 | 96.1% |
| Fix `Bilan` & `AbdulWahab`, drop `Andino` | 14 | **-0.628 (-1.048, -0.208)** | 0.0034 | -0.661 (-1.436, +0.114) | 0.0883 | 93.3% |
| Also fix `el-Kholy` `n=22` & `Uysalol` `n=73/75` | 14 | **-0.625 (-1.037, -0.214)** | 0.0029 | -0.662 (-1.438, +0.114) | 0.0881 | 93.2% |
| Also drop `Ariaee` (adults 10–50 yr) | 13 | **-0.625 (-1.062, -0.188)** | 0.0050 | -0.664 (-1.511, +0.183) | 0.1134 | 93.7% |
| Leave-out `Soliman` (`-4.87`) from corrected 13 | 12 | **-0.336 (-0.648, -0.023)** | 0.0353 | -0.337 (-0.787, +0.113) | 0.1276 | 87.4% |
| Drop `Soliman`, `Wagdy`, & unverified `Kakarash` | 10 | **-0.330 (-0.566, -0.094)** | 0.0061 | -0.337 (-0.660, -0.014) | 0.0427 | 74.9% |

**Epistemic note & independent dissent on `PMC8223044`:** Authors verified from `PMC8223044.xml` are **Ghaffari J, Alizadeh-navaei R, Dabaghzadeh A, Ghaffari N** (*Caspian J Intern Med* 2021;12(3):236–247). Citing one's own prior primary studies in a systematic review is routine in itself; the focus here is strictly on verifiable extraction and denominator discrepancies (including `Ghaffari 2013` `N=175/165` vs `75/65` and `Ghaffari 2014` `n=155/145` vs `144/140`). While DL (the estimator used by Ghaffari et al. 2021) shifts from null (`p=0.7539`) to negative (`p=0.0029–0.0061`) after correcting `Bilan`, `AbdulWahab`, and `Andino`, **REML-HKSJ CIs cross zero in 4 of the 5 corrected scenarios** given extreme residual heterogeneity (`I² = 75–94%`). Claims of a robust "conclusion reversal" are **not** supported across stricter estimators and subsets: see the companion independent sensitivity and dissent report at [research/clinical/zinc-sensitivity/report.md](../zinc-sensitivity/report.md) (which additionally documents the `Behmanesh 2010` arm swap [`+0.16` vs `-0.132`], traces `Uysalol 2014` `46/43` to male counts, confirms `Bilan 2014` PDF omits units, and finds **13/20** DL-significant core scenarios cross zero under REML-mHKSJ, **20/20** cross zero under 95% prediction intervals, and the OA-verified subset excluding unit-missing `Bilan` crosses zero even under DL).

**Hair zinc (Fig. 2):** As-printed (3 studies): DL `SMD = -2.317 (-4.124, -0.510), p = 0.0120, I2 = 95.6%`. Dropping suspected-SEM `Di Toro` and fixing `el-Kholy n=22` (2 studies): DL `SMD = -0.910 (-1.497, -0.323), p = 0.0024, I2 = 60.9%`.

---

## Part 2 — Broader Pediatric Asthma Systematic Reviews & Meta-Analyses

### Major Discrepancies (4 Additional Meta-Analyses)

#### 1. `PMC7607222` (2020, *J Int Med Res*) — SE-as-SD, Incompatible Symptom/Sleep Measures & Uncertain PEFR
- **IDs:** `PMC7607222` | `PMID:31852314` | `DOI:10.1177/0300060519889442` | FP/FORM vs FP/SAL in pediatric asthma (`Emeryk 2016` `PMC5933684`, `PMID:27185164` + `Ploszczuk 2018` `PMC5985608`).
- **Primary proof (separating predose vs 2h post-dose FEV1, and verifying Table 3 measures):**
  - **Predose FEV1 (`Fig. 3a`):** `Emeryk 2016` Table 2 (`n=102/99` per protocol, not `106/105`) reports adjusted arm means with 95% CIs (`0.127–0.236`, `0.160–0.265` L → `SE ≈ 0.0278, 0.0268` L) and adjusted predose contrast **`−0.031 L (95.35% CI −0.093, 0.031)`**. `Ploszczuk 2018` (`PMC5985608`) reports a distinct **predose** contrast of **`−0.02 L (95% CI −0.06, 0.02)`** (EU CTR `2010-024635-16`: `n=166/165`, not `167/168`). `PMC7607222` entered the rounded SEs directly as SDs, yielding `Z=15.85` and `[-0.03, -0.03]`. Adjusted-contrast FE pooling yields **`−0.0233 L [−0.0568, +0.0102], p = 0.1722`** (diagnostic independent-arm SE check: `−0.0300 [−0.0748, +0.0148], p = 0.1897`).
  - **2h post-dose FEV1 (`Fig. 3b`):** Separate from predose — `Emeryk 2016` Table 2 gives **`−0.017 L (−0.089, 0.055)`**, and `Ploszczuk 2018` gives **`0.00 L (−0.04, 0.04)`** (this `0.00` contrast is **2h post-dose**, not predose). Adjusted-contrast FE pooling yields **`−0.0040 L [−0.0390, +0.0310], p = 0.8222, I2 = 0%`** (printed `p = 0.34, I2 = 91%`).
  - **PEFR (`Fig. 3c`, uncertain primary SEs):** `Ploszczuk 2018` Fig. 7 intervals imply SEs `3.69` and **`3.71`** (not printed `3.34`), and `Emeryk 2016` Fig. 6 plots visit levels rather than change-score uncertainties `4.43`/`4.78`. Exploratory bounds span `p = 0.1925` (Ploszczuk Fig. 7 SEs only) to `p = 0.6633` (all four entries treated as SE); because primary change-score uncertainties are unconfirmed, **no definitive PEFR reversal is claimed** (model contrasts are required).
  - **Asthma symptom (`Fig. 5b`) & sleep disturbance (`Fig. 5c`) — incompatible measures (retracted pooled sleep calculation):** `Emeryk 2016` Table 3 (`PMC5933684`) reports **positive adjusted treatment-period levels** (`Mean ± SE`: symptom `0.11 ± 0.03` vs `0.14 ± 0.03`, diff **`−0.03 [−0.11, 0.05], p = 0.440`**; sleep `0.04 ± 0.02` vs `0.10 ± 0.02`, diff **`−0.06 [−0.11, 0.00], p = 0.064`** — lower scores = fewer symptoms/sleep disturbance, favoring FP/FORM). `PMC7607222` **negated** those levels (`−0.11 vs −0.14`; `−0.04 vs −0.10`), mislabeled them as baseline change scores, and entered SEs as SDs (99.6–99.7% weight). Meanwhile `Ploszczuk 2018` Table 3 (`PMC5985608`, `n=164/164`, not `167/168`) reports **actual changes from baseline** (sleep **`−0.52 [0.458]`** vs **`−0.60 [0.512]`**, not plotted `−0.53`). Repairing SEs alone leaves the negation and endpoint mismatch intact; accordingly, the earlier pooled sleep recalculation (`Z 21.83 → 2.57, p = 0.0101`) is **retracted**, and **no corrected pooled symptom or sleep effect is reported**.

| Outcome (Locator) | As-Printed | Revised Primary-Verified Check | Status |
|---|---|---|---|
| Predose FEV1 change, L (`Fig. 3a`, FE) | `-0.030 [-0.034, -0.026]`, `p=1.42e-56` (`Z=15.85`) | Adjusted predose contrasts: **`-0.0233 [-0.0568, +0.0102]`, `p=0.1722`** (diag SE: `-0.0300 [-0.0748, +0.0148]`, `p=0.1897`) | SE-as-SD confirmed; non-significant |
| 2h post-dose FEV1 change, L (`Fig. 3b`, DL/FE) | `-0.008 [-0.025, +0.009]`, `p=0.3428`, `I2=91.4%` | Adjusted 2h post-dose contrasts: **`-0.0040 [-0.0390, +0.0310]`, `p=0.8222`, `I2=0%`** | SE-as-SD confirmed; separated from predose |
| PEFR change, L/min (`Fig. 3c`, DL) | `+1.617 [+0.197, +3.038]`, `p=0.0257`, `I2=74.2%` | Exploratory: Ploszczuk-SE `+0.821`, `p=0.1925`; all-SE `+1.722`, `p=0.6633` | **Uncertain** (primary change-score SEs unconfirmed) |
| 2h FVC change, L (`Fig. 5a`, FE) | `-0.004 [-0.014, +0.006]`, `p=0.4299` | Diagnostic SE (`n=146/153` Ploszczuk T2): `-0.0017 [-0.0509, +0.0474]`, `p=0.9457` | SE-as-SD confirmed; already inconclusive |
| Asthma symptom score (`Fig. 5b`) | `+0.030 [+0.022, +0.038]`, `Z=7.23` (`Emeryk wt=99.6%`) | **No pooled estimate** (`Emeryk T3` level diff `-0.03 [-0.11, 0.05]`, `p=0.440`) | **Incompatible measures** + negated + SE-as-SD |
| Sleep disturbance score (`Fig. 5c`) | `+0.060 [+0.055, +0.065]`, `Z=21.83` (`Emeryk wt=99.7%`) | **No pooled estimate** (prior `p=0.0101` retracted; `Emeryk T3` level diff `-0.06 [-0.11, 0.00]`, `p=0.064`) | **Incompatible measures** + negated + SE-as-SD |

- **Contrast check:** Fig. 4 (FEF25/50/75) used real SDs matching `Ploszczuk 2018` Table 2 (though with `n=167/168` vs `146/153`) and properly showed null results (`p = 0.47, 0.41, 0.40`).

#### 2. `PMC8330866` (2021, *Postepy Dermatol Alergol*) — Raw MD/SE Mixed into Standardized Mean Difference Plots
- **IDs:** `PMC8330866` | `PMID:34377116` | `DOI:10.5114/ada.2020.92519` | Same two pediatric RCTs (`Emeryk 2016` + `Ploszczuk 2018`).
- **Verified errors:**
  - `Fig. 2` (FEV1): enters `Emeryk 2016` **`-0.031, SE = 0.0316`** — verbatim the **raw LS mean difference in litres** (`-0.031 L, 95.35% CI -0.093, 0.031`) — into RevMan's `"Std. mean difference"` box.
  - `Fig. 3` (FVC) & `Fig. 7` (Symptom score): mix raw-unit `Emeryk` SE (`0.032` = **92.9% wt**; `0.0408` = **88.0% wt**) directly with unitless `Ploszczuk` SMDs (`SE = 0.1157` and `0.1104`).
  - `Fig. 4` (FEF25): enters `Emeryk` Table 3 `MEF25 (%)` LS mean diff **`-5.4, SE = 3.2654`** (`-5.4 [-11.8, 1.0]` → `SE = 3.2653%`) alongside `Ploszczuk` Table 2 `L/s` unitless Cohen's `d = 0.0628` (exact recomputation: `0.0630`, `SE = 0.1157`), producing a 10-SD-wide pooled estimate (`SMD = -1.69 [-6.69, 3.31], I2 = 64%, tau2 = 9.58`).

#### 3. `PMC12519440` (2025, *Front Pediatr*) — Triple-Counted Shared Control Arm & Outcome Mislabel
- **IDs:** `PMC12519440` | `PMID:41098501` | `DOI:10.3389/fped.2025.1637284` | Probiotics network meta-analysis in childhood asthma.
- **Verified errors:**
  - Table 1 enters the 4-arm trial `Huang 2018` (`PMC6265750`: LP `n=38`, LF `n=38`, LP+LF `n=36`, Placebo `n=35`) as three separate rows (`2018-1`, `2018-2`, `2018-3`), each paired against the **exact same placebo arm (`n=35`, 18M/17F)**, and Fig. 4H enters all three separately (`n=105` placebo instead of `35`). Combining the 3 active arms per Cochrane Table 6.5.a (`n=112 vs 35`) yields `Cohen d = -0.2392 [-0.6198, +0.1413]` (`SE = 0.1942`) vs naive 3-entry `DL = -0.2217 [-0.4889, +0.0456]` (`SE = 0.1364`, **1.42x artificially narrower**).
  - Table 1 transposes `Huang 2018` placebo age (`7.68+/-2.50` vs primary `7.86+/-2.50`) and prints arm 1 SD `2.1` (primary `2.21`).
  - **Caption mislabel:** Fig. 4 caption labels Panel H `"IgG"`, whereas Results text (`I2 = 95.2%`) and primary `Huang 2018` (`PMC6265750` Table 4) report **`IgE`**.
- **Documented access/resolution limit:** Exact fine-print digits for `Linna Shen 2018`, `Yan Gao 2019`, and `Bing Li 2016` inside the `770x424` composite JPEG (`fped-13-1637284-g004.jpg`) are low-resolution and not re-transcribed; Frontiers direct file access returned HTML rather than a JPEG.

#### 4. `PMC12812725` (2025, *Front Med*) — Mixed Units in Raw MD Plot & GRADE Label Error
- **IDs:** `PMC12812725` | `PMID:41561940` | `DOI:10.3389/fmed.2025.1730100` | Probiotics in pediatric asthma (6 RCTs, `n=731`).
- **Verified errors:**
  - `Fig. 4C` (PEF, raw MD): pools `Chen 2010` (`222.98+/-61.92` vs `238.45+/-54.17`, L/min) and `Zhang 2017` (`288+/-42` vs `216+/-24`, L/min) directly with `Xia 2022` (`75.48+/-8.32` vs `70.65+/-7.29`, consistent with `% predicted`, pending Chinese PDF) → `MD = 21.01 [-29.40, 71.42], I2 = 98.8%`. Dropping `Xia 2022`: `MD = 28.87 [-56.84, 114.58], I2 = 98.0%`. Unit-invariant SMD (3 studies): `0.816 [-0.591, 2.223], I2 = 97.5%`.
  - `Table 2` (GRADE): lists `TNF-alpha (-1.21)`, `IL-4 (-0.66)`, and `IFN-gamma (1.78)` under header `"MD (95% CI)"`, whereas Fig. 5 calculates **`SMD`**.
  - Primary contrast: Unlike `PMC12519440`, `PMC12812725` properly combined `Huang 2018`'s 3 active arms (`n=112 vs 35`), though inheriting `Huang 2018` Table 4's extreme skewness (`SD > 2x mean`) and probable unit typo (`ng/uL` instead of `pg/mL`).

### Minor Discrepancies, Caveats & Verified Consistent Reviews

| Review | IDs | Class | Disposition & Exact Finding |
|---|---|---|---|
| `PMC10364120` (2023) | `PMID:37492220` | Exercise | **Minor reporting/CI errors:** `HIIT BMI MD=-0.06 (-5.58, -0.66)` lies outside its own CI (copy-pasted from Aerobic exercise `-3.12 [-5.58, -0.66]`); dropped minus signs on BMI `(-4.40, 0.44)`, HIIT FEV1 `(5.83, 3.92)`, `<8 wk` FEV1 `(1.45, 3.15)`; OCR `'V'` for minus in PEF `(V2.83, 6.51)` |
| `PMC10696880` (2023) | `PMID:38053076` | Montelukast+FP | **Minor axis-label inversion + HKSJ caveat:** `Fig. 3A` (`RR=1.30`) & `Fig. 5A-B` (`FEV1% +2.65`, `PEF% +3.64`) invert `"Favours [experimental]"`/`"Favours [control]"`; `Fig. 4A` cough score (`I2=92%`) crosses zero under `REML-HKSJ` (`-0.3361 [-0.7212, +0.0489], p=0.0748`) |
| `PMC3549681` (2013) | `PMID:23345983` | Macrolides | **Minor/design caveat:** Pools unpaired pre-post means +/- `SEM` across 6 small studies (`n=3–12`, `I2=89.8%` FEV1, `82.5%` OCS), mixing 1979–1993 TAO with azithromycin/roxithromycin |
| `PMC12384798` (2025) | `PMID:40868515` | Magnesium | **Consistent w/ clinical caveat:** Good practice using HKSJ (`Fig. 5` hosp `DL-HKSJ RR=0.7933 [0.6545, 0.9614], p=0.0248`), but mixes 2 IV + 6 nebulized trials; **nebulized-only (6 trials)** crosses null (`RR=0.8424 [0.6836, 1.0381], p=0.0886`). Outliers noted: `Gurkan 1999` (`SMD=-2.87`), `Devi 1997` (`SMD=-2.07`) |
| `PMC9990504` (2023) | `PMID:36895494` | Magnesium (<5y) | **Consistent:** `RR=1.09 [0.81, 1.45]` accurately reflects non-event probability (avoiding mechanical ventilation: `15/17` vs `13/16`, `1.086`); event RR = `0.627`; SAE RR (`8/661` vs `26/662`) = `0.308` |
| `PMC9478312` (2022) | `PMID:36123839` | Sanfu patching | **Unresolved unit ambiguity:** Reports `FEV1 MD = 1.72 [0.89, 2.65]` (impossible as litres in children; likely `% predicted` or unharmonized units); forest plots unavailable in PMC HTML |
| `PMC8898822` (2022) | `PMID:35265563` | Maternal fish oil | **Best practice:** Properly splits 3-arm `Berman 2016` control (`13+14=27`); `DL OR = 0.9058 [0.7210, 1.1379], I2 = 27.6%` matches printed `OR = 0.91 [0.72, 1.14], I2 = 28%` |
| `PMC10764583` (2024) | `PMID:37145255` | Zinc (21 studies) | **Consistent w/ minor note (corroborates Phase 1 `PMC8223044`):** Excludes retracted `Biltagi 2009` and adult `Ariaee 2016`; accurately reports `Andino (-0.52)`, `Bilan (-0.53)`, `AbdulWahab (-0.19)`, and `el-Kholy n=22 (-1.48)`; minor note: plots `Uysalol 2014` as `0.00 (-0.32, 0.32)` vs `d = -0.214` |

---

## Limitations & Unresolved Records

- **Raw data / paywalled primary studies:** Patient-level files are unavailable for `PMC10698450`, `PMC12927119`, and `PMC6122559`. Full-text PDFs could not be retrieved openly for `Bilan 2014`, `Kakarash 2012`, `Soliman 2015`, `Wagdy 2017`, `Di Toro 1987`, `Behmanesh 2011`, `Ermis 2004`, `Xia 2022` (Chinese), or `PMC9478312` figures.
- **Screening coverage:** `75` PubMed-identified reviews were abstract-only/paywalled; `8` PubMed-PMC IDs returned HTTP 500 from Europe PMC `fullTextXML` (publisher/Cochrane restrictions); `31` additional PubMed-PMC records were metadata-screened only. All `179` records carry explicit dispositions in [screened_reviews.csv](screened_reviews.csv).
- **Non-misconduct boundary:** Every confirmed error above is consistent with detectable analytical, software-input, or editorial failure (e.g., entering SE into SD, raw MD into SMD, unsplit multi-arm controls, copy-pasted CIs, or missing retraction checks). Establishing intent requires primary records and institutional review outside public literature.
