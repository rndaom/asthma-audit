# Regression Column Audit: `PMC8339740.1` and `PMC7027329.1`

Standalone, offline-reproducible verification of regression table columns in two observational asthma studies (`direct_asthma`, biomarker/prognostic designs — not treatment trials). Checked `2026-12-28` against cached primary PMC OA XMLs and PubMed E-utilities.

## PubMed Status & Primary Sources

- **`PMC8339740.1`** — *Journal of Thoracic Disease* (2021), *"The association between serum apolipoprotein B and fractional exhaled nitric oxide in bronchial asthma patients"*. PubMed: [PMID:34422348](https://pubmed.ncbi.nlm.nih.gov/34422348/) | PMC: [PMC8339740](https://pmc.ncbi.nlm.nih.gov/articles/PMC8339740/) | DOI: [10.21037/jtd-20-3314](https://doi.org/10.21037/jtd-20-3314) | OA XML: [PMC8339740.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC8339740.1/PMC8339740.1.xml) (`SHA-256: 3de9c8aa2e6eaa7b35ae55072fa1734e4132c5b2f4382e9297ff97e51c931952`). PubMed `PublicationType`: `Journal Article`; no linked erratum, retraction, or expression of concern.
- **`PMC7027329.1`** — *Experimental and Therapeutic Medicine* (2020), *"Expression of lncRNA MEG3 in asthma with different phenotypes and its relationship with course of disease"*. PubMed: [PMID:32104286](https://pubmed.ncbi.nlm.nih.gov/32104286/) | PMC: [PMC7027329](https://pmc.ncbi.nlm.nih.gov/articles/PMC7027329/) | DOI: [10.3892/etm.2020.8414](https://doi.org/10.3892/etm.2020.8414) | OA XML: [PMC7027329.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC7027329.1/PMC7027329.1.xml) (`SHA-256: 5b9788dc60c15806c55ef942687d221b11a2e4d46a559acbc8d245d384aa5b11`). PubMed `PublicationType`: `Journal Article`; no linked erratum, retraction, or expression of concern.

## Summary Findings

### 1. `PMC8339740.1` — Transformed-Column Presentation Error (`exp(SE)`)

Audit file: [pmc8339740_tables3to5_audit.csv](pmc8339740_tables3to5_audit.csv) (`45` data rows: `33` non-reference univariate + `12` multivariate across Tables 3–5; Table 5 lists `4` multivariate predictors rather than `5`). All three tables also print `Never (ref.) = 1.00` (`exp(0)`) in the univariate `Standard error` column (recorded in [regression_columns_summary.json](regression_columns_summary.json)).

- **Literal `SE` contradicts printed `P`:** `33/33` non-reference univariate rows fail normal `z` overlap when `SE_printed` is taken literally, including extreme values such as `1.582.717.20` (Table 3, Current smoker) and `9,825,279.63` (Table 4, Current smoker).
- **Consistent with `exp(SE)` transform:** Recovering `SE_rec = ln(SE_printed)` (using printed-rounding envelopes of `±0.005` on 2-dp values, `±0.0005` on 3-dp Table 5 Age, and `0 < SE < ln(1.005) ≈ 0.00499` where `SE_printed = 1.00`) overlaps printed `P` on **`31/33`** univariate rows under normal `z` and **`32/33`** under `t` (`N=167`, `df=165`, and `N=93`, `df=91`). The single remaining row under `t` is Table 4 Current smoker (`β = -15.98`, `ln(9,825,279.63) = 16.1005`, `t = -0.9925`), yielding `p = 0.3224` (`df=165`) and `0.3236` (`df=91`) vs printed `0.33` (within `0.0014` of the `0.325` rounding boundary, consistent with a smaller complete-case `FEV1` sample).
- **Multivariate columns intact:** **`12/12`** multivariate rows (`4` in Table 3, `4` in Table 4, `4` in Table 5) reproduce their printed `P` directly from raw `β / SE` under `z`, `t(N=167)`, and `t(N=93)`.
- **Additional minor discrepancies:** Methods specifies `"Multiple linear regression"` (matching `R² = 0.07, 0.11, 0.46`), whereas all three table footnotes say `"logistic regression"`. Results prose cites `P<0.001` for multivariate `Apo B` (Table 5 prints `P=0.001`) and `P<0.01` for univariate `PFT-proven asthma` (Table 5 prints `P<0.001`).

### 2. `PMC7027329.1` — Multi-Column Mathematical Contradictions

Audit file: [pmc7027329_table5_audit.csv](pmc7027329_table5_audit.csv) (`7` rows, Table V). Unlike `PMC8339740.1`, no column shift, `B↔Exp(B)` swap, `ln/exp` transform, or `Wald↔t/z` relabeling reconciles Table V:

- **`exp(B) != Exp(B)`:** `7/7` rows fail within `±0.0005` rounding of `B`.
- **`Wald != (B / S.E.)²`:** `7/7` rows fail within `±0.0005` rounding of `B` and `S.E.` (6 by orders of magnitude; `MEG3` is closest at `4.717` vs `4.732`, outside the rounded interval).
- **`P != P(χ²₁ ≥ Wald_printed)`:** `6/7` rows fail (for 4-level `Inflammatory phenotype`, `df=3` yields `P = 0.0021` vs printed `0.011`).
- **Impossible `Exp(B)` CIs:** `2/7` rows print negative lower bounds (`Smoking: −0.624–2.572`, `Living environment: −0.715–2.624`), failing linear `B ± 1.96·S.E.` intervals too; `Working (learning) environment` prints `Exp(B) = 3.242` outside its own CI (`1.135–2.165`); `History of respiratory disease` and `Working` print `95% CIs` excluding `1.0` despite `P > 0.05`.
- **Cross-checks vs Tables III, IV & prose (`N=119`: `42` recurrence, `77` non-recurrence):**
  - `MEG3 > 3.48`: crude `2×2` `OR = 0.121` (`ln OR = −2.113`, protective, matching prose `"independent protective factor"`), opposite in sign to Table V `B = +1.492, Exp(B) = 7.862` under Table IV coding `≤3.48=0; >3.48=1`.
  - `Living environment`: Table III gives `χ² = 0.184, P = 0.668`, contradicting Results prose claiming it differed at `P < 0.050`.
  - `Course of disease`: crude `SE(ln OR) = 0.404` vs Table V `S.E. = 0.043`.
  - Table III `BMI` and `Sex` list identical counts (`23/19` vs `45/32`, `χ² = 0.150, P = 0.698`), and `Inflammatory phenotype` sums to `44` (recurrence) and `75` (non-recurrence) vs header `n = 42` and `n = 77` (`χ² = 9.698, P = 0.0213`).
  - Results prose states SPSS `Forward: LR` and omits `Smoking` from the non-independent narrative, while Table V lists all 7 predictors.

## Reproduction

```bash
python3 -W error analyze_regression_columns.py
```

Uses Python 3 standard library only and runs offline with zero external path dependencies.
