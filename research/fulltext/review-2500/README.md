# Full-Text Numerical Audit Review (Rows `2501..5000`: `25` Articles, `83` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`2501..5000`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **25** unique flagged articles containing **83** exact items (**78** `flags` + **5** `t_pairs`).
Committed deliverables: [`adjudications.csv`](adjudications.csv) (**83** rows, exact **25** columns matching `review-0000`; `25/25` S3 OA XMLs **`sha256_verified = true`**; exact `83/83` closure against `files.csv[2500:5000]` + `candidates.csv`; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`83` Items across `25` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **40** | `21` `direct_asthma`, `16` `adjacent_respiratory` / `adjacent_respiratory_or_allergy`, `3` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **34** | `34` `direct_asthma` (`16` `Y/N` splits in `PMC13067144.1` T1 + `18` `yes/no` splits in `PMC13081546.1` T1/T3 where `a/(a+b)%` matches printed %) |
| `benign_explanation_weighted_or_denominator_or_rounding` | **5** | `4` `direct_asthma`, `1` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **4** | `3` `direct_asthma`, `1` `non_asthma_broad` |
| **Total** | **83** | Exact `83 / 83` closure (`78` `flags` + `5` `t_pairs`) |

**Present-version & published-correction status (`25 / 25` articles):**
- All **25 / 25** PMCIDs appear in committed [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and **0 / 25** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **0 / 25** articles carry any PubMed `CommentsCorrectionsList` notice or Crossref `updated-by` record in this snapshot.

---

## 2. Major Verified Numerical Discrepancies (`40` Confirmed Items)

- **`PMC12763992.1` (`REV2500-67..70`, `direct_asthma`, 4 rows — near-reciprocal ratios):** `CRS` (`B=-1.010`, `Exp(B)=2.744` vs `exp(-B)=2.746`), `NP` (`-1.003`, `2.727` vs `2.726`), `FVC` (`-1.209`, `3.350` vs `3.350`), and `FEV1` (`-2.902`, `18.203` vs `18.211`, `p=0.002`). The odds ratios and limits are close to an inverted contrast in these four rows. This alone does not reverse the clinical direction.
- **`PMC12634400.1` (`REV2500-77..79`, `direct_asthma`, 3 rows — possible ten-unit versus one-unit difference):** `Monocyte` (`CE=0.03, OR=1.03, CI 1.0006–1.0061, p=0.01`, CI geom mean `1.00335`), `PLT` (`CE=0.04, OR=1.04, CI 0.9984–1.0097`), `NER` (`CE=0.07, OR=1.07, CI 0.9939–1.0217, p=0.04`, CI includes `1.0`). A change of units alone cannot explain the NER significance result.
- **`PMC12857009.1` (`REV2500-55..65`, `adjacent_respiratory_or_allergy`, 11 rows):** Table 4 (`8` rows) `β`/`SE`/`Wald χ²`/`OR`/`95% CI`/`p` are mutually incompatible; Table 2 (`3` `t_pairs`) prints `IL6` `t=1.231, p=0.015` while means/SDs (`4.65±0.82` vs `1.98±0.49`) give much larger Welch `t`.
- **`PMC12911690.1` (`REV2500-43..45`, `adjacent_respiratory`, 3 rows):** `T5 R11 C4` (**`Asthma`**) prints `MLR β = −3.28 (−0.37 to 6.94), p = 0.01*` (midpoint `+3.285`); `T4 R13` `β = −0.07 (−0.01 to 0.003)`; `T5 R17` `β = 0.13 (−0.002 to 0.03)`.
- **`PMC13293732.1` (`REV2500-52`, `direct_asthma`):** `Previous physician-diagnosed asthma` prints `OR = 0.15 (0.69, 1.90), p = 0.576` (CI geometric mean `1.145`; raw counts yield `OR = 1.154`).
- **`PMC13404525.1` (`REV2500-51`, `direct_asthma`):** `T6 R6` prints `OR = 0.92`, `β = 1.32`, `95% CI −0.26 to 0.08`, `p = 0.32` (`β` outside CI and conflicts with `log(0.92)=-0.083`).
- **`PMC12606916.1` (`REV2500-74`, `direct_asthma`):** `Age` prints `B = 0.383`, `OR = 0.612` vs `exp(0.383) = 1.467` (CI `[0.320, 6.719]` geometric mean `1.466`).
- **`PMC12704180.1` (`REV2500-83`, `direct_asthma`):** `Age range` prints `Estimate = −0.010, SE = 0.016` (ratio `−0.625`) vs `z = −6.159, p < 0.001`.
- **Impossible `p > 1.0` (`3` items):** `PMC13070190.1` (`REV2500-53`, `p = 8.935`), `PMC12980147.1` (`REV2500-54`, `direct_asthma`, `p = 1.416`), `PMC13596864.1` (`REV2500-41`, `direct_asthma`, `p = 1.331` matching adjacent `t = 1.331`), plus `PMC12940809.1` (`REV2500-49`, `non_asthma_broad`, `p = 1.101` and `AOR = 2.116` outside `1.055–1.24`).
- **Additional `fraction_percent` / `ci_includes_null` errors:** `PMC13067144.1` `121/240 (68.4%)` vs `33.5%`; `PMC13081546.1` `25/2 (92.3%)` vs `92.6%`; `PMC13256285.1` impossible `177/146 (80.1%)` (`117/146=80.14%` noted factually) and `72/82 (88.9%)` (`72/81=88.89%` noted factually); `PMC12853406.1` `4/34 (16.7%)` (`4/24=16.67%` noted factually); `PMC12948848.1` `6/29 (62.1%)` vs `20.69%`; `PMC12619547.1` `10/11 (90.1%)` vs `90.9%`; `PMC12696598.1` `AHR = 0.65 (0.39–1.08), p = 0.01`; `PMC12584834.1` `27/33 (75.5%)`, `21/25 (87.5%)` (note `21/24=87.5%`), and `7/31 (21.9%)` (note `7/32=21.88%`).

---

## 3. Benign (`5`) & Indeterminate (`4`) Items

- **Benign (`5`):** `PMC12908835.1` (`REV2500-46..47`, AMOS 5,000-sample bootstrap p-values `.306`/`.605`); `PMC12598587.1` (`REV2500-75..76`, `461/817=56.0%` and `377/460=45.8%` match header `n=823`); `PMC12948848.1` (`REV2500-71`, `2/222=0.901%` printed `1.0%`, likely whole-percent rounding).
- **Indeterminate (`4`):** `PMC13593192.1` (`OR=1.678` vs `exp(0.519)=1.6803`); `PMC13081546.1` `T3 R65` (`20/27=74.07%` printed `74.0%`, plausible truncation); `PMC12942727.1` (`OR=1.51` vs `exp(0.408)=1.5038`); `PMC12847436.1` (`5/77=6.49%` printed `7%`, feasible via double rounding).
