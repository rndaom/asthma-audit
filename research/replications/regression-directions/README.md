# Counter-Hypothesis Challenge: `PMC12763992.1` & `PMC12634400.1` Regression Tables

Check date: `2026-12-28`
Reproduce standalone (zero cache directory or sibling directories required):
`python3 -W error research/replications/regression-directions/analyze_regression_directions.py`
Optional flags: `--verify-xml` (re-verify against cached XMLs), `--check-live` (refresh PubMed/Crossref/citing caches into local cache).
Outputs: [`analyze_regression_directions.py`](analyze_regression_directions.py) (`OFFLINE-REPRODUCIBLE` default; embedded frozen Tables 3 & 4 + verified `files.csv` SHA-256 digests), [`pmc12763992_table3_audit.csv`](pmc12763992_table3_audit.csv) (`12/12` Table 3 rows), [`pmc12634400_table4_audit.csv`](pmc12634400_table4_audit.csv) (`7/7` Table 4 rows), [`replications_summary.json`](replications_summary.json).
Both source XMLs are SHA-256 verified against `research/fulltext/direct/files.csv`; both appear as sole `versions = 1` in `research/discovery/pmc/versions.csv` (`0` entries in `current.csv`; sole `v1` is not separate proof against unindexed publisher updates).

---

## 1. Challenge 1 — `PMC12763992.1` (*BMC Pulm Med* 2025, `PMID:41299451`, `10.1186/s12890-025-04044-7`)

**Question tested:** Do the negative-`B` rows in Table 3 reflect an inverted clinical conclusion, or a reciprocal/sign inconsistency between `B` and `Exp(B)`/`95% CI`?

- **Full Table 3 check (`12/12` rows, half-ULP bounds `B ± 0.0005`):**
  - **All 4 univariate negative-`B` rows** report `Exp(B)` and `95% CI` consistent with **`exp(-B)`** within 3-decimal rounding of `B` (e.g., `FEV1`: `B = -2.902`, `exp([2.9015, 2.9025]) = [18.2014, 18.2196]`, containing printed `18.203`; `CRS`: `2.744` vs `exp(1.010)=2.746`; `NP`: `2.727` vs `exp(1.003)=2.726`; `FVC`: `3.350` vs `exp(1.209)=3.350`).
  - **All 5 univariate positive-`B` rows** and **all 3 multivariate rows** (including `FEV1 B = -0.538 → Exp(B) = 0.584`) are consistent with standard **`exp(+B)`**.
- **Raw Tables 1–2 descriptive direction & prose check:**
  - **`CRS` & `NP`:** Raw Switch-vs-Continued odds ratios agree closely with printed `Exp(B)` (`CRS`: `(13/10)÷(9/19) = 2.7444`; `NP`: `(12/11)÷(8/20) = 2.7273`), whereas `B` carries the opposite sign.
  - **`FVC` & `FEV1`:** Median lung function is lower in Switch (`FVC`: `2.14` vs `1.84 L`; `FEV1`: `2.01` vs `1.48 L`). Results prose states that each one-unit increase in `FEV1` was associated with an approximately 18-fold decrease in switching *"likelihood"* (`OR: 18.2, p = 0.002`). Strictly, **odds ratios describe relative odds rather than absolute probability/likelihood**, and **observational associations are not causal effects**.
  - **Reference-label mismatch:** `Gender (Ref: female)` prints `B = +1.270`, `Exp(B) = 3.562` despite male being lower in Switch (`12/28` vs `4/23`, raw female-vs-male `OR = 3.5625`).
- **Assessment:** **Confirmed near-reciprocal table sign mismatch across all 4 negative-`B` univariate rows (consistent within 3-dp rounding of `B`) plus `Gender` reference-label mismatch.** The descriptive odds direction aligns with raw Tables 1–2 and prose; underlying author intent or software settings cannot be determined from public XML alone.

---

## 2. Challenge 2 — `PMC12634400.1` (*Front Allergy* 2025, `PMID:41278227`, `10.3389/falgy.2025.1691886`)

**Questions tested:** (a) Does `10×` unit scaling on `CE`/`OR` (with unscaled `1×` `95% CI`) reconcile `Monocyte`, `PLT`, and `NER` under rounding vs truncation? (b) Under a symmetric log-scale Wald normal approximation, can any positive unit rescaling reconcile `NER` `p = 0.04` with its printed `95% CI`?

| Factor | `CE` | `OR` | `95% CI` (`1×`) | `gm^10` (`round2` / `trunc2`) | `implied_k_OR` | `z_ci` (Wald, half-ULP) | `p_ci` (Wald, half-ULP) | `p` T4 | `p` T3 |
| --- | ---: | ---: | --- | --- | ---: | --- | --- | ---: | ---: |
| `Monocyte` | `0.03` | `1.03` | `(1.0006, 1.0061)` | `1.0340` (`1.03` / `1.03`) | `8.85` | `2.389` | `0.0169` | **`0.01`** | `0.007` |
| `PLT` | `0.04` | `1.04` | `(0.9984, 1.0097)` | `1.0411` (`1.04` / `1.04`) | `9.74` | `1.402` | `0.1608` | `0.15` | `0.35` |
| `NER` | `0.07` | `1.07` | `(0.9939, 1.0217)` | `1.0798` (**`1.08`** / `1.07`) | `8.82` | `1.091` (`1.083–1.098`) | **`0.2755`** (`0.2724–0.2786`) | **`0.04`** | **`0.04`** |
| `Age` | `-0.01` | `1.00` | `(0.9572, 1.0424)` | `0.9890` | — | `-0.051` | `0.9594` | `0.96` | — |
| `Sex (M)` | `-0.18` | `0.84` | `(0.2769, 2.5409)` | `0.1724` | — | `-0.311` | `0.7559` | `0.76` | — |
| `AR` | `0.45` | `1.57` | `(0.3474, 7.0633)` | `88.9585` | — | `0.584` | `0.5592` | `0.55` | — |
| `NP` | `0.31` | `1.36` | `(0.4625, 3.9969)` | `21.5861` | — | `0.558` | `0.5766` | `0.57` | — |

- **`10×` unit scaling vs rounding/truncation:** For **`Monocyte`** and **`PLT`**, `gm^10` matches printed `OR` under both rounding and truncation (`1.03`, `1.04`). For **`NER`**, **`1.00770^10 = 1.0798` rounds to `1.08`, NOT `1.07`** (`1.07` matches 2-decimal truncation; `implied_k_OR = 8.82`, and `exp(0.07) = 1.0725`). All 3 non-age categorical rows (`Sex (M)`, `AR`, `NP`) match `1×`. Crucially, Results prose describes the reported `OR` values as **per-single-unit associations** (*"Each unit increase in monocyte count... 3% increase... OR=1.03, P=0.01; each unit increase in NER... 7% increase... OR=1.07, P=0.04"*).
- **Wald assumption & scale invariance for `NER` `p = 0.04`:** Reconstructed `z_ci` and `p_ci` assume a **symmetric log-scale Wald (normal) 95% CI** (profile-likelihood, exact, or score tests can differ slightly). Under this Wald assumption, `CI [0.9939, 1.0217]` gives `z_ci ∈ [1.083, 1.098]`, **`p_ci ∈ [0.2724, 0.2786]`**, and spans `1.0` at both `k = 1` and `k = 10` (`0.9406–1.2395`). Table 3 bivariate `NER` also prints `p = 0.04`.
- **Assessment:** **Confirmed substantive table and narrative discrepancy** (`OR`/`CE` vs `CI` scale gap across `Monocyte`/`PLT`/`NER`, `1.0798 → 1.08` rounding mismatch unless truncated, per-single-unit prose phrasing, and `NER` `p = 0.04` disagreeing with Wald `p_ci ∈ [0.2724, 0.2786]`).

---

## 3. Corrections, Citing-Paper Context (`PMID:42027631`), & Bare-Copy Verification

- **Published corrections:** **`0`** (`PubMed CommentsCorrectionsList = []`, `Crossref updated-by = null` for both articles).
- **Direct full-text citation-context check of `PMID:42027631` (`PMC13099925`, `10.3389/falgy.2026.1789783`, *Front Allergy* 2026 — cites both papers):**
  - Cites **`PMC12763992` (`PMID:41299451`)** as **ref `3` (`Introduction`)** for qualitative background only (low `FEV1`, high blood eosinophils, and exacerbations characterize switchers from omalizumab to anti-IL-5/IL-5R). **Does NOT cite flagged Table 3 ORs or CIs.**
  - Cites **`PMC12634400` (`PMID:41278227`)** as **ref `32` (`Discussion`)** for qualitative comparison only (persistent elevated blood neutrophils after biologic treatment associate with poor control and exacerbation risk). **Does NOT cite flagged Table 4 ORs, CIs, or `NER p = 0.04`.**
- **Other citing PMIDs (`PMC12763992` only):** `41683635`, `41727449`, `42792791`, `43140101` (not full-text audited in this bounded challenge).
- **Bare-copy self-contained test (`PASS`):** Copied **only** `analyze_regression_directions.py` into an isolated temp directory with **no cache directory and no sibling directories**; `python3 -W error analyze_regression_directions.py` exited `0` with **3/3 byte-for-byte parity** (`pmc12763992_table3_audit.csv`, `pmc12634400_table4_audit.csv`, `replications_summary.json`).
