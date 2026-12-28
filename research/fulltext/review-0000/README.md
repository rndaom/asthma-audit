# Review of 33 numerical flags across 15 articles

Check date: `2026-12-28`
Input: First **2,500** data rows of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **15** unique flagged articles containing **33** exact items (**30** `flags` + **3** `t_pairs` / `two_sided_bound` rows).
Deliverable table: [`adjudications.csv`](adjudications.csv) (**33** rows, exact **25** columns; `15/15` XMLs downloaded from `pmc-oa-opendata.s3.amazonaws.com` with **`sha256_verified = true`**; `0` raw XML files outside local cache; `0` patient-identifying data).
Offline validation & tests (public tables and saved hashes): [`scripts/validate.py`](scripts/validate.py) (`OFFLINE-REPRODUCIBLE`) and [`test_review_0000.py`](test_review_0000.py) (`unittest`).

---

## 1. Verdict Summary (`33` Items across `15` Articles)

| Verdict | Items | Articles | Breakdown by Asthma Relevance |
| --- | ---: | ---: | --- |
| `confirmed_numerical_or_table_error` | **20** | **8** | `12` `direct_asthma`, `7` `adjacent_respiratory_or_allergy`, `1` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **7** | **4** | `7` `direct_asthma` |
| `parser_false_positive_column_or_unit_mismatch` | **5** | **2** | `5` `adjacent_respiratory` |
| `indeterminate_requires_raw_data_or_source` | **1** | **1** | `1` `adjacent_respiratory_or_allergy` |
| **Total** | **33** | **15** | Exact `33 / 33` closure (`30` `flags` + `3` `t_pairs`) |

**Present-version & published-correction status (`15 / 15` articles):**
- All **15 / 15** PMCIDs appear in committed [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`direct = Y`, `broad = Y`), and **0 / 15** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **14 / 15** articles have no PubMed `ErratumIn` / `RetractionIn` / `ExpressionOfConcernIn` or Crossref `updated-by` notice in this snapshot.
- **1 / 15** (`PMC13678659.1`, *ERJ Open Res* 2026) carries **`CommentIn: 10.1183/23120541.01219-2026`** (`PMID:42899100`, *ERJ Open Res* 2026;12(5):01219-2026, *"Inhaled corticosteroid adherence in the era of biologics for severe asthma"*). Title/abstract metadata indicate an **invited editorial commentary**, **not** an erratum or correction, with no mention of Table 5 errors (full editorial text not fetched from ERS).

---

## 2. Confirmed Numerical or Table Errors (`20` Items, `8` Articles)

| Article (Year / Journal) | Items | Rule(s) | Asthma Rel. | Verified XML Finding (No Speculative Explanations) |
| --- | ---: | --- | --- | --- |
| **`PMC13678659.1`** (*ERJ Open Res* 2026, `10.1183/23120541.00135-2026`) | **8** (`REV0-08..15`) | `beta_exp` (7), `beta_wald_p` (1) | `direct_asthma` | **Table 5 (`R2–R8`)** logistic regression of binary ICS adherence during mepolizumab: `Coefficient (b)` and `Standard error (SE)` disagree with `exp(b)=OR` and `b/SE=Wald` across rows, with non-uniform `log(OR)/b` (`0.00, 0.41, 0.14, 0.18, 0.32, 0.44, -0.16, 1.01`), ruling out any single constant predictor rescaling. `R7` (`ACQ-6`) `p=0.1` matches `Wald=-1.47` (`p=0.142`), whereas `b/SE=-0.78/1.02=-0.765` gives `p=0.444`. `R8` (`Highest eosinophils`) prints `b=-4.5, SE=7.15` vs `Wald=+0.49, OR=2.1 [0.02–3.4]`, where `OR=2.1` also sits far from the CI geometric mean `sqrt(0.02×3.4)=0.261` (though `log(2.1)/SE_ci=+0.57`). `affects_conclusion=unclear` pending raw output. |
| **`PMC13461206.1`** (Table 3, `R4 C5`) | **1** (`REV0-22`) | `p_range` | `direct_asthma` | Prints mathematically impossible **`p = 1.120`** (`> 1.0`) in the `VDR Apa 1 CT` row; the same value `1.12` appears as the upper 95% CI limit (`OR 0.64 [0.37–1.12]`). Conclusions unchanged. |
| **`PMC13646851.1`** (Table 3, `R7 C3`) | **1** (`REV0-32`) | `p_range` | `direct_asthma` | SENDO study: prints mathematically impossible **`p = 1.04`** (`> 1.0`) for Allergic Asthma Crude T3 (`RR 2.06 [0.49–8.89]` in `R6`). Non-significant secondary row; conclusions unchanged. |
| **`PMC13164430.1`** (Table 6, `R8 C2`) | **1** (`REV0-33`) | `ci_outside` | `direct_asthma` | Pharmacist asthma study: work experience prints **`aOR = 1.8`** outside its own **`95% CI 0.84–1.64`** (`p=0.342`; raw model needed to determine the true estimate). Conclusions unchanged. |
| **`PMC13842024.1`** (*Clin Transl Allergy* 2026, Table 3, `R17 C2`) | **1** (`REV0-01`) | `fraction_percent` | `direct_asthma` | HMW SIC-positive 2-fold NSBH increase prints **`23/102 (26%)`**; exact `23/102 = 22.55%` (`3.45 pp` difference). Conclusions unchanged. |
| **`PMC13389556.1`** (HealthNuts Table 1) | **6** (`REV0-23..28`) | `fraction_percent` (6) | `adjacent_respiratory_or_allergy` | No weighting or imputation stated in Methods. `R10 C3` `2670/3736` (`72.2%` vs `71.47%`), `R10 C4` `2100/2893` (`72.3%` vs `72.59%`), `R14 C4` `296/2893` (`10.8%` vs `10.23%`), `R23 C3` `287/2399` (**`11.92%` vs `11.96%` — body text prints `11.96%`**), `R23 C4` `154/1773` (`8.67%` vs `8.6858%`, `-0.0158 pp`, not explained by 2-dp truncation), `R25 C2` `1106/5258` (`20.90%` vs `21.03%`). Conclusions unchanged. |
| **`PMC13174005.1`** (Table 3, `R3 C2`) | **1** (`REV0-31`) | `partition_percent` | `adjacent_respiratory_or_allergy` | Usual Care `Non-quitters` prints **`176 (86.4%)`** of `n=199`; exact **`88.4%`** (`11.6% + 86.4% = 98.0%`, `2.0 pp` difference; `p=0.019` unchanged). |
| **`PMC13479247.1`** (*BMJ Qual Saf* 2026, Table 3, `R26 C3`) | **1** (`REV0-21`) | `ci_outside` | `non_asthma_broad` | IMD 4 prints `uOR = 1.33` outside its reported CI **`(1.66, 1.94)`**; the identical CI `(1.66, 1.94)` appears in adjacent row 27. Adjusted OR `1.17 (1.12, 1.23)` intact; conclusions unchanged. |

---

## 3. Indeterminate (`1`), Benign Explanations (`7`), & Parser False Positives (`5`)

**Indeterminate (`1` item, `1` article):**
- **`PMC13266716.1`** (Table 4, `R6 C6`, `REV0-30`, `adjacent_respiratory_or_allergy`): `Loculated pneumothorax` prints `beta = 0.468`, `OR = 1.59` vs `exp(0.468) = 1.5968`. All `16/16` other numeric Table 4 rows match `round(exp(beta), 2)`. Reclassified as **`indeterminate_requires_raw_data_or_source`** because `1.59` is plausible truncation of `1.5968` or could reflect an unrounded `beta`, which cannot be distinguished from XML alone.

**Benign denominator / rounding (`7` items, `4` articles — all `direct_asthma`):**
- **`PMC13533328.1`** (Table 1 `R42–R45`, `REV0-04..07`): Verified **`N = 344`** (`0` mentions of `345` in XML). Percentages divide by total cohort `N = 344` while displaying subgroup `/193` (`24/344=6.98%`, `151/344=43.90%` vs `43.8%`, `14/344=4.07%`, `4/344=1.16%`). **Separate documented anomaly:** in `R45` (`Hospitalization`), subgroup counts print `4 (2.1)` and `2 (2.3)`, which sum to **`4 + 2 = 6 != 4`** (distinct from the `N=344` vs `/193` denominator notation; raw data required to resolve).
- **`PMC13301468.1`** (GALERNA Table 2 `R8 C2`, `REV0-29`): `Naïve 154/254 (60.4%)` divides by total cohort **`N = 255`** (`154/255 = 60.39% = 60.4%`, with `n=1` missing in footnote `f`).
- **`PMC13628815.1`** (Table 1 `R29 C3`, `REV0-19`): `1/134 = 0.746%` is `0.7%` at 1 decimal; printed `0.8%` is feasible via double rounding (`0.746% → 0.75% → 0.8%`).
- **`PMC13479083.1`** (Table 1 `R9 C2`, `REV0-20`): `8/30 = 26.67%` printed `27.0%`, reflecting likely whole-percent rounding (`26.67% → 27%`).

**Parser false positives (`5` items, `2` articles — no error in published article):**
- **`PMC13708138.1`** (Table 7 `R25–R26 C3`, `REV0-02..03`): **`AIC = 442.71`** and **`BIC = 523.10`** sit beneath the `p-Value` column header.
- **`PMC13832113.1`** (Table 4 `R9, R13, R30 C3`, `REV0-16..18`): `t_pairs` / `two_sided_bound` compared GAM smooth terms labeled `t-value` against a two-sided normal `t` reference.

---

## 4. Evidence Limits & Script Classification

- **Evidence limits:** All adjudications rely on public S3 OA XMLs (`sha256_verified = true`), PubMed `efetch`, Crossref `works/{doi}`, and committed `discovery/pmc/{versions,current}.csv`. Raw individual-level datasets, regression outputs (`PMC13678659.1`, `PMC13164430.1`, `PMC13266716.1`), and full text of `CommentIn: 10.1183/23120541.01219-2026` are outside this snapshot.
- **Script classification:**
  - [`scripts/validate.py`](scripts/validate.py) — **`OFFLINE-REPRODUCIBLE`** (validates strictly against committed `research/fulltext/direct/{files,candidates}.csv` and `research/discovery/pmc/{versions,current}.csv`; zero `.local/` or cache dependencies).
  - [Offline tests](test_review_0000.py) check that the evidence links match the exported candidates, including a deliberately mismatched value.
