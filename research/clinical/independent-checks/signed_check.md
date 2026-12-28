# Independent Verification: `research/abstracts/signed/` (`44` Records, `55` Flags)

**Access date:** 2026-12-28
**Sources checked:** Batch NCBI PubMed XML for all `44` unique PMIDs (`eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed`), `17` NCBI PMC XML files (full text where open access: `PMC12911690`, `PMC13293580`, `PMC11391094`, `PMC9486786`, `PMC10918882`, `PMC7246629`, `PMC12954961`, `PMC5395248`, `PMC4420627`, `PMC4421751` erratum, `PMC8977258`, `PMC1745401`, `PMC6353176`, `PMC8932085`, `PMC7061358`; metadata headers `PMC1747524`, `PMC8407398`), plus CrossRef and OpenAlex lookups for priority `PMID:41689221`. Europe PMC was not queried.
**Structured output:** [signed_check.csv](signed_check.csv) (`44` data rows, `16` columns, covering all `55` raw flags in `research/abstracts/signed/flags.csv`).
**Scope boundary:** Targeted integrity verification only — no recommendations and no inference of intent.

## Verdict Summary (`n = 44` unique PMIDs / `55` raw flags)

| `challenge_verdict` | Records | Share |
|---|---:|---:|
| `confirmed_material_in_primary` | 4 | 9.1% |
| `confirmed_abstract_typo_primary_intact` | 4 | 9.1% |
| `confirmed_in_abstract_full_text_unverified` | 15 | 34.1% |
| `refuted_parser_or_extraction_artifact` | 1 | 2.3% |
| `refuted_alternate_method_or_convention` | 20 | 45.5% |
| **Total** | **44** | **100.0%** |

---

## Priority Deep-Dive: `PMID:41689221` (`PMC12911690`, *BMJ Open* 2026)

- **Citation:** *Assessment of health-related quality of life and treatment satisfaction and their associated factors among older adults with heart failure: a prospective observational study in selected hospitals in Northwest Ethiopia.* *BMJ Open.* 2026-02-12. `DOI:10.1136/bmjopen-2025-103989`.
- **Verdict:** **`confirmed_material_in_primary`** (3 flagged rows in `flags.csv`).
- **Correction/citation check:** `0` errata or comments in PubMed `CommentsCorrectionsList`; CrossRef `updated-by: None`, `is-referenced-by-count: 2`; OpenAlex `cited_by_count: 3`.

### Comparison Against Full-Text Tables 4 and 5 (`n = 422`)

| Outcome / predictor | Abstract | Full-text table (MLR) | Check / normal approx (`SE = width / 3.92`) | Assessment |
|---|---|---|---|---|
| **HRQoL: Asthma (`Yes`)** | `β = −3.28; 95% CI 6.94 to 0.37; p = 0.001` | Table 5: `SLR 1.85 (−1.00 to 4.69)`; `MLR −3.28 (−0.37 to 6.94); p = 0.01*` | Printed CI midpoint `+3.285` (excludes `−3.28`); **even reflected to `−6.94 to +0.37`**, `SE = 1.865, z = −1.759, p = 0.0786` (crosses zero) | **Material discrepancy:** conflicts with both Table 5 `p = 0.01` and Abstract/Discussion `p = 0.001`; original regression output required |
| Satisfaction: Rural | `β = −0.20; 95% CI 0.34 to 0.05; p = 0.007` | Table 4: `−0.20 (−0.34 to −0.05); p = 0.007*` | Midpoint `−0.195, SE = 0.074, z = −2.703, p = 0.0069` | Abstract dropped both minus signs; Table 4 intact |
| Satisfaction: CHD | `β = −0.40; 95% CI 0.64 to 0.88; p = 0.012` | Table 4: `−0.40 (−0.64 to −0.08); p = 0.012*` | Midpoint `−0.360, SE = 0.143, z = −2.800, p = 0.0051` | Abstract dropped both minus signs and changed `0.08 -> 0.88`; Table 4 slightly asymmetric vs `p = 0.012` |

### Additional Internal Table 4–5 Discrepancies Observed During Primary Verification

- Table 5 **`Weight loss (Yes)`**: `MLR 1.52 (0.04 to 3.07), p = 0.021*` (normal-approx `SE = 0.773, z = 1.966, p = 0.0492`).
- Table 5 **`Duration of heart failure (months)`**: `SLR 0.13 (−0.002 to 0.03)` (point estimate outside CI).
- Table 5 **`Aspirin (Yes)`**: `SLR −0.61 (−1.620.41)` (missing `to`); `MLR 0.44 (−1.62 to 0.73), p = 0.456` (possible missing minus on `0.44`).
- Table 4 **`Cause of heart failure (Yes)`**: `SLR −0.07 (−0.01 to 0.003)` (point estimate outside CI); `MLR 0.01 (−0.02.03)` (missing `to`).
- Abstract **Conclusions** states *"Asthma and polypharmacy negatively affected HRQoL"*, yet `polypharmacy` does not appear in Table 5.

**Conclusion impact:** Material for the asthma HRQoL claim in the abstract and Discussion (`p = 0.001`), because neither the printed nor the reflected Table 5 interval excludes zero under a symmetric linear-model check (`p ≈ 0.079`).

---

## Other Verified Primary Full-Text Findings

### Confirmed Material in Primary Text (`3` additional records)
- **`PMID:42358363` (`PMC13293580`, *Front Pharmacol* 2026):** Both flagged intervals (`−3.13, 4.10 to −2.15`; `−2.43, 3.62 to −1.23`) recur identically across Abstract, Results, and Discussion. Negating the first bound gives midpoints `−3.125` (`approx z = −6.29` vs printed `Z = 6.27`) and `−2.425` (`approx z = −3.99` vs printed `Z = 3.97`). **Additional discrepancy identified outside `flags.csv`:** a third adjacent dropped minus (`MD = −3.00, 95% CI: 4.07 to −1.93, Z = 5.50`, exact match when first bound is `−4.07`), plus Discussion printing `RR = 1.27` vs Abstract `RR = 1.17`.
- **`PMID:32349371` (`PMC7246629`, *IJERPH* 2020):** `PEF β = −3.133; 95% CI: −0.243, −0.022` recurs verbatim across Abstract, Results (`−12.5%`), and Harmattan (`−13.3%`). The interval midpoint `−0.1325` corresponds to `−13.3%` (`−0.133`), indicating a plausible stray leading digit `3`. **Additional adjacent discrepancies:** `FEF25–75` `β = −0.266; 95% CI: −0.437, 0.094` (dropped minus on `−0.094`, midpoint `−0.2655`) and `FEV1` `β = −0.033; 95% CI: −0.87–0.021`.
- **`PMID:38448970` (`PMC10918882`, *Respir Res* 2024):** Multivariable MR `FEV1/FVC (β = 0.07, 95% CI 0.01, 0.01)` repeats verbatim in Abstract and Results prose; Tables 2–3 do not include this row (likely only plotted in Fig. 3).

### Confirmed Abstract Typo, Primary Source Intact (`4` records)
- **`PMID:39060015` (`PMC11391094`):** Results text referencing Fig. 2b prints `2.54%, 95% CI −3.05–8.12%; p = 0.363` (abstract dropped minus).
- **`PMID:36127355` (`PMC9486786`):** Table 5 prints `30/59 (50.8%) vs 18/59 (30.5%), −20.3%, −35.8% to −3.2%` (abstract dropped digit `3`).
- **`PMID:41622143` (`PMC12954961`):** Table 5 (practice score, predictor `'A score'` = attitude score) Model 2 prints `0.27 (0.18–0.35), p < 0.001` (abstract and prose inserted stray minus before `0.35`).
- **`PMID:15303632` vs `PMC7061358`:** Underlying Cochrane review prints `SMD 0.12, 95% CI −0.31 to 0.55` (overview abstract dropped minus).

### Refuted as Artifact or Ordering/Magnitude Convention (`21` records)
- **Extraction artifact (`1`):** `PMID:10525564` (`PMC1745401`) prints `0.7 (95% CI 0.6 to 0.9), p = 0.016`; snapshot tokenization split `0.9` into `0`.
- **Alternate convention / adjacent statistic (`20`):** `PMID:41956172` pairs correlation `r = 0.4` with non-correlation interval `0.8–52.4`. The remaining `19` records (`20` flags including duplicate reprint `25504973` of `25030199`) reflect either **descending CI ordering** or **unsigned magnitude with direction given in prose** (verified for `25536373` that linked erratum `PMC4421751` / `PMID:25932643` corrects only DDT/DDE units `µg/g` and `mg/g -> ng/g lipid`, not spirometry). Note `16055613` has `4` linked *Thorax* errata (`2006/2008/2010`, no PMIDs) whose contents were not accessed here.

### Confirmed in Abstract, Primary Full Text Unverified (`15` records)
- All `15` records were verified verbatim against NCBI PubMed XML (`all_44_pubmed.xml`), with primary full texts paywalled or not re-opened (`30687940`, `37257728`, `41935443`, `38805388`, `37191902`, `36931402`, `35181174`, `31668101`, `31553927`, `27438431`, `26526038`, `26383773`, `12893649`, `11716168`, `11034709`). Notably, `30687940` (`PMC6353176` XML) explicitly pairs `MD 0.38 days` with `95% CI -0.41 to -0.18` in its abstract/PLS, matching the upstream note that the CI reflects a standardized metric rather than days.
