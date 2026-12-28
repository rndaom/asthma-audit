# Full-Text Numerical Audit Review (Rows `15001..17500`: `39` Articles, `131` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`15001..17500`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **39** unique flagged documents containing **131** exact candidates (**115** `flags` + **16** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**131** rows, exact **25** columns matching `review-2500`–`review-12500`; `39/39` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `131/131` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`131` Items across `39` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **51** | `34` `direct_asthma`, `6` `adjacent_respiratory_or_allergy`, `6` `incidental_mention`, `5` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **49** | `32` `direct_asthma`, `10` `incidental_mention`, `7` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **26** | `24` `incidental_mention`, `2` `non_asthma_broad` |
| `indeterminate_requires_raw_data_or_source` | **5** | `5` `direct_asthma` |
| **Total** | **131** | Exact `131 / 131` closure (`115` `flags` + `16` `pairs`) |

**Document, present-version, notice & overlap status (`39 / 39` articles):**
- Unique documents by relevance: `24` `direct_asthma`, `7` `incidental_mention`, `6` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad`; **31 / 39** documents have at least one `confirmed_numerical_or_table_error`.
- All **39 / 39** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`0` unlisted `.1` omissions) and **0 / 39** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices (`2` retracted, `1` comment):**
  - **`PMC9417776.1` (`PMID:36034961`, `adjacent_respiratory_or_allergy`) is RETRACTED:** `RetractionIn PMID:37387894` (`10.1155/2023/9876128`, `2023-06-21`, also Crossref/Retraction Watch).
  - **`PMC9200585.1` (`PMID:35720028`, `direct_asthma`) is RETRACTED:** `RetractionIn PMID:37811290` (`10.1155/2023/9857491`, `2023-09-27`).
  - **`PMC9234857.1`** carries commentary `CommentIn PMID:39287158` (not a correction or retraction).
  - **0 / 39** others carry notices in this snapshot.
- **Cross-track overlaps:** `0` deliverable overlaps with `research/abstracts/` or `research/replications/`.

---

## 2. Highlighted Verified Discrepancies (`51` Confirmed Items)

- **Retracted paper with confirmed table error (`1` item, `affects_conclusion = yes`):**
  - **`PMC9417776.1`** (`REV15000-51`, `adjacent_respiratory_or_allergy`, Table 3): `IL-6 After` prints `t=1.745, p=0.005` (conditional two-sided `p=0.084`).
- **Notable `direct_asthma` errors (`34` items across `19` articles):**
  - **`PMC9715628.1`** (*Nat Commun* 2022, `5` rows): Table 1 explicitly formats categorical cells as `yes/total (with phenotype available) (%)` with no median/IQR, column/header shift, or missing-digit pattern; `COPSAC2010` Rhinitis `60/503` prints `53.3%` vs `11.9%` (`+41.4 pp`), sIgE `85/503 (18.7%)` vs `16.9%`, Allergy `37/503 (8.9%)` vs `7.4%`, Eczema `55/503 (10.8%)` vs `10.9%`, and `EVA-PR` Asthma `236/481 (48.9%)` vs `49.1%`.
  - **`PMC9242478.1`** (*PLoS One* 2022, `5` rows): Table 4 `beta_wald_p` values disagree with both two-sided and one-sided Wald tests (`Hospitalization` `0.010` vs `0.038`; `Severity` `0.011` vs `0.044`; `Mothers' education` `0.191` vs `0.670`; `Systemic steroids` `0.24` vs `0.577`; `Smoking` `0.211` vs `0.701`).
  - **`PMC9869197.1`** (`1`): `Wheezing COR=1026 (0.180–5.841)` (geometric mean `1.025`).
  - **`PMC9600542.1`** (`1`): Omalizumab VigiBase `20/586` prints `0.341%` vs `3.413%` (10× decimal shift).
  - **`PMC9577550.1`** (`1`, Welch `t` check): from `M±SD` (`n=40, 70`), Welch `t=0.978` (`df=98.2`, `p=0.330` matching printed `0.330`), leaving printed `t=0.837` as the discordant cell (`affects_conclusion = no`).
  - **`PMC9410399.1`** (`3`): `6/62 (12.9%)` vs `9.68%`, `74/146 (50.9%)` vs `50.68%`, and impossible `p=1.191`.
  - **`PMC9779255.1`** (`-2.28 [21.64, 17.09]`), **`PMC9617517.1`** (`0.008 [-0.064 to -0.082]`), **`PMC9234857.1`** (`10 [53.3%]` of `N=16` vs `62.5%`), **`PMC9825907.1`** (`2`: `97/130 [93%]`, `72/98 [80%]`), **`PMC9381014.1`** (`2`: `1.73 [0.76–1.26]`, `2.05 [0.98–1.75]`), **`PMC9534243.1`** (`2`), **`PMC9522795.1`** (`2`), **`PMC9606927.1`** (`2`), **`PMC9419339.1`** (`1`), **`PMC9755318.1`** (`56/173 [32.0%]`), **`PMC10710229.1`** (`t=-0.224, P=0.230`), **`PMC9222427.1`** (`14/26 [48%]`), **`PMC9796932.1`** (`4/25 [13%]`).
- **`adjacent_respiratory_or_allergy` (other `5`), `incidental_mention` (`6`), & `non_asthma_broad` (`5`):** `PMC9408379.1` (`REV15000-56`, `affects_conclusion = yes`: `Age 45–54` `p=0.031` vs `Wald=2.691`, `p=0.101`, inverted CI `[1.032; 1.850]`), `PMC9609310.1` (`p=25`), `PMC9389575.1` (`5` rows), `PMC9782625.1` (`p=-0.140`), `PMC9772867.1` (`OR='09'`), `PMC9595123.1` (`3.528 [1.202–1.349]`), `PMC9704945.1` (`0.874` vs `exp(-0.123)=0.884`), `PMC9791377.1` (`2`), `PMC9226308.1` (`1.544 [1.907–2.581]`), `PMC8725856.1` (`76.41%`), `PMC10041276.1` (`9.5%`).

---

## 3. Alternative Tests, Benign (`49`), Parser FPs (`26`), & Indeterminate (`5`)

- **Benign (`49`) — note retracted `PMC9200585.1`:**
  - **`PMC9200585.1`** (`13` `t_pairs`, `direct_asthma`; **RETRACTED 2023-09-27**): all `13/13` flagged `P` values match exact **one-sided `t`-test** values (`p_1s_norm` within `+0.0001..+0.0015`). Coded `benign_explanation_weighted_or_denominator_or_rounding` rather than a numerical table error, with retraction status recorded explicitly in [`adjudications.csv`](adjudications.csv).
  - **`PMC9755318.1`** (`12` Table 1 rows, `direct_asthma`): match total-cohort `N=173` to `1` dp.
  - **`PMC9408379.1`** (`10` rows, `incidental_mention`): `P=0.001` omitting `<` (`chi2(1)` `p <= 0.0002`).
  - **`PMC9389575.1`** (`7` rows, `non_asthma_broad`): CI center and `Z_ci` agree with printed `OR`/`Z`.
  - **`PMC9534243.1`** (`4` rows adjusted to `100%` column sums), **`PMC9242478.1`** (`exp(0.111)=1.117` truncated to `1.11`), **`PMC9222427.1`** (`10/23 [44%]` double-round), **`PMC9173624.1`** (`16/33 [49%]` double-round).
- **Parser false positives (`26`):** `PMC9330662.1` (`13` explicit `yes/no (%)` binary split cells), `PMC9316668.1` (`11` column-shift reads of upper `95% CI` instead of `Z`), and `PMC9686632.1` (`2` equine hay nutrient `'P'` = phosphorus `g/kg DM`).
- **Indeterminate (`5`, all `direct_asthma`):** `PMC9245194.1` (*ERJ* 2022 U-BIOPRED, `2` rows: Table 1 Longitudinal severe asthma ex/smokers lists `Subjects (n)=80` and 10 other medication rows match `/80`, while `28/80 (32.9%)` and `24/80 (28.2%)` match `/85` [`32.94%`, `28.24%`], which is unstated in the XML), `PMC9758130.1` (`15,379/315,499=4.8745%` vs `4.88%`), `PMC9525285.1` (`10/58=17.24%` vs `17.3%`), and `PMC9522795.1` (`76/78=97.44%` vs `97.5%`).
