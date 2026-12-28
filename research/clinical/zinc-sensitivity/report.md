# Independent Adversarial Stress-Test & Dissent Report: Ghaffari et al. (2021) (`PMC8223044` / `PMID:34221271`)

**Access date:** 2026-12-28
**Target publication:** Ghaffari J, Alizadeh-navaei R, Dabaghzadeh A, Ghaffari N. *Serum zinc level and children's asthma: A systematic and meta-analysis review article.* *Caspian J Intern Med.* 2021;12(3):236–242. `PMC8223044` | `PMID:34221271` | `DOI:10.22088/cjim.12.3.236` (OpenAlex `W3164867466`).
**Analytical boundary:** Every finding below separates extraction, reporting, and statistical discrepancies strictly from misconduct. No finding infers intent. Ordinary explanations (copy/paste or arm-label swaps, unit mislabeling, digit transposition, rounding, outdated search cutoffs, unverified secondary abstracts) are evaluated alongside every anomaly.

---

## Executive Summary & Headline Verdict

1. **Extraction errors in `PMC8223044` are real — and even more extensive than previously documented.** Direct verification against primary open-access PDFs, PMC XMLs, and PubMed abstracts confirms the previously flagged errors (`Bilan 2014` `+1.87` vs `-0.531`, `Andino 2019` `+11.48` median-only/total-N error, `AbdulWahab 2018` `-0.02` vs `-0.186`, `el-Kholy 1990` `n=40` vs `22`, `Uysalol 2014` male counts `46/43` copied instead of total `73/75`, `Ariaee 2016` adult cohort mean age `35.6 yr`, and unflagged inclusion of 2012-retracted `Biltagi 2009` in Table 3) **and adds a second arm-swap error missed by the prior audit**: **`Behmanesh 2010`** (`10.22038/mjms.2010.5371`) swapped asthma and control arms in Table 1 and Figure 1 (`+0.16` plotted vs true `-0.132` from Abstract / `-0.158` from Table 3).
2. **However, claiming that fixing these errors produces a "robust conclusion reversal" overstates the evidence.** Recomputing every subset across IV fixed-effect, DerSimonian-Laird (DL), REML, Paule-Mandel (PM), **raw and modified Hartung-Knapp-Sidik-Jonkman (HKSJ)** 95% CIs, and **95% prediction intervals (PI)** shows that **severe heterogeneity (`I² = 66%–96%`), estimator fragility, unverified paywalled/unit-missing studies, and observational confounding prevent asserting a robust pooled effect**:
   - The prior audit's headline `-0.628 (p=0.0034)` relies on **DL Wald z-CIs at `I² = 93.3%`**: under **REML Wald** it already crosses zero (`[-1.345, +0.023], p=0.058`), under **REML-mHKSJ** it crosses zero (`[-1.436, +0.114], p=0.088`), and its **95% PI spans `[-3.553, +2.231]`**.
   - Across **all 20 DL-significant core serum scenarios** (`hedges_g_exact`), **REML-mHKSJ crosses zero in 13/20 (65%)** and the **95% prediction interval crosses zero in 20/20 (100%)**.
   - Across all **66 leave-two-out subsets** from the independently corrected pediatric-asthma-only `k=12` set (`S08`), `DL Wald` crosses zero in only `5/66 (7.6%)`, **whereas `REML Wald` crosses zero in `57/66 (86.4%)`, `REML-mHKSJ` in `65/66 (98.5%)`, and `95% PI` in `66/66 (100%)`**.
   - Restricting to **open-access full-text verified pediatric asthma studies** (`S13`, `k=5`: `Ermis`, `Behmanesh`, `Ghaffari 2013`, `Bilan`, `AbdulWahab`) gives `REML-mHKSJ = [-0.720, +0.094], p=0.099`. Dropping unit-missing `Bilan 2014` (`S13b`, `k=4`) turns **even DL Wald non-significant** (`g = -0.260 [-0.560, +0.039], p=0.088`; `REML-mHKSJ [-0.833, +0.296], p=0.228`).
   - **Hair zinc (Figure 2)** collapses to **1 confirmed pediatric asthma study** (`el-Kholy 1990`, `n=22` vs `20`) once suspected-SEM `Di Toro 1987` and recurrent-wheezing `Razi 2012` are excluded; even keeping `Razi 2012` (`k=2`), `REML-mHKSJ` (`df=1`, `t_crit=12.71`) spans `[-4.574, +2.781], p=0.199`.
3. **Downstream & clinical impact is academic, not guideline-level.** Zero major asthma guidelines (`GINA 2026`, `NAEPP 2020`, `NICE/BTS/SIGN NG245`, `SIGN 158`, `CTS 2021`, `ERS/ATS 2014/2020`) cite `PMC8223044`. Among `15` OpenAlex citing records (`10` in Europe PMC, `7` in PubMed), `6` repeat its null serum zinc finding (including the 2024 update meta-analysis `Xue et al., PMC10764583` and the 2025 *Nutrients* review `PMC12389496`, which also propagates `Table 3` / retracted `Biltagi 2009`), while `2` citing reviews (`Antioxidants 2024 PMC11590961`, `Clin Exp Med 2025 PMC12769524`) erroneously cite `PMC8223044` for the **opposite** claim (lower zinc / more severe symptoms).

### Screened vs Checked Summary

| Stream | Screened | Checked in depth | Full-text / abstract verified | Paywalled / access-limited |
|---|---:|---:|---:|---:|
| Primary studies in `PMC8223044` (Tables 1–3 + RBC text) | 21 unique studies (24 table/figure rows) | 24 rows | 8 full-text PDF/XML (`Ermis`, `Behmanesh`, `Ghaffari 2013`, `Bilan`, `Uysalol`, `Ariaee`, `AbdulWahab`, `Rerksuppaphol`); 10 PubMed/OpenAlex abstracts | 1 unretrieved (`Soliman 2014` MJMR); 2 HTTP 403/429 (`Kakarash 2012` PDF, `Wagdy 2017` PDF); 6 paywalled full texts |
| Sensitivity grid (`sensitivity.py`) | 109 scenarios (core + prior + median + MD + LOO + L2O + hair) | 1,642 estimator rows | All self-checked against textbook Student-t/chi-square constants | `MD` restricted where units are missing/ambiguous |
| Downstream citing works (OpenAlex + EPMC + PubMed) | 15 OpenAlex / 10 EPMC / 7 PubMed (union = 15 unique) | 15 / 15 | 8 full-text PMC XMLs + 1 Research Square PDF + 1 CrossRef ref list + 2 PubMed abstracts | 2 paywalled (`Elsevier chapter`, `Gene Reports`); 1 HTTP 403 (`IJPS 2022`); 1 paywalled review abstract (`Curr Allergy Asthma Rep 2026`); 1 non-OA XML (`Cell Rep 2023`) |
| Major asthma guidelines | 6 major guideline bodies | Audited reference lists | 0 citations to `PMC8223044` / `10.22088/cjim.12.3.236` / `PMID:34221271` | None |

**Reproducibility:** Run from the repository root (pure Python 3 stdlib, zero external packages, zero absolute local paths):
```bash
python3 research/clinical/zinc-sensitivity/sensitivity.py
```
Outputs regenerated:
- [primary_inputs_audit.csv](primary_inputs_audit.csv) (`24` rows)
- [sensitivity_grid.csv](sensitivity_grid.csv) (`1,642` rows)
- [downstream_citations.csv](downstream_citations.csv) (`16` rows: 15 citing works + 1 guideline summary)
- [dissent_comparison.csv](dissent_comparison.csv) (`17` structured agreement/dissent rows)

---

## 1. Independent Primary-Source Inputs Audit (`PMC8223044`)

Full study-by-study fields (exact `n`, mean, SD, median/range format, units, eligibility, access limits, and URLs) are in [primary_inputs_audit.csv](primary_inputs_audit.csv). Key new primary-source discoveries beyond the initial Phase 1 audit (`research/clinical/pediatric-reviews/phase1_extraction_audit.csv`) include:

- **`Behmanesh (2010)` (`DOI:10.22038/mjms.2010.5371`, MJMS 53(4):240–244 — FULL-TEXT PDF VERIFIED):**
  - *Primary Persian & English abstracts:* `"Mean serum zinc in patients was 93.93±25.58 mg/dl and in controls was 97.18±23.59 mg/dl; With no statistical difference (p>0.05)."` (`mg/dl` is an apparent unit typo for `µg/dL`.)
  - *Primary Table 3 (p. 242):* Patient `93.3 ± 25.58` vs Control `97.18 ± 23.59`, `P = 0.406`. (Checking the two-sample `t`-test shows `93.93` yields `t = -0.835, p = 0.4035`, matching `P = 0.406`, whereas `93.3` yields `p = 0.319` — indicating a dropped digit `'9'` in Table 3.)
  - *Error in `PMC8223044` Table 1 & Fig. 1:* **Both arms are swapped** (Asthma = `97.18±23.59`, Healthy = `93.3±25.58`), flipping the plotted effect from **`-0.132` (Hedges' `g = -0.131`)** to **`+0.16`**. This swap is also confirmed by `Xue et al. (2024)` (`PMC10764583` Table 1: `93930` vs `97180` ng/dL).
- **`Bilan (2014)` (`Int J Curr Res Aca Rev 2014;2(8):266–273` — FULL-TEXT PDF VERIFIED):**
  - `PMC8223044` mis-cites this paper as *"Int J Curr Res Rev 2014;2:266–173"* (inverted page range).
  - Primary PDF confirms `n=50` vs `50`, `20.12±10.14` vs `25.20±8.95`, `P = 0.009` (`t = -2.656, p = 0.0079`), and **Figure II (95% CI plot, p. 269)** confirms the error bars match SDs (`10.14`/`8.95`), **not** SEMs.
  - **Unit anomaly:** The **entire 8-page PDF omits measurement units**, and numeric values `20.12` / `25.20` are ~3–4× below normal pediatric serum zinc (`~70–100 µg/dL`). If `µmol/L`, `25.2` would be `165 µg/dL` (supraphysiologic). Table II also drops a digit in height (`12.70 ± 14.98 cm`).
  - Confirmed `PMC8223044` Fig. 1 plotted **`+1.87 (1.40, 2.35)`** instead of **`-0.531 (-0.930, -0.132)`**.
- **`Uysalol (2014)` (`PMC4286924`, `PMID:25318349` — FULL-TEXT XML VERIFIED):**
  - **Exact source of wrong denominators:** `PMC8223044` entered `n=46` vs `n=43` because **Table 1 of `PMC4286924` lists `"Gender, male: Control 43 (48.3%), Wheezy 46 (51.7%)"`** right next to the total sample sizes `n:75` vs `n:73`!
  - Population is **wheezing toddlers aged 3–24 months** (mean `17.5±2.4` vs `18.1±2.4` mo), not confirmed bronchial asthma.
  - Units are omitted in Table 2 (`0.70±0.13` vs `0.73±0.15`; numerically consistent with `mg/L` = `70` vs `73 µg/dL`).
- **`Ariaee (2016)` (`PMC5214679`, `PMID:28070530` — FULL-TEXT HTML VERIFIED):**
  - Mean ages are **`35.6 ± 10 yr` (patients)** and **`37.3 ± 11 yr` (controls)** — overwhelmingly an **adult** cohort, violating the pediatric scope.
  - Primary paper contains its own internal glitches (female counts swapped across Table 1 columns; copper means `1001.9 / 993.7 µg/L` pasted inside the `"Zn assay"` text paragraph). `PMC8223044` Table 1 prints `Pv = 0.001`, whereas `t = -2.67, p = 0.009`.
- **`Ghaffari (2013)` (`ZJRMS 2013;15(9):27–30`, `e92851` — FULL-TEXT PDF VERIFIED):**
  - **Internal `N` and unit discrepancies (note on author overlap):** First author J. Ghaffari also authored `Ghaffari 2013` and Table 3 RCT `Ghaffari 2014`. Citing one's own prior primary studies in a systematic review is routine in itself and is not treated as an anomaly here; the audit focuses strictly on the verifiable numerical/unit discrepancies: Methods specifies `µg/L` while Table 2 prints `µg/dl`; Table 2 header prints **`N=75` vs `N=65`** (Welch `p = 0.7316`, matching the abstract's `p = 0.732`) whereas Table 1 sums to `175` vs `165` (`p = 0.597`). Male asthma Zn SD (`72.01`) is **4.7× larger** than female asthma Zn SD (`15.44`), indicating substantial right-skew or outliers.
- **`Ermis (2004)` (`DOI:10.29333/ejgm/81766`, *Eur J Gen Med* 1(1):4–8 — FULL-TEXT PDF VERIFIED):**
  - Clean exact match on serum zinc (`n=41`, `70.6±8.3 µg/dL` vs `n=30`, `78.3±9.2 µg/dL`, `p < 0.01`, explicitly labeled `mean (SD)`). (Incidental primary note: Table 2 magnesium prints `p < 0.01` while abstract states no significant difference.)
- **`AbdulWahab (2018)` (`PMC5867501`, `PMID:29547507` — FULL-TEXT XML VERIFIED):**
  - Table 1 prints `12.69±1.80` vs `13.0±1.52 µmol/L` (`d = -0.186`); abstract prints `12.78±1.8` (`d = -0.132`); `PMC8223044` Fig. 1 plots `-0.02` (matches transposed `12.96`). PubMed `PMID:29547507` carries an **erroneous DOI** (`10.1136/pgmj.52.605.148`; actual `10.3390/children5030042`), and the primary abstract prints uncontrolled-asthma Zn as `"3.62 ± 2.2"` (missing leading `'1'`).
- **`Khanbabaee (2014)` (`PMID:23312452`, paywalled full text):** Abstract states `"100 paediatric asthmatic patients"` (`70.5±22.6` vs `80.9±16.9 µg/dL, p<0.001`), whereas `PMC8223044` entered `n=150` vs `100`. `Xue 2024` Table 1 reports `100` vs `100` (55M/45F each); control `n` remains pending paywalled full text.
- **`Kocyigit (2004)` (`PMID:14742898`, paywalled full text):** Plasma zinc (not serum); abstract reports no numbers. `PMC8223044` entered `n=42/30` (`765.72±167.16` vs `775.74±106.38 µg/L`); `Xue 2024` reports `n=44/32` (`76.57±16.72` vs `77.55±10.64 µg/dL`; same `d ≈ -0.068`).
- **`Kakarash (2012)` (`ipmj.org/journal/vol11/iss0/16/`, PDF HTTP 403):** Abstract confirms `n=50/50`, ages `1–12 yr`, significant difference, but omits means/SDs. `PMC8223044` Table 1 omits SDs yet Fig. 1 plots `SMD = -1.49 (-1.93, -1.05)`. `Xue 2024` lists `SD = 7.78 / 10.08` (`d = -1.557`). Marked secondary-unverified.
- **`Wagdy / Elsayed (2017)` (`DOI:10.21608/zumj.2017.4688`, PDF HTTP 429):** OpenAlex abstract states **`"38 full-term newborn infants diagnosed as having bronchial asthma"`** (vs `PMC8223044` Table 1 `"24-101 months"` and `Xue 2024` `"3.3 / 3.2 yr"`). Reported `249.63 µg/dL` is **2.5–3× normal human serum zinc** (`Xue 2024` notes `"Non-AAS"`).
- **`Soliman (2014)` (`MJMR 2014;25:132–140`, unretrieved):** No PubMed/CrossRef/OA PDF found. Implied `t = -21.1` (`p = 8.5e-99`, `SMD = -4.87`) with almost zero overlap between arms (`49.1±8.5` vs `95.0±10.8`). Excluded by `Xue 2024`.
- **`Table 3` supplementation trials (`PMC8223044`):** All **3/3** rows contain errors or omissions:
  - `Ghaffari (2014)` (`PMID:24960516`): Table 3 lists `n=155` vs `145` (`300`), whereas abstract reports **`n=144` vs `140` (`284` analyzed)**; omits `"placebo"` label. (Author overlap with `PMC8223044` is noted for completeness; focus is on the denominator discrepancy.)
  - `Rerksuppaphol (2016)` (`PMC5178847`): Table 3 places overall admission Zn (`63.8±17.4`, printed as `mg/dL` typo for `µg/dL` in primary) in the Intervention column and reports only the **96-hour null `p=0.693`** (when `n` dropped to `15` vs `14`), omitting significant 24h (`p=0.015`) and 48h (`p=0.042`) PRAM improvements.
  - `Biltagi (2009)` (`PMID:19154523`, **retracted 2012 via `PMID:22970440`**): Included unflagged (9 years post-retraction); Table 3 also enters `n=76` vs abstract `n=60` completed.

---

## 2. Median vs Mean & SD vs SE Stress-Test

1. **Confirmed median-only study — `Andino (2019)` (`PMID:30380955`):** Abstract explicitly reports **`"Median serum vitamin A and zinc levels among control subjects was statistically higher compared to asthmatics (p = 0.0111)"`** with **no IQR, range, mean, or SD** and **`N=24` total enrolled**. `PMC8223044` pooled it as `n=24` vs `n=2` (`SMD = +11.48`), and even `Xue 2024` imputed `SD = mean/3` (`n=24/24`). Because exact IQR/range is paywalled, **neither Wan et al. (2014) nor Luo et al. (2018) transformations can be applied validly** without assuming unobserved dispersion. As an illustrative stress-test only (`S15a`/`S15b`), inserting `Andino` with assumed `n=12/12` and `SD=mean/3` yields `S15a k=13: REML-mHKSJ [-1.543, +0.120], p=0.087` and `S15b k=10: -0.390 [-0.690, -0.090], p=0.016, PI=[-1.179, +0.399]`.
2. **Confirmed range-only study — `Tahan (2006)` (`PMID:16703575`):** Hair zinc reported only as ranges (`4–85` vs `111–175 µg/g`, no median/mean/SD). Properly omitted from Figure 2.
3. **High-probability SEM-entered-as-SD — `Di Toro (1987)` (`PMID:3630679`):**
   - *Hair zinc:* Primary abstract reports `99±6` vs `147±9 µg/g` (`p < 0.05`) in 43 allergic children (22 asthma + 21 eczema) vs 19 healthy; `PMC8223044` Table 2 enters `100±8` (`n=22`) vs `147±9` (`n=19`). Treating `8` and `9` as SDs implies `t = -17.7, p = 3.8e-70` (`SMD = -5.54`) — wildly inconsistent with `p < 0.05`. Converting `8` and `9` as **SEMs** (`SD = SE × sqrt(n) = 37.52` and `39.23`) gives `t = -3.92, p = 9.0e-5` and reduces the effect from **`-5.54` to `-1.23`**.
   - *Serum zinc:* `PMC8223044` Table 1 enters `16.2±0.5` vs `16.2±0.8 µmol/L`, whereas `Xue 2024` reports `1.06±0.11` vs `1.06±0.23 mg/L` (`= 16.2±1.68` vs `16.2±3.52 µmol/L`; note `0.8 × sqrt(19) = 3.49 ≈ 3.52`!). Converting `0.5/0.8` from SEM to SD inflates variance and keeps `d = 0.00` (`S14b`).
4. **Confirmed *true* SD (skewed/extreme) — `Bilan (2014)` and `Ghaffari (2013)`:** `Bilan` Fig. II confirms `10.14`/`8.95` are SDs (not SEMs). `Ghaffari 2013` Table 3–4 reveals male asthma SD = `72.01` vs female asthma SD = `15.44`, flagging marked within-group skewness that weakens normal-theory SMD/MD pooling. `Razi (2012)` hair zinc (`162.43±91.52` vs `236.38±126.44`) has `SD/mean > 0.53`, indicating right-skew.
5. **Unresolved extreme outlier — `Soliman (2014)`:** `49.1±8.5` vs `95.0±10.8` (`t = -21.1, SMD = -4.87`) strongly warrants checking for SEM/SD confusion or selection artifact, which cannot be resolved without the unretrieved *MJMR* PDF.

---

## 3. Combinatorial Sensitivity Grid & Uncertainty Limits (DL vs REML vs PM vs HKSJ vs 95% PI)

All estimates below come directly from [sensitivity_grid.csv](sensitivity_grid.csv) (`1,642` rows across `FE`, `DL`, `DL_HKSJ_raw`, `DL_HKSJ_mod`, `REML`, `REML_HKSJ_raw`, `REML_HKSJ_mod`, `PM`, `PM_HKSJ_raw`, `PM_HKSJ_mod`). Exact Hedges' `g` (`exact J`) and approximate Hedges' `g` (`1 - 3/(4df-1)`) agree to `<= 0.0001` across all scenarios; Cohen's `d` is ~`1%` larger in magnitude than Hedges' `g`.

### Selected Serum Zinc Scenarios (`exact Hedges' g` unless noted; `MD` in harmonized `µg/dL`)

| Scenario | k | I² | DL Wald (95% CI), p | REML Wald (95% CI), p | REML-mHKSJ (95% CI), p | 95% PI | Discordance vs DL |
|---|---:|---:|---|---|---|---|---|
| `S01` As-printed Fig 1 (`printed_smd`) | 15 | 96.1% | -0.091 [-0.658, +0.477], p=0.754 | +0.203 [-1.372, +1.779], p=0.800 | [-1.606, +2.013], p=0.813 | [-6.692, +7.099] | Null across all |
| `S02` Prior audit headline (`cohen_d`, Behm swapped) | 14 | 93.3% | -0.628 [-1.049, -0.208], p=0.0034 | **-0.661 [-1.345, +0.023], p=0.058** | **[-1.436, +0.114], p=0.088** | **[-3.553, +2.231]** | **REML, mHKSJ, PI cross 0** |
| `S05` Prior audit `k=10` (`cohen_d`, Behm swapped) | 10 | 74.9% | -0.330 [-0.566, -0.094], p=0.0061 | -0.337 [-0.597, -0.077], p=0.011 | -0.337 [-0.660, -0.014], p=0.043 | **[-1.223, +0.549]** | **PI crosses 0** |
| `S06` Full indep. corr (incl. Ariaee & Uysalol) | 14 | 93.0% | -0.647 [-1.053, -0.241], p=0.0018 | -0.682 [-1.355, -0.010], p=0.047 | **[-1.445, +0.081], p=0.075** | **[-3.525, +2.161]** | **mHKSJ, PI cross 0** |
| `S07` Indep. corr excl. Ariaee (adults) | 13 | 93.5% | -0.648 [-1.080, -0.217], p=0.0033 | **-0.686 [-1.416, +0.044], p=0.065** | **[-1.519, +0.147], p=0.098** | **[-3.702, +2.330]** | **REML, mHKSJ, PI cross 0** |
| `S08` Pediatric asthma only (excl. Ariaee & Uysalol) | 12 | 94.0% | -0.693 [-1.172, -0.215], p=0.0045 | **-0.728 [-1.522, +0.066], p=0.072** | **[-1.641, +0.184], p=0.107** | **[-3.931, +2.474]** | **REML, mHKSJ, PI cross 0** |
| `S09` `S08` minus Kakarash (HTTP 403) | 11 | 93.5% | -0.610 [-1.092, -0.128], p=0.013 | **-0.655 [-1.512, +0.202], p=0.134** | **[-1.652, +0.342], p=0.174** | **[-4.030, +2.720]** | **REML, mHKSJ, PI cross 0** |
| `S10` `S09` minus Soliman & Wagdy | 9 | 72.2% | -0.379 [-0.623, -0.136], p=0.0023 | -0.384 [-0.647, -0.122], p=0.0042 | -0.384 [-0.720, -0.049], p=0.030 | **[-1.246, +0.477]** | **PI crosses 0** |
| `S11` `S10` minus unit-missing Bilan | 8 | 74.3% | -0.363 [-0.631, -0.094], p=0.0081 | -0.371 [-0.674, -0.069], p=0.016 | **[-0.765, +0.022], p=0.061** | **[-1.367, +0.624]** | **mHKSJ, PI cross 0** |
| `S12` Primary abs/PDF verified (incl. Bilan, Khanb.) | 7 | 77.6% | -0.464 [-0.750, -0.178], p=0.0015 | -0.475 [-0.791, -0.159], p=0.0032 | -0.475 [-0.897, -0.053], p=0.033 | **[-1.523, +0.574]** | **PI crosses 0** |
| `S12b` `S12` minus unit-missing Bilan | 6 | 80.5% | -0.461 [-0.787, -0.134], p=0.0057 | -0.478 [-0.862, -0.095], p=0.014 | **[-1.011, +0.055], p=0.069** | **[-1.795, +0.839]** | **mHKSJ, PI cross 0** |
| `S13` OA full-text verified (incl. Bilan) | 5 | 66.4% | -0.310 [-0.579, -0.041], p=0.024 | -0.313 [-0.591, -0.035], p=0.028 | **[-0.720, +0.094], p=0.099** | **[-1.249, +0.623]** | **mHKSJ, PI cross 0** |
| `S13b` **OA full-text verified, excl. Bilan** | **4** | **67.5%** | **-0.260 [-0.560, +0.039], p=0.088** | **-0.268 [-0.596, +0.060], p=0.109** | **[-0.833, +0.296], p=0.228** | **[-1.671, +1.135]** | **ALL cross 0** |
| `S19` `S10` excl. `Ghaffari 2013` (N/unit check) | 8 | 67.9% | -0.436 [-0.701, -0.170], p=0.0013 | -0.440 [-0.727, -0.152], p=0.0028 | -0.440 [-0.816, -0.063], p=0.028 | **[-1.358, +0.479]** | **PI crosses 0** |
| `S19b` `S11` excl. `Ghaffari 2013` & `Bilan` | 7 | 71.9% | -0.426 [-0.733, -0.118], p=0.0067 | -0.432 [-0.775, -0.088], p=0.014 | **[-0.890, +0.027], p=0.061** | **[-1.553, +0.690]** | **mHKSJ, PI cross 0** |
| `MD02` Harmonized MD (`µg/dL`, `k=9`) | 9 | 75.7% | -5.23 [-8.60, -1.87], p=0.0023 | -5.25 [-8.74, -1.77], p=0.0031 | -5.25 [-9.50, -1.01], p=0.021 | **[-16.78, +6.27]** | **PI crosses 0** |
| `MD05` OA full-text MD (`µg/dL`, excl. Bilan) | 4 | 22.3% | -4.35 [-7.51, -1.19], p=0.0070 | -4.26 [-7.69, -0.84], p=0.015 | **[-9.82, +1.30], p=0.092** | **[-15.65, +7.12]** | **mHKSJ, PI cross 0** |
| `MD06` Unambiguous units MD (`µg/dL`, `k=3`) | 3 | 84.7% | -8.79 [-16.54, -1.04], p=0.026 | -8.90 [-17.74, -0.05], p=0.049 | **[-28.71, +10.92], p=0.193** | **[-117.91, +100.11]** | **mHKSJ, PI cross 0** |

**Primary-discrepancy sensitivity checks (all on `S10 k=9`, exact Hedges' `g`):** Substituting `AbdulWahab` abstract `12.78` (`S16`: mHKSJ `p=0.033`), `Behmanesh` Table 3 `93.3` (`S17`: mHKSJ `p=0.028`), or `Ghaffari 2013` Table 2 header `n=75/65` (`S18`: mHKSJ `p=0.028`) leaves `S10` essentially unchanged (`g = -0.379` to `-0.389`), though **all 95% PIs still span ~`[-1.25, +0.49]`**.

### Influence Diagnostics (from `S08`, `k=12` pediatric asthma only, exact Hedges' `g`)

- **Leave-One-Out (12 subsets, `k=11`):** `DL Wald` crosses zero in **`0 / 12`**, `REML Wald` crosses zero in **`11 / 12`** (only dropping `Wagdy 2017` yields `REML p = 0.026`, yet even then `REML-mHKSJ = [-1.814, +0.023], p = 0.055`), and **`REML-mHKSJ` crosses zero in `12 / 12 (100%)`**.
- **Leave-Two-Out (66 pairs, `k=10`):** `DL Wald` crosses zero in **`5 / 66 (7.6%)`**, `REML Wald` crosses zero in **`57 / 66 (86.4%)`**, **`REML-mHKSJ` crosses zero in `65 / 66 (98.5%)`** (sole exception: dropping `Soliman 2014` + `Wagdy 2017`, `g = -0.515 [-0.917, -0.113], p = 0.018`, **whose 95% PI still spans `[-1.740, +0.711]`**), and **`95% PI` crosses zero in `66 / 66 (100%)`**.

### Hair Zinc (Figure 2)

| Scenario | k | I² | DL Wald (95% CI), p | REML-mHKSJ (95% CI), p | 95% PI | Caveat |
|---|---:|---:|---|---|---|---|
| `H01` As-printed Fig 2 | 3 | 95.6% | -2.317 [-4.124, -0.510], p=0.012 | **[-8.975, +4.141], p=0.254** | **[-40.34, +35.50]** | Includes suspected-SEM `Di Toro` + `n=40` `el-Kholy` + wheezing `Razi` |
| `H02` Fix `el-Kholy n=22`, `Di Toro` as SD | 3 | 95.6% | -2.321 [-4.210, -0.432], p=0.016 | **[-8.795, +4.003], p=0.248** | **[-39.42, +34.63]** | `Di Toro` `t=-17.7` conflicts with `p<0.05` |
| `H03` Fix `el-Kholy n=22`, `Di Toro` SEM→SD | 3 | 45.3% | -0.961 [-1.380, -0.543], p=6.9e-6 | -0.964 [-1.896, -0.031], p=0.047 | **[-5.253, +3.326]** | `Razi` is wheezing; `Di Toro` subgroup unverified in abstract |
| `H04` Drop `Di Toro`, keep `el-Kholy` + `Razi` | 2 | 59.5% | -0.897 [-1.464, -0.330], p=0.0019 | **[-4.574, +2.781], p=0.199** | NA (`k<3`) | `k=2` gives `df=1, t_crit=12.71`; `Razi` is wheezing |
| `H05` Confirmed pediatric asthma only | 1 | — | -1.260 [-1.912, -0.608] (`el-Kholy`, p=0.00015) | NA (`k=1`) | NA (`k=1`) | Single 1990 study (`n=22` vs `20`) |

---

## 4. Downstream Citation & Clinical Guideline Impact

Queries executed 2026-12-28 across OpenAlex (`filter=cites:W3164867466`), Europe PMC (`MED/34221271/citations`), and PubMed (`elink pubmed_pubmed_citedin id=34221271`) returned **`15` unique citing works** (OpenAlex `15`, Europe PMC `10`, PubMed `7`; full table in [downstream_citations.csv](downstream_citations.csv)):

- **Repeat `PMC8223044`'s null serum zinc conclusion (`6/15`):**
  - `Xue et al. (2024)` (`PMC10764583`, *Biol Trace Elem Res*): **updated meta-analysis** (21 studies, 2,205 children) explicitly citing Ghaffari 2021 as having *"failed to support the association of serum zinc with asthma in children"* to motivate re-analysis (pooled `SMD = -0.38 [-0.60, -0.17], I² = 82.6%`). *(Incidental note: `Xue 2024` also contains secondary extraction quirks — mislabeling SMD `-0.41` as `"0.41 μg/dl"`, imputing `SD = mean/3` for `Andino`, and printing `0.07` for `Uysalol` `0.70 mg/L`.)*
  - `Nutrients (2025)` (`PMC12389496`, Ref 33 & summary table): **propagates all three** `PMC8223044` claims — null serum zinc (`I² = 96.1%`), consistently lower hair zinc (`I² = 95.6%`), and Table 3 (*"all three intervention studies found that zinc administration improved clinical symptoms and pulmonary function"*), inadvertently carrying forward the 2012-retracted `Biltagi 2009` trial without disclosure.
  - `J Asthma Allergy (2022)` (`PMC9420923`, Ref 121), `World J Clin Pediatr (2024)` (`PMC11212756`, Ref 3), `Diagnostics (2026)` (`PMC13762352`, Ref 20), and Research Square preprint `10.21203/rs.3.rs-10595741/v1` (Ref 16).
- **Misstate `PMC8223044`'s direction (`2/15`):**
  - `Antioxidants (2024)` (`PMC11590961`, Ref 117): cites Ghaffari 2021 for *"lower serum levels of Zn"* in asthmatics.
  - `Clin Exp Med (2025)` (`PMC12769524`, Ref 21): cites Ghaffari 2021 for *"patients with lower serum zinc levels tend to experience more severe symptoms"*.
- **Generic matrix citation (`1/15`):** `Eur J Pediatr (2022)` (`PMC9560878`, Ref 21).
- **Unresolved/paywalled citation text (`6/15`):** 2 paywalled Elsevier records, 1 HTTP 403 (`IJPS 2022`), 1 non-OA XML (`Cell Rep 2023`), 1 CrossRef-only ref (`PRCM 2025`), 1 paywalled review abstract (`Curr Allergy Asthma Rep 2026`).
- **Clinical guidelines (`0` citations):** None of `GINA 2026`, `NAEPP 2020`, `NICE/BTS/SIGN NG245 (2024)`, `SIGN 158 (2019)`, `CTS 2021`, or `ERS/ATS (2014/2020)` cite `PMC8223044` (or its DOI/PMID).

---

## 5. Independent Dissent & Robustness Limits

Structured item-by-item comparison is in [dissent_comparison.csv](dissent_comparison.csv).

- **Where this audit AGREES with the prior Phase 1 audit:** All extraction anomalies in `Bilan 2014` (sign/magnitude), `Andino 2019` (`+11.48`, total `N=24`), `AbdulWahab 2018` (`-0.02` vs `-0.186`), `el-Kholy 1990` (`n=40` vs `22`), `Uysalol 2014` (`n=46/43` vs `73/75`, wheezing toddlers), `Ariaee 2016` (adult cohort), `Di Toro 1987` (suspected SEM), and unflagged 2012-retracted `Biltagi 2009` in Table 3 are **confirmed**.
- **Where this audit DISSENTS or QUALIFIES the prior Phase 1 claim:**
  1. **Author verification:** Primary PubMed, PMC, and OpenAlex records establish that `PMC8223044` is authored by **Ghaffari et al. (2021)** (*Caspian J Intern Med* 12(3):236–242).
  2. **Missed arm swap (`Behmanesh 2010`) & missed `n` correction (`Khanbabaee 2014`):** Leaving `Behmanesh` swapped (`+0.16` vs `-0.132`) and `Khanbabaee` at `n=150` understated the negative shift slightly inside the DL-only set (`-0.330` vs `-0.384`), though neither change resolves the underlying heterogeneity or uncertainty limits.
  3. **Overstated `"conclusion reversal"` headline:** Framing `PMC8223044` as flipping from `"null -0.09 to -0.63 p=0.0034 and remaining -0.33 p=0.0061"` **presents DL Wald z-intervals as definitive under `I² = 75%–94%`**. Under standard modern random-effects inference (`REML-mHKSJ` and `95% PI`), **`S02`, `S06`, `S07`, `S08`, `S09`, `S11`, `S12b`, `S13`, `S13b`, `S19b`, `MD05`, `MD06`, `12/12` LOO runs, and `65/66` L2O runs all cross zero**, and **100% of `k >= 3` prediction intervals cross zero**.
  4. **Unverified & confounded evidence base:** Even where `S10` (`k=9`) and `S05` (`k=10`) remain narrowly significant under `REML-mHKSJ` (`p = 0.030` and `0.043`), **all included studies are observational case-control or cross-sectional designs** vulnerable to acute-phase redistribution of zinc during inflammation, fasting/assay differences, corticosteroid confounding, dietary/socioeconomic confounding, and publication bias. Notably, `S10` still relies on unit-missing `Bilan 2014` and paywalled abstracts (`el-Kholy`, `Khanbabaee`, `Kocyigit`, `Di Toro`); removing `Bilan 2014` alone causes `REML-mHKSJ` to cross zero (`p = 0.061`).
  5. **Hair zinc overstatement:** `H04` (`k=2`, DL `p=0.0024`) mixes 1 confirmed asthma study (`el-Kholy 1990`) with 1 recurrent-wheezing toddler study (`Razi 2012`), fails `REML-mHKSJ` (`p=0.199`), and leaves only `k=1` asthma study when restricted cleanly.

### Honest, Defensible Summary Statement

> *Ghaffari et al. (2021) (`PMC8223044`) contains multiple severe, objectively verifiable extraction and reporting errors — including two sign/arm-direction reversals (`Bilan 2014`, `Behmanesh 2010`), an implausible `+11.48` median-based SMD (`Andino 2019`), male-count/allergic-total denominator errors (`Uysalol 2014`, `el-Kholy 1990`), an adult cohort (`Ariaee 2016`), denominator/unit discrepancies in `Ghaffari 2013` (`N=175/165` vs `75/65`, `µg/L` vs `µg/dl`) and `Ghaffari 2014` (`n=155/145` vs `144/140`), and unflagged inclusion of a 2012-retracted trial (`Biltagi 2009`) in Table 3. Correcting these errors shifts point estimates negative (around SMD `-0.3` to `-0.7`), rendering the review's published null summary unreliable. However, due to extreme heterogeneity (`I² = 66%–94%`), `REML-mHKSJ` intervals crossing zero in most subsets (including 100% of strict OA-only and leave-one-out sets), 95% prediction intervals crossing zero in **100%** of scenarios, missing/paywalled primary data, and observational confounding, these corrected data **cannot support a strong or definitive claim** of a robust, generalizable serum or hair zinc deficit in pediatric asthma.*

---

## 6. Ordinary Explanations, Caveats & Unresolved Records

- **Ordinary explanations:** Digit transposition (`12.69` → `12.96`), column misreading (`Uysalol` male `46/43` vs total `73/75`), arm-order reversal (`Behmanesh`), and stale bibliography/retraction checks (`Biltagi 2009`) are common in small, manually extracted systematic reviews using STATA without dual-extraction verification. None of these findings implies misconduct.
- **Unresolved / access-limited primary records:**
  - `Soliman (2014)` (*MJMR* 2014;25:132–140): no online abstract/PDF located.
  - `Kakarash (2012)` (*IPMJ* 2012;11:698–703): landing page accessible, PDF HTTP 403.
  - `Wagdy / Elsayed (2017)` (`10.21608/zumj.2017.4688`): OpenAlex abstract retrieved, ZUMJ PDF HTTP 429.
  - `Di Toro (1987)`, `el-Kholy (1990)`, `Kocyigit (2004)`, `Khanbabaee (2014)`, `Andino (2019)`, `Razi (2012)`, `Tahan (2006)`, `Carneiro (2011)`, `Arik Yilmaz (2011)`: abstracts verified via PubMed; full texts paywalled or unavailable online.
  - `Ghaffari (2014)` (`PMID:24960516`): PubMed abstract verified; WHO EMRO page returned HTTP 404.
- **Methodological note:** Standard Riley 95% prediction intervals assume approximately normal random effects; with small `k` and skewed observational studies, even these wide PIs may be optimistic.
