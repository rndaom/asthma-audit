# Full-Text Numerical Audit Review (Rows `20001..22500`: `27` Articles, `124` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`20001..22500`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **27** unique flagged documents containing **124** exact `flags` (`0` `t_pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**124** rows, `REV20000-001`..`REV20000-124`, exact **25** columns matching `review-2500`–`review-17500`; `27/27` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `124/124` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`124` Items across `27` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `parser_false_positive_column_or_unit_mismatch` | **77** | `47` `direct_asthma`, `20` `adjacent_respiratory_or_allergy`, `10` `non_asthma_broad` |
| `confirmed_numerical_or_table_error` | **38** | `25` `direct_asthma`, `7` `adjacent_respiratory_or_allergy`, `6` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **9** | `7` `non_asthma_broad`, `1` `direct_asthma`, `1` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **124** | Exact `124 / 124` closure (`124` `flags`) |

**Document, version, notice & overlap status (`27 / 27` articles):**
- Unique documents by relevance: `14` `direct_asthma`, `7` `adjacent_respiratory_or_allergy`, `6` `non_asthma_broad`; **16 / 27** documents carry at least one `confirmed_numerical_or_table_error`.
- **PMC version inventory (`27 / 27`):** All **27 / 27** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`0` unlisted `.1` omissions) and **0 / 27** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **1 / 27** carries a linked notice: **`PMC7856731.1`** (`PMID:33536028`) has PubMed `ErratumIn PMID:37620870` (`Respir Res` 2023-08-24, `10.1186/s12931-023-02502-6`). **0 / 27** others carry notices in this snapshot.
- **Cross-track overlaps:**
  - **`PMC8103044`** (`PMID:33445828`, `REV20000-033`) overlaps [`../../abstracts/crosswalk.csv`](../../abstracts/crosswalk.csv) and [`../../clinical/independent-extension/`](../../clinical/independent-extension/partitions_ext.md) (`PTX-45`).
  - **`PMC7856731`** (`PMID:33536028`, `REV20000-019..020`) overlaps [`../../notices/reconciliation/notice_zero_master_audit.csv`](../../notices/reconciliation/notice_zero_master_audit.csv) (`NZ-224`).

---

## 2. Highlighted Confirmed Errors (`38` Items across `16` Articles)

- **High-impact (`affects_conclusion = yes`, `1` item):**
  - **`PMC7651839.1`** (`REV20000-001`, `direct_asthma`, Table 4 `r4`): `Mortality` prints `OR = 2.29 (4.35–6.66)`, duplicating column 2 mortality `2.29` rather than a value inside the printed `95% CI`.
- **Systemic `exp(SE)` reporting error (`17` items, `affects_conclusion = no`):**
  - **`PMC8339740.1`** (*J Thorac Dis* 2021, `direct_asthma`, Tables 3–5): all `17 / 17` flagged univariate `Standard error` cells print `exp(SE)` instead of raw `SE` (unflagged adjacent row `T3 r12` prints `'1.582.717.20'`). Taking `ln(printed_SE)` reproduces the reported Wald `p`-values across most rows (e.g., `T3 r4`: `b=-2.74, se=12.37 → ln(se)=2.515, p=0.276` vs `0.28`; `T3 r5`: `p=0.051` vs `0.05`; `T3 r13`: `p=0.078` vs `0.08`; `T3 r15`: `p=0.041` vs `0.04`).
- **Additional `direct_asthma` (`7` items):**
  - **`PMC8224942.1`** (`1`): Table 2 `2008` `Growing up on a farm` prints `aOR=0.26 (0.81–0.84)` (repeated in Abstract).
  - **`PMC8208207.1`** (`2`): `139/264 (42.7%)` vs `52.7%`; `140/280 (49%)` vs `50.0%`.
  - **`PMC8193882.1`** (`1`): `13/28 (53.6%)` vs `46.4%`.
  - **`PMC8103044.1`** (`1`, overlaps `PTX-45`): Table 1 `BMI` prints `p=1.002`.
  - **`PMC8169780.1`** (`1`): `p=1.20`. **`PMC7889076.1`** (`1`): `-0.14 (-0.54, -0.25), p=0.48`.
- **`adjacent_respiratory_or_allergy` (`7`) & `non_asthma_broad` (`6`):** `PMC8112031.1` (`4` Table 1 `%` errors, incl. `41/106 [33%]` and `25/32 [60%]`), `PMC7935669.1` (`0.91 [0.67, 0.23]`), `PMC8093469.1` (`8/10 [73%]`), `PMC8201383.1` (`0.46 [1.18; 1.16]`), `PMC7839880.1` (`2`: `36/120 [37.5%]`, `84/120 [62.5%]`), `PMC8269002.1` (`2` swapped `%`: `2/109 [2.7%]` and `3/109 [1.8%]`), `PMC8323903.1` (`7.3 [1.7–5.2]`), and `PMC8698083.1` (`40/280=14.29%` vs `14.27%`).

---

## 3. Parser False Positives (`77`) & Benign Findings (`9`)

- **Parser false positives (`77`):**
  - Binary `a/b` split notation (`67` rows, where `a/(a+b)%` matches printed `%`): **`PMC8185052.1`** (`30`, `direct_asthma`, `Yes/No; %`), **`PMC8236618.1`** (`15`, `adjacent_respiratory_or_allergy`, `Female/male n (% female)`), **`PMC8185061.1`** (`9`, `direct_asthma`), **`PMC7840874.1`** (`5`), **`PMC7805110.1`** (`3`), **`PMC8137770.1`** (`3`), and **`PMC7856731.1`** (`2`, `ErratumIn PMID:37620870`).
  - Standardized coefficient pairing (`10` rows): **`PMC7937196.1`** (`10 / 10` `beta_stat` rows pair standardized `Beta` with unstandardized `SE`, while `B/SE` matches `t` to `<= 0.014`).
- **Benign (`9`):** **`PMC7796055.1`** (`7` Table 3 rows printing `Sig.=0.001` omitting `<`; Wald `p <= 1.4e-4`), **`PMC8346539.1`** (`294/548=53.6496%→53.65%→53.7%` double-round), and **`PMC8422495.1`** (`26/127=20.47%→20.5%→21%` double-round).
