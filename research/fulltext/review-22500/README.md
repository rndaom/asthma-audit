# Full-Text Numerical Audit Review (Rows `22501..25000`: `22` Articles, `64` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`22501..25000`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **22** unique flagged documents containing **64** exact `flags` (`0` `t_pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**64** rows, `REV22500-001`..`REV22500-064`, exact **25** columns matching `review-2500`–`review-20000`; `22/22` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `64/64` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`64` Items across `22` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **37** | `33` `direct_asthma`, `2` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **23** | `21` `direct_asthma`, `2` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **4** | `4` `direct_asthma` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **64** | Exact `64 / 64` closure (`64` `flags`) |

**Document, version, notice & overlap status (`22 / 22` articles):**
- Unique documents by relevance: `19` `direct_asthma`, `2` `non_asthma_broad`, `1` `adjacent_respiratory_or_allergy`; **18 / 22** documents carry at least one `confirmed_numerical_or_table_error`.
- **PMC version inventory (`22 / 22`):** All **22 / 22** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`0` unlisted `.1` omissions) and **0 / 22** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** `0 / 22` carry retraction, EoC, or erratum notices in this snapshot.
- **Cross-track overlaps:** `0` prior overlaps in `research/{abstracts,replications,clinical,notices}/`.

---

## 2. Highlighted Confirmed Errors (`37` Items across `18` Articles)

- **High-impact (`affects_conclusion = yes`, `2` items):**
  - **`PMC7058133.1`** (`REV22500-001`, `direct_asthma`, Table 4 `r7`): `Polluted river water` prints `OR=1.565 (0.308–1.039)` with positive coefficient `0.352*`.
  - **`PMC7496314.1`** (`REV22500-031`, `direct_asthma`, Table 2 `r4`): `10% FEV1 fall` in controls (`100% MVV`) prints `2/70 (19%)` instead of `2.9%` (matching row 2 `14/72=19%`).
- **Additional `direct_asthma` confirmed errors (`31` items across `14` articles):**
  - **`PMC7533381.1`** (`6`): `430/742 (42%)` (complement `58%`), `29/41 (58.0%)` (matches `/50`, not `/41=70.7%`), `27/118 (22.3%)` vs `22.9%`, plus Table 2 vs 4 mismatches (`98/1031 [9.4%]`, `55/1031 [4.8%]`, `28/1011 [2.6%]`).
  - **`PMC7408982.1`** (`4`): denominator typos `31/397 (8.4%)` (`31/367`), `265/397 (72.2%)` (`265/367`), `9/88 (9.3%)` (`9/97`), and `23/367 (5.9%)` vs `6.27%`.
  - **`PMC7654393.1`** (`4`): `1.12 (0.81–1.02)`, `0.32 (0.92–1.12)`, `1.67 (0.67–1.12)`, and reversed/outside `0.37 (1.14–0.98)`.
  - **`PMC7574932.1`** (`3`): `462/4698 (9.0%)`, `348/4828 (6.9%)`, and `1220/3887 (23.9%)` mismatch both printed denominators and header `N=5216`.
  - **`PMC7297686.1`** (`2`), **`PMC7313451.1`** (`2`: `O3 OR 1.011 [0.997–1.005]`, `PM10 0.998 [0.990–0.123]`), **`PMC7517263.1`** (`2`: reversed CIs `3.44 [1.60–0.73]` and `0.10 [0.42–0.26]`), **`PMC7559596.1`** (`2`: `52/139 [34.66%]` and `84/139 [56.00%]` divide by total `n=150`, not completers `139`).
  - Single-item errors: **`PMC7319607.1`** (`19/22 [90%]` vs `86.4%`), **`PMC7695122.1`** (`-1.848`, `OR=0.16 [0.20–1.27]`), **`PMC7754267.1`** (`0.997 [0.962–0.992]`), **`PMC7764376.1`** (`p=2.63`, plausible dropped exponent), **`PMC7837381.1`** (`1,313/1,443 [91.4%]`), **`PMC7889250.1`** (`15/20 [65%]`).
- **`adjacent_respiratory_or_allergy` (`2`) & `non_asthma_broad` (`2`):**
  - **`PMC7431166.1`** (`2`): `21/292 (7.11%)` vs `7.19%`; `p=1.86` with `X2=36.22` (plausible dropped exponent).
  - **`PMC7455854.1`** (`2`): published Table 3 XML shifts headers 1 column left (`SMD` `1.33`/`1.23` in `P value`, `<.001` in `Variance ratio`).

---

## 3. Parser False Positives (`23`) & Benign Findings (`4`)

- **Parser false positives (`23`):** **`PMC7383769.1`** (`15`: explicit `yes/no` or `female/male` `a/(a+b)%` binary splits matching within `<= 0.05` pp), **`PMC7244973.1`** (`5`: Table 2 right-half header explicitly reads `Pearson correlation (%)`, scaled `0–100%`), **`PMC7174569.1`** (`2`: hyperparameter `p=2`, `p=4`), and **`PMC7224991.1`** (`1`: `Sex M:F` female share `61/(46+61)=57.0%`).
- **Benign (`4`, all `direct_asthma`):** **`PMC7496314.1`** (`2/58=3.448%→3.5%`, `1/29=3.448%→3.5%`), **`PMC7408982.1`** (`26/119=21.8487%→21.9%`), and **`PMC7533381.1`** (`785/2040=38.48%→38.5%→39%`) — consistent with two-step rounding / sum-to-100%.
