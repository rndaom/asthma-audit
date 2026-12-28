# Full-Text Numerical Audit Review (Rows `5001..7500`: `36` Articles, `90` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`5001..7500`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **36** unique flagged documents containing **90** exact candidates (**85** `flags` + **5** `t_pairs`).
Committed deliverables: [`adjudications.csv`](adjudications.csv) (**90** rows, exact **25** columns matching `review-2500`; `36/36` S3 OA XMLs **`sha256_verified = true`**; exact `90/90` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`90` Items across `36` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **49** | `27` `direct_asthma`, `16` `adjacent_respiratory_or_allergy` / `adjacent_allergy`, `4` `non_asthma` / `non_asthma_broad`, `2` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **25** | `22` `direct_asthma`, `3` `adjacent_respiratory_or_allergy` / `adjacent_allergy` |
| `parser_false_positive_column_or_unit_mismatch` | **10** | `10` `direct_asthma` (`PMC12002978.1` ×2 ED LOS in minutes; `PMC12017420.1` ×8 column `P` holding test stats while `Sig.` holds p-values) |
| `indeterminate_requires_raw_data_or_source` | **6** | `6` `direct_asthma` |
| **Total** | **90** | Exact `90 / 90` closure (`85` `flags` + `5` `t_pairs`) |

**Present-version & published-correction status (`36 / 36` articles):**
- All **36 / 36** PMCIDs appear in committed [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and **0 / 36** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **0 / 36** articles carry PubMed `CommentsCorrectionsList` notices or Crossref `updated-by` records in this snapshot.

---

## 2. Highlighted Verified Discrepancies (`49` Confirmed Items)

- **Sign inversions (`exp(-B)` or `Estimate/SE` vs `z`):**
  - **`PMC12399449.1`** (`REV5000-34..37`, T3 `R3–R6`): all 4 predictors flip sign between `Estimate/SE` and `z value` (`Drink1` `0.863/0.548` vs `-1.575`; `Bacteria1` `-3.042/1.139` vs `+2.672`; `LM.score` `+0.335/0.084` vs `-3.997`; `LK.score` `+0.424/0.120` vs `-3.543`).
  - **`PMC12014113.1`** (`REV5000-70..71`, T5): `B=2.926` vs `OR=0.054` (`exp(-2.926)`) and `B=0.021` vs `OR=0.979` (`exp(-0.021)`).
  - **`PMC12188848.1`** (`REV5000-57..58`, T2): `Sleep disorders` `Wald=4.216` prints `p=0.004` (vs `0.040`); `Asthma` `B=+0.222` conflicts with `OR=0.801 [0.425, 1.508]` (`exp(-0.222)`).
- **Mixed OR / log-odds CI scale:** **`PMC12452582.1`** (`REV5000-24..28`, T3, 5 rows): all 5 rows pair exponentiated `OR`/`aOR` with log-odds-scale 95% CIs (`exp(CI)` brackets `OR` on all 5: e.g., `Age 1.004 [0.003–0.006]`, `Chronic disease 1.31 [0.23–0.32]`).
- **Reversed CIs, missing decimals, & CI/p conflicts:**
  - **`PMC12151839.1`** (`REV5000-65..67`, `direct_asthma`, T4): `FEV1% pred` `0.963 (0.959–0.966)` with `P=0.411`; reversed `FEV1/FVC` `1.085 (1.096–1.074)` with `P=0.189`; `FEF25-75%` `0.974 (0.972–0.976)` with `P=0.568`.
  - **`PMC11950406.1`** (`REV5000-84..86`, `direct_asthma`, T3): missing leading decimals (`214 [0.045–1.021]`, `459 [0.262–0.805]`) and reversed CI `0.356 (1.190–0.669)`.
  - **`PMC12124554.1`** (`REV5000-64`, `direct_asthma`, T3): `aOR=2.074 (0.788–1.039)`, matching adjacent `VIF=1.039`.
  - **`PMC12241829.1`** (`REV5000-61..62`, T4/T5 `t_pairs`): Dyspnea-12 prints `p=0.024` (`t=1.185`, CI `[-0.116, 0.468]`) and `p=0.001` (`t=1.385`, CI `[-0.083, 0.477]`).
  - **`PMC12557710.1`** (`1.63 to 0.275`), **`PMC12465856.1`** (`OR=2.76, CI 0.76–0.01`), **`PMC12715894.1`** (`direct_asthma`, `OR=0.01 [0.45, 1.87]`), **`PMC12372349.1`** (`1.34 [1.37–2.78]`, `1.11 [1.41–2.80]`), **`PMC12183960.1`** (`LN(Gini) 1.675` outside `[-0.84, -0.46]`), **`PMC11949884.1`** (`OR=3.901 [1.421–3.876]` in Tables 5–6), **`PMC12303259.1`** (`OR=0.78 [0.80–1.21]`), **`PMC12250274.1`** (`β=0.022 [0.043–0.087]`), **`PMC12275991.1`** (`OR=1.362` vs `exp(0.515)=1.674`).
- **Additional `t`/proportion errors:** `PMC12230318.1` (`4` decimal proportions labeled `%` + `3` `%` errors), `PMC12314734.1` (2), `PMC12367234.1` (`t=1.422, p=0.078`), `PMC12449406.1` (`t=0.843, p=0.11`), `PMC11982641.1` (`10/18` printed `50.6%`), `PMC12954561.1`, `PMC12380776.1`, `PMC12194227.1`.

---

## 3. Benign (`25`) & Indeterminate (`6`) Highlights

- **Benign (`25`):** `PMC12504899.1` (`12` rows, footnote `a` excludes missing ACT responses; `12/12` match integer `%`); `PMC12230318.1` (`6` total-`N`/responding-`N` denominator rows); `PMC12434707.1` (4-SNP MR-Egger `t=1.5743`, `p=0.255` matches Student `t(df=2)=0.256`); `PMC12507904.1` (`2` BRFSS 2023 survey-weighted `%`); `PMC12401153.1` (`44.5%` adjusts column total to `100.0%`); `PMC12458070.1` (3-dp truncation); `PMC11955143.1` (`REV5000-74`, HES nearest-5 rounding encloses `91.7%`); `PMC11871842.1` (`14/40=35.0%` total-`N`).
- **Indeterminate (`6`):** `PMC12296371.1` (`REV5000-54..56`, `ACT`/`FENO`/`FEV1` `SD_diff` match `|SD1-SD2|`; raw paired data required); `PMC11955143.1` (`REV5000-73`, `REV5000-75` outside HES nearest-5 rounding bounds); `PMC12468259.1` (`OR=1.086` vs `exp(0.083014)=1.08656`, plausible 3-dp truncation).

## Related checks

The three change-score flags in PMC12296371 ask whether the displayed standard deviations alone establish how paired values were computed. That question remains open. [Separate bounds on control scores and lung function](../../abstracts/probabilities/40726673.md) add information about two outcomes under the reported scoring and correlation assumptions. [Coping and asthma control](../../replications/coping/README.md) and [caregiver education and wheezing](../../replications/wheezing/README.md) examine two of the other flagged comparisons in context.
