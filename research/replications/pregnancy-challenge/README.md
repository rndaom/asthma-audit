# Independent Challenge of PMID 39155741 (PMC11331189) Table 2 and Multiple-Pregnancy Subset

Target article: Lim M-N, Lee S-H, Kwon J-W. *Allergy Asthma Immunol Res*. 2024 Jul;16(4):434–442 (`doi:10.4168/aair.2024.16.4.434`, `PMID:39155741`, `PMC11331189`).

Scope: Independent attempt to refute two specific anomalies using published primary files and static readers only (no macro execution, no claims of intention, no clinical advice).

## Primary Sources Checked

- **Published PDF (*Allergy Asthma Immunol Res* 2024;16(4):434–442):** Visually inspected pp. 1–9 — Table 1 (p. 437), Figure 2 (p. 438), and Table 2 (p. 439).
- **Official PMC OA XML (`https://pmc-oa-opendata.s3.amazonaws.com/PMC11331189.1/PMC11331189.1.xml`):** Matches the visual PDF verbatim on Table 1 and Table 2.
- **Publisher journal page (`https://e-aair.org/DOIx.php?id=10.4168/aair.2024.16.4.434`):** Links directly to `aair-16-434-s004.xls` with no erratum, corrigendum, or retraction notice displayed.
- **Correction & version status:** PubMed `efetch` (`PMID:39155741`) returns `CommentsCorrections: []`; Crossref (`10.4168/aair.2024.16.4.434`) returns `updated-by: None`; `research/discovery/pmc/versions.csv` lists `PMC11331189,Y,Y,1` (absent from `current.csv`). Sole `v1` in PMC is not separate proof against unindexed publisher updates.
- **Dual static validation of `aair-16-434-s004.xls`:** Verified via two independent static readers (structured spreadsheet reader and pure-Python OLE2/BIFF8 parser in [`check_pregnancy.py`](check_pregnancy.py)). OLE2 directory lists only `Root Entry`, `Workbook`, `\x05SummaryInformation`, and `\x05DocumentSummaryInformation` (no VBA/macro streams; `0` formula cells). Both readers agree verbatim on every checked cell.

---

## 1. Table 2 Adverse Pregnancy Outcome p-Values and CIs (`N = 1,381,845`: `103,126` Cases, `1,278,719` Controls)

| Outcome | Crude `2×2` OR (`95% CI`) | Pearson `χ²` | Printed `P` | Printed OR (`95% CI`) | Log Asym. (`sym_ulp`) | `SE_ci` (`SE_ci/SE_cr`) | `SE_p` (`SE_p/SE_ci`) |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Preterm labor (`2,681` / `28,132`) | `1.1865` (`1.140–1.235`) | `69.9` | `0.2901` | `1.19` (`0.98–1.24`) | `4.72×` (`False`) | `0.0600` (`2.93×`) | `0.1644` (`2.74×`) |
| Placenta previa (`19,388` / `254,465`) | `0.9319` (`0.917–0.947`) | `72.6` | `0.5289` | `1.03` (`0.92–1.05`) | `5.87×` (`False`) | `0.0337` (`4.08×`) | `0.0469` (`1.39×`) |
| Preeclampsia (`516` / `2,557`) | `2.5098` (`2.283–2.759`) | `388.1` | `0.0867` | `1.15` (`0.98–1.76`) | `2.66×` (`False`) | `0.1494` (`3.09×`) | `0.0816` (`0.55×`) |
| Gestational DM (`12,788` / `131,708`) | `1.2328` (`1.209–1.257`) | `449.6` | `0.1021` | `1.13` (`0.91–1.26`) | `1.99×` (`False`) | `0.0830` (`8.40×`) | `0.0748` (`0.90×`) |
| Cesarean section (`48,778` / `519,160`) | `1.3131` (`1.297–1.330`) | `1769.3` | `< 0.0001` | `1.31` (`1.30–1.33`) | `1.98×` (`True`) | `0.0058` (`0.90×`) | — |

*(Note: `SE_ci = (log(UCL) - log(LCL)) / (2 × 1.95996)` and `SE_p = |log(OR)| / z_p` are conditional on symmetric log-scale Wald normal approximations. `sym_ulp` tests whether `log(OR/LCL)` and `log(UCL/OR)` can overlap under `±0.005` rounding of all three printed values. `SE_ci/SE_cr` is descriptive only — unadjusted `2×2` Wald `SE` ignores dependence and weighting. Separately, Cesarean section prints `All = 597,938` vs `48,778 + 519,160 = 567,938`, a `30,000` gap; `567,938 / 1,381,845 = 41.10%`.)*

### What Fails — and What Remains Possible

- **Conditional on symmetric log-scale Wald CIs with any arbitrary common `SE > 0`:** Neither sample size nor variance inflation alters log-interval symmetry or the identity `SE_ci = SE_p`. All four non-significant rows fail half-ULP (`±0.005`) log-symmetry (`sym_ulp = False`, asymmetry `1.99×–5.87×`) **and** diverge between `SE_ci` and `SE_p` (`SE_p/SE_ci` ranges from `0.55×` for preeclampsia to `2.74×` for preterm labor). Only Cesarean section passes `sym_ulp = True`.
- **Unknown dependence, weighting, and clustering:** The mean number of deliveries per woman (`1,381,845 / 1,073,030`) is **not** a general upper bound on variance inflation when cluster sizes are unequal, and the actual within-woman correlation, weighting, and matching/covariance methods are not reported. No variance-inflation upper bound is claimed here.
- **Alternative estimators and data that remain possible without raw data/code:** Asymmetric profile-likelihood, exact, or bootstrap intervals can produce unequal log-scale tails; pairing a non-Wald hypothesis test (likelihood-ratio, score, or conditional/matched test) with a different CI estimator can produce `SE_p ≠ SE_ci`; and unstated exclusions, multivariable adjustment, or different analytic datasets could shift point estimates and intervals relative to the Table 2 counts (e.g., preeclampsia crude `2.51` vs printed `1.15`, placenta previa `0.93` vs `1.03`).

**Conclusion (Q1):** Conditional on symmetric log-scale Wald CIs and a common `SE > 0`, the four non-significant Table 2 rows fail internal consistency regardless of clustering or variance inflation. Without raw data or analysis code, asymmetric profile/bootstrap intervals, different tests, or different underlying datasets cannot be ruled out.

---

## 2. Multiple-Pregnancy Subset Discrepancy (`Table 1` vs `Supplementary Table S4` vs `Figure 2`)

| Source | Total `N` (`Case` / `Control`) | `Multiple` All (`%`) | `Multiple` Case | `Multiple` Control | Row Sum Diff | Crude `2×2` OR (`95% CI`) | Printed OR (`95% CI`) |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Table 1 (p. 437) | `1,381,845` (`103,126` / `1,278,719`) | `22,110` (`1.60%`) | `4,719` | `17,391` | `0` | `3.4780` (`3.366–3.594`) | `3.48` (`3.37–3.36`)* |
| Supp Table S4 (`s004.xls`) | `1,073,030` (`82,790` / `990,240`) | `25,753` (`2.40%`) | `3,967` | `21,785` | `+1` | `2.2373` (`2.161–2.316`) | `2.238` (`2.161–2.316`) |
| Figure 2 parent boxes (p. 438) | `1,381,845` (`103,126` / `1,278,719`) | `63,565` (`4.60%`) | `4,719` | `58,846` | `0` | `0.9941` (`0.964–1.025`) | not printed |
| Figure 2 child boxes (p. 438) | `1,381,845` (`103,126` / `1,278,719`) | `63,564` (`4.60%`) | `4,719` | `58,845` | `0` | `0.9941` (`0.964–1.025`) | not printed |

*\*Table 1 prints an inverted upper CI bound (`3.37–3.36`); adjusted OR prints `3.34 (3.23–3.45)`.*

### Figure 2 Parent vs Child Node Check & Alternative Explanations

- **Figure 2 `63,565` vs `63,564`:** The `63,565` total sums the two **parent `Multi-fetus` boxes**: `15,256` (`≥ 34 yr`) + `48,309` (`< 34 yr`). Summing the underlying **child `Rhinitis` (and `Parity` leaf) boxes** under `Multi-fetus` yields `(1,983 + 13,272 = 15,255)` + `(4,999 + 43,310 = 48,309)` = **`63,564`** (a `1`-unit internal gap in the `≥ 34 yr` `Multi-fetus` branch). Both totals imply the same null crude `OR = 0.9941` (`0.964–1.025`), contrasting with Table 1 (`3.4780`) and S4 (`2.2373`).
- **Subset comparison (S4 vs Table 1):** Methods (p. 435) and Results (p. 437) describe S4 as the *first (or only) pregnancy* subset of Table 1 (`1,073,030 ⊂ 1,381,845`), and S4's Parity row (labeled `Multi-`) matches Table 1's `Primiparity` count (`609,808 = 52,287 + 557,521`). Yet S4 `Multiple` exceeds Table 1 `Multiple` by **`+3,643`** overall (`25,753` vs `22,110`) and **`+4,394`** among controls (`21,785` vs `17,391`).
- **Internal S4 row sum:** `3,967 + 21,785 = 25,752` vs printed `25,753` (`1,073,030 × 0.024 = 25,752.72`).

**Conclusion (Q2):** Under the stated *first/only pregnancy* subset definition, Table 1, S4, and Figure 2 report mutually incompatible multiple-pregnancy counts and crude associations. Without the underlying NHIS extract and SAS code, the specific data-handling or coding error responsible cannot be identified.

---

## Evidence Limits and Reproduction

- Analysis uses published tables, OA XML, journal HTML, PubMed/Crossref metadata, and the static `.xls` supplement only; individual-level NHIS claims data (`M20190910959`) and SAS 9.3 analysis code are not public.
- Reproduce standalone offline, or pass `--xls` to also verify the workbook statically with zero macro execution:

```bash
python3 -W error research/replications/pregnancy-challenge/check_pregnancy.py
python3 -W error research/replications/pregnancy-challenge/check_pregnancy.py --xls <path-to-aair-16-434-s004.xls>
```
