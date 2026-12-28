# Adult and Mixed-Age Clinical Asthma Systematic Reviews and Pooled-Endpoint Audit

**Access date:** 2026-12-28
**Scope:** Adult and mixed-age clinical asthma systematic reviews and meta-analyses (non-Vitamin-D primary reviews), plus downstream pooling checks of retracted, withdrawn, and corrected adult/mixed-age clinical asthma publications.
**Primary note on epistemic separation:** Every numerical, extraction, unit, labeling, and methodological discrepancy reported here is documented strictly from public primary sources and reproducible Python 3 standard-library calculations. Discrepancies are distinct from misconduct; no finding of intent is made or implied.

---

## 1. Summary of Screened vs. Checked Counts

| Stream / Stage | Count | Reconciliation |
|---|---:|---|
| Targeted PubMed PMC OA queries (11 therapeutic classes, `pubmed pmc[filter]`) | 123 unique PMIDs | Exact list in [`screened_reviews.csv`](screened_reviews.csv) (`source_stream = PubMed_PMC_OA_11_classes`) |
| Excluded at title/scope screen (pediatric-only: 31; protocol-only: 8; pediatric zinc review covered separately: 1) | 40 | Logged with reasons in `screened_reviews.csv` |
| Eligible adult/mixed-age PMC OA records queried on Europe PMC `fullTextXML` | 83 | 16 HTTP 404/500 access-limited (`ACCESS_LIMITED_EPMC_XML`); 1 linked 2026 comment response (`PMC13045575`); 66 full-text XMLs scanned |
| Note on raw scan denominator | 88 -> 72 XMLs | Includes 4 pediatric-abstract/title reviews (`PMC8710318`, `PMC12175077`, `PMC12058802`, `PMC3549681`), `PMC8223044` (pediatric zinc, excluded from adult scope), and `PMC13045575` (reply to `PMC11541770`) |
| Phase 1 flagged/retracted/corrected adult & mixed-age clinical records traced downstream | 19 | Logged in [`phase1_flagged_audit.csv`](phase1_flagged_audit.csv) (via OpenAlex, PubMed, and Europe PMC full text) |
| Phase 1 downstream SRs added to `screened_reviews.csv` | 2 | `PMC11999425` (quantitative audit) and `PMC8066118` (qualitative retraction inclusion) |
| **Total rows in `screened_reviews.csv`** | **125** | 123 PubMed PMC OA + 2 Phase 1 downstream SRs |
| **Numerically audited and recalculated reviews (all 11 classes + Phase 1)** | **15** | 4 major discrepancy, 4 moderate discrepancy, 3 minor discrepancy, 1 methodological sensitivity, 3 consistent benchmarks |
| **Audited trial-level rows in [`trial_extraction_audit.csv`](trial_extraction_audit.csv)** | **30** | Direct comparisons against primary trials, ClinicalTrials.gov, retraction notices, or mathematical bounds |
| **Recalculated scenarios in [`recalculated_effects.csv`](recalculated_effects.csv)** | **139** | FE-IV, FE-MH, DL, REML, REML-HKSJ, Raw-Prop, Logit-Prop, and equal-weight arithmetic mean in pure Python 3 stdlib |

Exact class-level screening counts from PubMed (`retmax=25`, `sort=relevance`, `"pubmed pmc"[filter]`, access date 2026-12-28):

| Therapeutic Class | PubMed Query Filter Summary | Total Hits | Fetched |
|---|---|---:|---:|
| ICS-formoterol / SMART / MART | `asthma[Title]` AND (`SMART`/`MART`/`budesonide-formoterol`/`anti-inflammatory reliever`) AND SR/MA | 14 | 14 |
| LAMA add-on | `asthma[Title]` AND (`tiotropium`/`glycopyrronium`/`umeclidinium`/`LAMA`/`triple therapy`) AND SR/MA | 8 | 8 |
| Biologics | `asthma[Title]` AND (`omalizumab`/`mepolizumab`/`benralizumab`/`dupilumab`/`tezepelumab`/`reslizumab`/`biologics`) AND SR/MA | 52 | 25 |
| Macrolides | `asthma[Title]` AND (`azithromycin`/`clarithromycin`/`macrolide`) AND SR/MA | 4 | 4 |
| Bronchial thermoplasty | `asthma[Title]` AND `bronchial thermoplasty` AND SR/MA | 3 | 3 |
| Allergen immunotherapy | `asthma[Title]` AND (`allergen immunotherapy`/`SLIT`/`SCIT`) AND SR/MA | 6 | 6 |
| LTRA / montelukast | `asthma[Title]` AND (`montelukast`/`zafirlukast`/`leukotriene receptor antagonist`) AND SR/MA | 15 | 15 |
| Magnesium sulfate | `asthma[Title]` AND (`magnesium sulfate`/`magnesium sulphate`/`magnesium`) AND SR/MA | 7 | 7 |
| FeNO-guided therapy | `asthma[Title]` AND (`FeNO`/`exhaled nitric oxide`) AND SR/MA | 8 | 8 |
| Breathing exercises / rehab | `asthma[Title]` AND (`breathing exercise`/`pulmonary rehabilitation`/`Buteyko`/`inspiratory muscle training`/`yoga`) AND SR/MA | 8 | 8 |
| Non-VitD supplements / diet | `asthma[Title]` AND (`vitamin C`/`omega-3`/`probiotic`/`weight loss`/`antioxidant`/`Mediterranean diet`/`selenium`/`zinc`/`curcumin`/`quercetin`/`dietary`) AND SR/MA | 27 | 25 |

Automated reference-list cross-check: all 72 downloaded XMLs were checked by DOI and PMID against 155 DOIs and 160 PMIDs flagged as retracted publications or expressions of concern in the Europe PMC asthma retraction/EOC screen. **One** match occurred: `PMC8223044` (Ghaffari et al., 2021) citing retracted `PMID 19154523` (Biltagi 2009); `PMC8223044` is pediatric-only and excluded from adult scope (audited separately). Zero other adult/mixed reviews among the 72 downloaded PMC XMLs cited any of the 155 DOIs / 160 PMIDs.

---

## 2. Major Verified Findings

### 2.1 Dupilumab review (PMC6544936)

- **Citation:** Xiong XF, Zhu M, Wu HX, Fan LL, Cheng DY. *Respiratory Research* (2019);20:108. `PMC6544936` | `PMID 31151443` | `doi:10.1186/s12931-019-1065-3` | OpenAlex citations: **56** | Retracted/corrected status: none indexed.
- **Source URLs:** `https://pmc.ncbi.nlm.nih.gov/articles/PMC6544936/`, `https://clinicaltrials.gov/api/v2/studies/NCT02414854` (QUEST), `https://clinicaltrials.gov/api/v2/studies/NCT02528214` (VENTURE), `https://clinicaltrials.gov/api/v2/studies/NCT01854047` (Wenzel 2016), `https://pubmed.ncbi.nlm.nih.gov/29782217/`, `https://pubmed.ncbi.nlm.nih.gov/29782224/`, `https://pubmed.ncbi.nlm.nih.gov/27130691/`, `https://doi.org/10.1016/j.jaci.2017.11.051` (Weinstein 2018).
- **Registry comparison.** Outcome numbers marked OM use the zero-based order in the ClinicalTrials.gov API. The overall QUEST population in outcome 2 (OM 1) gives the following SDs for changes in pre-bronchodilator FEV1 at week 12. All four arm standard errors round to 0.02 L. See the [trial-level checks](../dupilumab-check.md) for the distinction between adjusted and observed means.
  - `OG000` (Placebo for 200 mg q2w): change `0.15 L`, **SD = `0.36 L`** vs `PMC6544936` Fig 3 `"SD"` = **`0.02 L`** (`18.0x`)
  - `OG001` (Dupilumab 200 mg q2w): change `0.28 L`, **SD = `0.45 L`** vs `PMC6544936` Fig 3 `"SD"` = **`0.02 L`** (`22.5x`)
  - `OG002` (Placebo for 300 mg q2w): change `0.18 L`, **SD = `0.39 L`** vs `PMC6544936` Fig 3 `"SD"` = **`0.02 L`** (`19.5x`)
  - `OG003` (Dupilumab 300 mg q2w): change `0.31 L`, **SD = `0.43 L`** vs `PMC6544936` Fig 3 `"SD"` = **`0.02 L`** (`21.5x`)
  - Substituting these exact CT.gov `OM 1` Week 12 ITT SDs for `Castro 2018` (and `SE * sqrt(n)` for the remaining 3 deduplicated trials) in Fig 3 gives REML **`SMD = 0.307 [0.227, 0.387]`** (`I^2 = 20.5%`, `MD = +0.142 L [0.108, 0.175]`), closely matching the `SE * sqrt(n)` approximation (`0.296 [0.215, 0.376]`, `I^2 = 21.2%`, `MD = +0.146 L [0.112, 0.180]`). *(Note: secondary subgroup/other-week SDs in `NCT02414854` `OM 9` high-dose ICS and `OM 14` EoS `<0.3` are `0.32–0.43 L`; primary `OM 1` is `0.36/0.45/0.39/0.43 L`.)*
  - AQLQ(S) change (CT.gov Weeks 12/36/52 ITT): SD = **`0.97–1.17`** vs Fig 8 `"SD"` = **`0.04–0.06`**
  - ACQ-5 change (CT.gov Weeks 2–52 ITT): SD = **`0.85–1.14`** vs Fig 4 `"SD"` = **`0.04–0.06`**
  - Morning symptom score change (CT.gov Weeks 2–52 ITT): SD = **`0.43–0.84`** vs Fig 6 `"SD"` = **`0.03–0.04`**
  - Evening symptom score change (CT.gov Weeks 2–52 ITT): SD = **`0.45–0.84`** vs Fig 7 `"SD"` = **`0.03–0.04`**
- **Recalculated effects (`audit_pmc6544936.py` -> `recalc_pmc6544936.csv`):**

| Forest Plot | Printed DL SMD [95% CI] | Printed `I^2` | Replicated DL SMD | Corrected `SD = SE * sqrt(n)` REML SMD [95% CI] | Corrected `I^2` | Corrected MD (native units) | Inflation Factor |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fig 3: FEV1 (L) | `4.29 [2.78, 5.81]` | `99%` | `4.29 [2.78, 5.81]` | **`0.296 [0.215, 0.376]`** | **`21.2%`** | `+0.146 L [0.112, 0.180]` | **14.5x** |
| Fig 4: ACQ-5 | `-4.95 [-7.30, -2.60]` | `100%` | `-4.95 [-7.30, -2.60]` | **`-0.290 [-0.454, -0.125]`** | **`66.5%`** | `-0.332 [-0.469, -0.194]` | **17.1x** |
| Fig 5: FeNO (ppb) | `-2.40 [-3.64, -1.17]` | `99%` | `-2.40 [-3.64, -1.16]` | **`-0.489 [-0.743, -0.235]`** | **`83.3%`** | `-31.27 ppb [-36.98, -25.55]` | **4.9x** |
| Fig 6: AM symptom | `-5.09 [-6.40, -3.77]` | `99%` | `-5.09 [-6.40, -3.78]` | **`-0.354 [-0.670, -0.038]`** | **`78.4%`** | `-0.282 [-0.500, -0.065]` | **14.4x** |
| Fig 7: PM symptom | `-4.92 [-5.98, -3.86]` | `98%` | `-4.92 [-5.99, -3.86]` | **`-0.349 [-0.666, -0.032]`** | **`77.9%`** | `-0.281 [-0.501, -0.060]` | **14.1x** |
| Fig 8: AQLQ | `4.39 [1.44, 7.34]` | `100%` | `4.39 [1.44, 7.34]` | **`0.220 [0.113, 0.328]`** | **`40.2%`** | `+0.267 [0.173, 0.362]` | **20.0x** |

- **Other checks.** The effect estimates obtained by converting assumed standard errors to SDs are sensitivity calculations. They cannot recover all original uncertainties from adjusted means.
  1. **Possible mixture of SD and SE inside Fig 5 (FeNO):** `Castro 2018 g1/g2` enter SDs (`47.77–62.12`, yielding SMD `-0.64 / -0.45`), while `Wenzel 2013` (`11.2 / 10.8`) and `Wenzel 2016` (`10.25 / 5.39`) enter SE-scale values (SMD `-5.75 / -3.15`).
  2. **Complete 4-row label swap in Fig 4 (ACQ-5):** Row labeled `Castro 2018 g1` (`n=52/52`) matches `Wenzel 2013`; `Castro 2018 g2` (`n=537/127`) matches `Wenzel 2016`; `Wenzel 2013` (`n=631/317`) matches `Castro 2018 g1`; `Wenzel 2016` (`n=633/321`) matches `Castro 2018 g2`.
  3. **Cohort overlap.** Weinstein 2018 stratified the Wenzel 2016 trial by rhinitis status. Figures 3, 9 and 10 use both publications.
  4. **Base-10 logarithm (`log10`) consistent with conversion as natural log (`ln`) + unreconciled SE + shared placebo in Fig 9 (severe exacerbations):** All 7 primary-registry-verified rows in Fig 9 match **`log10(rate ratio)`** to within **`+/-0.005`**, not `ln(rate ratio)`:

| Fig 9 Row | Primary Registry Rate Ratio | `log10(RR)` | `ln(RR)` | Printed `x` | `exp(x)` (printed) | Printed `SE` | `SE(log10)` vs `SE(ln)` |
|---|---:|---:|---:|---:|---:|---:|---|
| Castro 2018 g1 (QUEST 200 mg) | `0.523 [0.413, 0.662]` (`NCT02414854` OM 0) | `-0.2815` | `-0.6482` | **`-0.28`** | `0.76` | `0.08` | `0.0523` vs `0.1204` |
| Castro 2018 g2 (QUEST 300 mg) | `0.540 [0.430, 0.680]` (`NCT02414854` OM 0) | `-0.2676` | `-0.6162` | **`-0.27`** | `0.76` | `0.08` | `0.0508` vs `0.1169` |
| Rabe 2018 (VENTURE 300 mg) | `0.649/1.597 = 0.406`; abstr `0.41 [0.26, 0.63]` (`NCT02528214` OM 7) | `-0.3872` | `-0.8916` | **`-0.39`** | `0.68` | `0.14` | `0.0981` vs `0.2258` |
| Wenzel 2016 g1 (200 mg q2w) | `0.269/0.897 = 0.300` (`NCT01854047` OM 5) | `-0.5230` | `-1.2043` | **`-0.52`** | `0.59` | `0.18` | `0.1449` vs `0.3337` |
| Wenzel 2016 g2 (200 mg q4w) | `0.415/0.897 = 0.463` (`NCT01854047` OM 5) | `-0.3347` | `-0.7708` | **`-0.33`** | `0.72` | `0.15` | `0.1325` vs `0.3050` |
| Wenzel 2016 g3 (300 mg q4w) | `0.599/0.897 = 0.668` (`NCT01854047` OM 5) | `-0.1754` | `-0.4038` | **`-0.18`** | `0.84` | `0.13` | `0.1292` vs `0.2974` |
| Wenzel 2016 g4 (300 mg q2w) | `0.265/0.897 = 0.295` (`NCT01854047` OM 5) | `-0.5295` | `-1.2193` | **`-0.53`** | `0.59` | `0.18` | `0.1417` vs `0.3263` |
- The [two Weinstein rows](../dupilumab-check.md) require assumptions about combining doses. For the first three rows, the log columns above use reported contrasts rather than quotients of rounded rates. The Wenzel rows use quotients and approximate standard errors assuming independent rate estimates.
- Raising e to the printed rounded logarithm instead of raising 10 reproduces each displayed estimate. QUEST 200 mg illustrates the consequence. A rate ratio of 0.523 appears as 0.76. The precise data-entry process is unknown.
- The reported standard errors cannot all be reconstructed from the trial intervals. Changing the base alone will not recover the weights.
- **Sensitivity analyses.** These alternative pools also change the included comparisons and standard errors. Differences from the published estimate cannot be attributed entirely to the logarithm base.
       - **Phase 3 only (`QUEST 200/300 mg + VENTURE`, `k=3`):** FE-IV / DL / REML = **`0.515 [0.442, 0.601]`** (`I^2 = 0.0%`); **REML-HKSJ = `0.515 [0.367, 0.723]`**.
       - **Deduplicated (`Phase 3 + Wenzel 2016 300 mg q2w`, `k=4`):** FE-IV / DL / REML = **`0.500 [0.430, 0.580]`** (`I^2 = 24.0%`); **REML-HKSJ = `0.500 [0.378, 0.660]`**.
       - *(For reference, as-printed `log10` values shift only slightly on deduplication: `0.727 [0.669, 0.790]` -> `0.734 [0.674, 0.799]` excl. Weinstein -> `0.747 [0.674, 0.828]` Phase 3 only.)*
       - Fig 10 adverse events shift from MH-RR `0.997 [0.960, 1.036]` to `0.989 [0.950, 1.029]`.
     - **Note on primary label:** Primary trials report annualized rate ratios (ARR), labeled `Risk Ratio` in `PMC6544936`.
     - *(Caveat: `Weinstein 2018` g1/g2 rows `-0.70`/`-0.31` map via `10^x` to `0.200`/`0.490`, consistent with `log10`, though the post-hoc subgroup table was not directly retrieved from CT.gov.)*
  5. **Inverted x-axis labels** in Figs 3 and 8 (`Favours [dupilumab]` printed on `<0` left side for positive FEV1/AQLQ outcomes) and **figure-numbering mismatch** (Results text cites Fig 9 for AQLQ, which is Fig 8).
- **Caveat:** Converting `SE * sqrt(n)` for `Wenzel 2016` (pooled across 4 active dose arms) is an approximation; direction and clinical benefit of dupilumab are unchanged by these errors, while standardized magnitudes were overstated ~5x–20x. Ordinary explanation: routine extraction confusion between NEJM/Lancet reported SEs and RevMan SD input fields, plus failure to link secondary post-hoc publications via NCT identifier.

### 2.2 PMC9680989 (Biologics — Tezepelumab): Repeated-measures and post-hoc cohort duplication

- **Citation:** *Journal of Asthma and Allergy* (2022). `PMC9680989` | `doi:10.2147/JAA.S378062` | OpenAlex citations: **21**.
- **Source URLs:** `https://pmc.ncbi.nlm.nih.gov/articles/PMC9680989/`, `https://pubmed.ncbi.nlm.nih.gov/33979488/` (Menzies-Gow 2021, NAVIGATOR), `https://pubmed.ncbi.nlm.nih.gov/33169672/` (Corren 2021a, PATHWAY), `https://pubmed.ncbi.nlm.nih.gov/34358701/` (Corren 2021b, post-hoc PATHWAY), `https://doi.org/10.2147/JAA.S319401` (Emson 2021, post-hoc PATHWAY).
- **Findings (`audit_pmc9680989.py` -> `recalc_pmc9680989.csv`):**
  1. **Fig 3 (FEV1 change [L], printed FE-IV `0.15 [0.12, 0.17]`, `z=11.70` replicated):** Repeats `Menzies-Gow 2021` (NAVIGATOR, `NCT03347279`) and `Corren 2021b` (PATHWAY subgroup) at **four longitudinal timepoints (Weeks 4, 12, 24, 52)** inside one fixed-effects overall diamond. **`90.40%`** of total weight derives from the single NAVIGATOR cohort. Restricting to unique trials at Week 52 (`k=3`) leaves FE-IV `0.159 [0.105, 0.213]` (`z=5.76`; CI width doubles from `0.050` to `0.108` L) and REML `0.177 [0.081, 0.272]`.
  2. **Fig 4 (Exacerbation rate ratio, printed FE-IV `0.60 [0.51, 0.70]`, `z=-6.67` replicated):** **7 of 8 rows (`94.94%` of total weight)** come from **one single trial (`PATHWAY`, `NCT02054130`)** via 4 dose/overall rows of `Corren 2021a`, 2 rows of post-hoc `Corren 2021b`, and 1 row of post-hoc `Emson 2021`; only `Diver 2021` (`CASCADE`, `5.06%`) is independent. Deduplicating to `PATHWAY overall + CASCADE` (`k=2`) yields FE-IV `0.614 [0.458, 0.825]` (`z=-3.24`; CI width doubles from `0.182` to `0.367`).
  3. **Reference mismatch:** `NCT03406079` (SOURCE) is labeled `(18)` in Fig 3, whereas Reference 18 in the XML is Page et al. 2021 (PRISMA 2020).
- **Ordinary explanation & caveat:** Software subgroup-stacking without disabling overall totals in Stata `metan`, plus non-deduplication of secondary post-hoc publications. Direction of benefit for tezepelumab is unchanged, though precision is substantially overstated.

### 2.3 PMC6831397 (LAMA Add-On — Tiotropium): Opposite-sign extraction discrepancies and SE-as-SD inflation

- **Citation:** *Medicine* (2019). `PMC6831397` | `doi:10.1097/MD.0000000000016637` | OpenAlex citations: **10**.
- **Source URLs:** `https://pmc.ncbi.nlm.nih.gov/articles/PMC6831397/`, `https://doi.org/10.1016/j.jaci.2011.04.046` (Kerstjens 2011), `https://doi.org/10.1016/S2213-2600(15)00028-4` (Kerstjens 2015 MezzoTinA, noted via reference list R16), `https://doi.org/10.1016/j.jaip.2015.08.017` (Paggiaro 2016, R21).
- **Verified primary vs. plotted discrepancies (`audit_phase2_classes.py`):**
  - **`Kerstjens 2011` (`"Kerstipens 2011"` in plot):** Primary *JACI* 2011 reports significant **improvements** in peak FEV1 (`+139 mL` 5 ug, `+170 mL` 10 ug, `P<0.0001`) and trough FEV1 (`+86 mL` / `+113 mL`). `PMC6831397` plots **opposite-sign negative SMDs**: **`-1.41 [-1.71, -1.10]`** (Fig 4 peak FEV1) and **`-1.17 [-1.47, -0.88]`** (Fig 5 trough FEV1).
  - **`Kerstjens 2015` (MezzoTinA-asthma):** Primary *Lancet Respir Med* 2015 reports peak FEV1 **improvement** of `+185 mL` (5 ug) / `+223 mL` (2.5 ug), `P<0.0001`. `PMC6831397` plots `Kerstjens a 2015` as **`-0.56 [-0.69, -0.44]`** (Fig 4) and **`-0.15 [-0.27, -0.03]`** (Fig 2 morning PEF).
  - **`Paggiaro 2016` (labeled `Paggiaro a/b 2015`):** Primary reports `+128 / +159 mL` peak FEV1; `PMC6831397` plots SMDs **`+6.54 / +6.72`** (mPEF), **`+4.92 / +6.12`** (peak FEV1), **`+4.60 / +4.23`** (trough FEV1) — consistent with SE-as-SD inflation.
  - **Pooled results:** Printed DL SMDs replicate to 0.00–0.01 (`Fig 2: 3.29 [2.03, 4.55], I^2=99.6%`; `Fig 4: 2.67 [1.47, 3.88], I^2=99.6%`; `Fig 5: 1.90 [0.87, 2.92], I^2=99.3%`). Also mixes multi-dose arms against shared placebos and includes pediatric/adolescent trials (`Szefler 2017`, `Hamelmann 2016/2017`). Sensitivity restricting to positive rows with `SMD < 2.0` drops REML SMDs sharply (`mPEF 0.58 [-0.28, 1.44]`, `peak FEV1 1.38 [1.26, 1.50]`, `trough FEV1 1.01 [-0.01, 2.03]`).
- **Caveat:** Because `PMC6831397` does not print raw arm-level means/SDs on its Stata forest plots, exact arm-level SE-to-SD conversion was not performed for every row; primary RCT verification is documented for the sign-discrepant and largest-outlier studies.

### 2.4 PMC11999425 (Phase 1 Downstream Pooling): Post-retraction ethics sensitivity, Dixit 2020 subgroup extraction error, and population mixing

- **Citation:** *Medicine* (2025). `PMC11999425` | `PMID 40228283` | `doi:10.1097/MD.0000000000041918`. *"Association of obstructive sleep apnea risk with allergic asthma: A systematic review and meta-analysis."*
- **Source URLs:** `https://pmc.ncbi.nlm.nih.gov/articles/PMC11999425/#T1`, `https://pubmed.ncbi.nlm.nih.gov/25003729/` (Guven 2014), `https://pubmed.ncbi.nlm.nih.gov/26708400/` (retraction notice), `https://doi.org/10.4103/jacp.jacp_8_19` (Dixit 2020).
- **Important ethics/validity distinction on Guven 2014 (verbatim retraction notice `PMID 26708400`):**
  > *"This original article, published in the Asian Pacific Journal of Allergy and Immunology, has been retracted from this journal based on an error in the analysis included a patient who has not given informed consent. The authors could not be contacted to provide the explanation. Due to the nature of the error, the Editor-in-Chief and the Associate Editors have decided to retract this article **although this error does not affect the validity of the study.**"*
  - Accordingly, leaving out `Guven 2014` (`N=47`, OSA prevalence `74.5%`) in the sensitivity table below is strictly an **ethics/retraction-status sensitivity**, **not** an exclusion of scientifically invalidated data.
- **Confirmed extraction discrepancy (`Dixit 2020`, `doi:10.4103/jacp.jacp_8_19`):** Table 1 row `[29]` enters `84.21%` for `N=53`. The primary abstract reports `84.21%` specifically for the *uncontrolled asthma* subgroup (`35%` partially controlled; `7.14%` well-controlled). Exhaustive integer partition search over `n1 + n2 + n3 = 53` gives a unique solution: `16/19` (`84.21%`), `7/20` (`35.00%`), `1/14` (`7.14%`), yielding overall prevalence **`24/53 = 45.28%`** (`-38.93 pp`). Caveat: primary full-text PDF table of Dixit 2020 was not directly inspected.
- **Population mixing & CI asymmetry:** Pools pediatric cohort `Tsou 2021` (`N=564,467`, mean age `6.89 +/- 0.02`, prevalence `0.75%`) with adult PSG clinics (`N=30–146`, `I^2 = 99.92%`). Abstract/results report asymmetric OR bounds (`2.24 [1.32, 3.12]` and `3.46 [2.96, 4.94]`), inconsistent with symmetric log-OR Wald intervals.
- **Recalculated Table 1 pooled OSA prevalence (printed: `35.25% [19.92%, 50.57%]`, `audit_phase1_flagged.py` -> `phase1_recalc_pmc11999425.csv`):**
  - Note that the **largest** Table 1 / Fig 2 extraction is **`Dixit 2020` (`84.21%`)**, **not** `Guven 2014` (`74.50%`). Notably, the **equal-weight arithmetic mean** of the 12 Table 1 percentages is **`35.2467%`** (matching the printed `35.25%` to `0.003 pp`) and **`31.6782%`** excluding `Guven 2014`.

| Scenario | `k` | Equal-Wt Mean | Raw-Prop-REML [95% CI] | Logit-REML [95% CI] | `I^2` (Raw) | Note |
|---|---:|---:|---:|---:|---:|---|
| As listed in Table 1 | 12 | `35.25%` (`35.2467%`) | `34.74% [19.32%, 50.16%]` | `27.49% [12.32%, 50.58%]` | `99.92%` | Baseline replication |
| **Excl. Guven 2014 (ethics/retraction-status sensitivity only)** | 11 | `31.68%` (`31.6782%`) | `31.13% [16.12%, 46.14%]` | `23.99% [10.30%, 46.46%]` | `99.93%` | Editors judged study validity unaffected |
| Corrected Dixit 2020 (`24/53 = 45.28%`) only | 12 | `32.00%` (`32.0028%`) | `31.12% [18.38%, 43.86%]` | `24.45% [11.73%, 44.08%]` | `99.92%` | Fixes subgroup-as-overall error (largest row) |
| Excl. Guven 2014 (ethics sensitivity) + corr. Dixit 2020 | 11 | `28.14%` (`28.1394%`) | `26.92% [15.87%, 37.96%]` | `20.99% [9.95%, 38.98%]` | `99.93%` | `-7.82 pp` vs REML baseline (`-8.33 pp` vs printed) |
| Excl. Guven + pediatric Tsou 2021 + corr. Dixit 2020 | 10 | `30.88%` (`30.8783%`) | `29.56% [18.82%, 40.30%]` | `27.20% [17.45%, 39.77%]` | `95.86%` | Adult-only |
| Adult clinic subset (excl. Guven, Tsou, Hirayama, Oka) + corr. Dixit | 8 | `36.06%` (`36.0604%`) | `34.77% [23.87%, 45.66%]` | `33.78% [23.47%, 45.90%]` | `91.28%` | Small PSG/clinic cohorts only |

---

## 3. Additional Class-Level Audits (Remaining 8 Therapeutic Classes + Biologics Benchmarks)

| Class | Review | Disposition | Verified Finding & Recalculation |
|---|---|---|---|
| ICS-formoterol / SMART / MART | `PMC5718039` (*Respir Res* 2017, `10.1186/s12931-017-0687-6`) | Moderate discrepancy | Pre-SYGMA/Novel START review mixing preschool (`Papi 2009`, mean age 2.3y; `Fitzpatrick 2016`, 3.3y, `59.2%` wt) and pediatric (`Martinez 2011`, 10.4y) trials with adults. Printed fixed-effect RRs (`0.56 [0.40, 0.78]` and `1.39 [1.08, 1.79]`) cross 1.0 under DL random-effects (`0.55 [0.28, 1.06]`, `1.34 [0.88, 2.05]`). Table 5 reports `FEV1% SMD 0.415 [-0.102, 0.933], P=0.001` (CI crosses zero; likely Q-test p-value). |
| Macrolides / azithromycin | `PMC6756741` (*Medicine* 2019, `10.1097/MD.0000000000017190`) | Moderate discrepancy | Fig 4 (`FEV1 [L]`) mixes `Brusselle 2013` in `% predicted` (`-0.02 +/- 10.06` vs `-0.90 +/- 11.76`, down-weighted to `0.0%`) with 4 trials in Liters. Small `He 2009` (`n=20/20`) takes `70.1%` FE weight. Excluding `Brusselle 2013` under REML shifts MD from `0.06 [0.01, 0.12]` to `0.101 [0.004, 0.198]` L. Fig 3 exacerbations replicate exactly (`-0.42 [-1.13, 0.30]`, `I^2=87.3%`). |
| Bronchial thermoplasty | `PMC13701635` (*Adv Respir Med* 2026, `10.3390/arm94050077`) | Consistent benchmark | Exact replication across sham vs non-sham stratification (`AQLQ` open-label `0.86 [0.57, 1.15]` vs sham AIR2 `0.19 [-0.10, 0.48]`; treatment-period hospitalization `RR 3.50 [1.26, 9.68]`). |
| Allergen immunotherapy | `PMC11541770` (*WAO J* 2024, `10.1016/j.waojou.2024.100985`) | Methodological sensitivity | Exact replication (`SS SMD -0.36 [-0.52, -0.19]`, `MD -1.26 [-1.64, -0.89]`). Pools chamber-challenge `Horak 2009` with field RCTs (critiqued in 2026 letter `10.1016/j.waojou.2026.101347`). Field-only sensitivity matches 2026 author reply (`PMC13045575`): `MD -1.16 [-1.56, -0.76]`, `SMD -0.30 [-0.44, -0.16]`, `I^2` drops `58.7% -> 41.9%`. |
| LTRA / montelukast | `PMC10543051` (*Clin Respir J* 2023, `10.1111/crj.13629`) | Moderate discrepancy | Fig 3D (`FEV1 SMD`) replicates exactly (`1.15 [0.53, 1.77]`, `I^2=92.1%`). Single outlier `Guo 2019` (`1.37 +/- 0.04` vs `1.19 +/- 0.06`, `SMD = 3.50 [2.88, 4.12]`) drives heterogeneity; all 6 other trials have SD `0.30–0.61` (`SMD 0.56–1.19`). Leave-one-out excluding `Guo 2019` collapses `I^2` from **`92.1% -> 0.0%`** and lowers SMD to **`0.77 [0.59, 0.95]`**. Caveat: primary Chinese PDF (*Acta Med Sin* 2019;32:47–50) was not accessed. |
| Magnesium sulfate | `PMC10420062` (*Front Allergy* 2023, `10.3389/falgy.2023.1211949`) | Consistent benchmark | Fig 2 PEF exact match: FE `8.62 [-4.40, 21.64]`, DL `5.49 [-18.67, 29.65]`, `I^2=51.2%`, `tau^2=296.83`. |
| FeNO-guided therapy | `PMC4771622` (*ERJ* 2016, `10.1183/13993003.01882-2015`) | Minor discrepancy | Fig 1a exacerbations verified consistent (`RR 0.80 [0.63, 1.02]`). Secondary Fig 1d ICS-dose plot (`SMD -0.24 [-0.56, 0.07]`) contains `Syk 2014` (`586 +/- 4234.6` vs `540 +/- 2799.7`, SD ~7.2x mean) and `Calhoun 2012` (`1.617 +/- 1.000` vs `1.610 +/- 1.000`); excluding those two gives `SMD -0.56 [-0.90, -0.22]`, `I^2=35.9%`. |
| Breathing exercises / PR | `PMC7847170` (*Respir Res* 2021, `10.1186/s12931-021-01627-w`) | Moderate discrepancy | Fig 2 AQLQ overall QOL (`MD 0.39 [0.02, 0.76]`) includes `Refaat 2015` with `SD = 6.4` on a 1–7 AQLQ scale (mathematically exceeds change-score upper bound `6.0`; Activity `SD=3.5`, Environment `SD=4.9`). Because huge SD down-weights it to `3.0%`, leave-one-out MD is virtually unchanged (`0.390 [0.015, 0.765]`). |
| Non-VitD supplements / diet | `PMC11575415` (*Allergy Asthma Clin Immunol* 2024, `10.1186/s13223-024-00922-7`) | Minor discrepancy | Fig 2 ACT (`MD 2.41 [1.18, 3.64]`, exact replication) assigns `48.4%` fixed-effect weight to tiny pilot `Li 2022` (`n=4 vs 4`, `SD=0.6`), nearly matching `Liu 2021` (`n=29 vs 26`, `51.6%`). `Liu 2021` alone gives `MD 2.32 [0.61, 4.03]`. |
| Biologics (benchmarks) | `PMC4314644` (*Sci Rep* 2015, omalizumab) & `PMC3609729` (*PLoS ONE* 2013, mepolizumab) | Consistent / minor | `PMC4314644` Fig 2 replicates (`RR 0.63 [0.55, 0.71]`; adult-only excl. `Lanier 2009`: `0.635 [0.557, 0.723]`). `PMC3609729` Figs 4 & 8 replicate (`OR 0.30 [0.13, 0.67]`, `MD 0.05 [-0.04, 0.13]`), with swapped x-axis `Favours` labels on Fig 4 FEV1. |

---

## 4. Phase 1 Summary of Remaining 18 Flagged / Retracted / Corrected Records

Full row-by-row details live in [`phase1_flagged_audit.csv`](phase1_flagged_audit.csv). Highlights:
- **BRONAS (`PMID 23853752`, `doi:10.1186/2193-1801-2-278`, retraction note `PMC4212055`):** Absent ethics approval/consent. All 4 OpenAlex citing works inspected (1 rat study, 1 seahorse study, own retraction note, 1 2025 rat preprint). **0 SRs/MAs pooled it.**
- **UCSF / Sherman Smith (`PMID 9032197`, `PMID 9655725`):** 63 and 102 OpenAlex citations; **0 SR/MA-in-title hits.**
- **Hindawi retracted records (`PMID 35990851`, `35899144`, `36132547`, `35720028`, `35941975`):** **0 clinical pooling MAs identified.**
- **Konno 2015 (`PMID 26414124`, retracted `PMID 27925779`):** Qualitatively included as Ref 44 in `PMC8066118` (*Diagnostics* 2021, no quantitative pooling). Exact *AnnalsATS* retraction notice text was access-limited.
- **Morales 2011 (`PMID 21459857`, retracted `PMID 21228425`):** Cited as background narrative only (`ref B30`) in `PMC12331582` (2025); not pooled.
- **PRISM (`PMID 37268246`, withdrawn stub `10.1016/j.anai.2023.05.029`):** CrossRef confirms withdrawal June 2023 and revised publication as `10.1016/j.anai.2023.11.005` (*Ann Allergy Asthma Immunol* 2024;132:457–462.e2), which `PMC12781320` (2025) cites (retaining stale XML tag `pmid=37268246`).
- **Erin 2006 (`PMID 16840747`, retracted `PMID 21288870` after Imperial College London investigation):** `PMID 36795972` (2023, co-authored by Peter J. Barnes) pooled 4 etanercept/golimumab RCTs and did **not** pool infliximab/Erin 2006. Earlier reviews `PMID 21336739` (2011, paywalled) and `PMC7173749` (2011 Cochrane overview, truncated XML lacking references) remain **unresolved due to access limits**.
- **Reslizumab erratum (`PMID 25890659`):** Tracked/cited by Cochrane anti-IL-5 review `CD010834.pub4`.
- **Out-of-scope exclusion:** `PMID 40535465` is excluded per audit scope assignment (covered separately).

---

## 5. Unresolved Records and Access Limits

1. `16` eligible PMC OA records returned HTTP 404/500 on Europe PMC `fullTextXML` (listed individually in `screened_reviews.csv`).
2. `PMID 21336739` (2011 anti-TNF MA, paywalled) and `PMC7173749` (2011 Cochrane biologics overview, truncated EPMC XML lacking references) — could not verify inclusion/exclusion of retracted `Erin 2006` (`PMID 16840747`).
3. `PMID 27925779` (*AnnalsATS* 2016 retraction notice for Konno 2015) — publisher notice text access-limited.
4. `Dixit 2020` (`doi:10.4103/jacp.jacp_8_19`) primary PDF table and `Guo 2019` (*Acta Med Sin* 2019;32:47–50) primary Chinese PDF — not directly accessed; `Dixit 2020` relies on verified primary abstract + unique integer partition of `N=53`.
5. `PMC11999425` raw prevalence forest plot image — Table 1 rounded percentages reproduce printed REML estimate within `0.51 pp` (exact integer event count for `Dixit 2020` rounded `53 * 0.8421 = 44.63 -> 45`).

---

## 6. Reproducibility Commands (Standalone, Zero External Data Dependencies)

Run directly from a clean copy of this directory (Python 3 stdlib only):

```bash
python3 meta_calc.py
python3 audit_phase1_flagged.py
python3 audit_pmc6544936.py
python3 audit_pmc9680989.py
python3 audit_phase2_classes.py
```

Generated deliverables:
- `screened_reviews.csv` (125 rows)
- `screened_pubmed_metadata.csv` (123 rows, tracked lightweight bibliographic manifest)
- `phase1_flagged_audit.csv` (19 rows)
- `phase1_recalc_pmc11999425.csv` (36 rows)
- `recalc_pmc6544936.csv` (51 rows)
- `recalc_pmc9680989.csv` (12 rows)
- `trial_extraction_audit.csv` (30 rows)
- `recalculated_effects.csv` (139 rows)
