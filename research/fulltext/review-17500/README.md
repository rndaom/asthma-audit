# Full-Text Numerical Audit Review (Rows `17501..20000`: `27` Articles, `60` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`17501..20000`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **27** unique flagged documents containing **60** exact candidates (**45** `flags` + **15** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**60** rows, exact **25** columns matching `review-2500`–`review-15000`; `27/27` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `60/60` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`60` Items across `27` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **35** | `17` `direct_asthma`, `12` `adjacent_respiratory_or_allergy`, `5` `incidental_mention`, `1` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **23** | `11` `incidental_mention`, `8` `direct_asthma`, `4` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **2** | `2` `adjacent_respiratory_or_allergy` |
| `parser_false_positive_column_or_unit_mismatch` | **0** | `0` |
| **Total** | **60** | Exact `60 / 60` closure (`45` `flags` + `15` `pairs`) |

**Document, version, notice & overlap status (`27 / 27` articles):**
- Unique documents by relevance: `13` `direct_asthma`, `10` `adjacent_respiratory_or_allergy`, `3` `incidental_mention`, `1` `non_asthma_broad`; **25 / 27** documents carry at least one `confirmed_numerical_or_table_error`.
- **PMC version inventory (`27 / 27`):** All **27 / 27** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) (`0` unlisted `.1` omissions): **25 / 27** are sole `versions = 1` (absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv); sole `v1` is not separate proof against unindexed publisher updates). **`2 / 27` are multi-version (`versions = 1|2`, `current = 2`):**
  - **`PMC9454084`:** `.1` vs `.2` XML table diff shows only spacing/hyphen formatting differences (`31` diff lines); all `4` flagged cells are identical across versions (`1`-decimal-then-integer double rounding).
  - **`PMC8761047`:** `.1` vs `.2` XML table diff has `0` diff lines; Table 5 `R5 C6` (`B=0.434, SE=0.175, Wald=5.662, OR=1.397`) is unchanged in `.2`.
- **PubMed / Crossref notices:** `0 / 27` carry retraction, EoC, or erratum notices in this snapshot.
- **Cross-track overlaps:** **`PMC8972864`** (`PMID:35315428`) overlaps [`../../abstracts/partitions/checks.csv`](../../abstracts/partitions/checks.csv) (`sex` partition `60|27 = 87`). `0` other deliverable overlaps.

---

## 2. Highlighted Verified Discrepancies (`35` Confirmed Items)

- **High-impact (`affects_conclusion = yes`, `5` items in `5` articles):**
  - **`PMC8909487.1`** (`REV17500-13`, `direct_asthma`): Table 3 reports impossible `p=1.69` for baseline ACT score (`10.4` vs `21.9`).
  - **`PMC8893278.1`** (`REV17500-16`, `direct_asthma`): Table 5 `LABA >2,300 DDD` prints `aHR=11.4` outside `95% CI (0.45–10.5)`.
  - **`PMC8761047.1`** (`REV17500-21`, `direct_asthma`, unchanged in `.2`): Table 5 `Female gender` prints `B=0.434`, `SE=0.175`, `Wald=5.662`, `OR=1.397` (vs `exp(0.434)=1.543`, `Wald=6.150`).
  - **`PMC8763256.1`** (`REV17500-22`, `direct_asthma`): Table 8 prints `OR=0.43` below `95% CI 0.65–3.42` (`CI` spans `1.0` despite `P=0.01`; row `r8` `FEV1/FVC` also prints `1.85 [1.87–65.87]`).
  - **`PMC8695657.1`** (`REV17500-29`, `direct_asthma`): Table 4 `Paternal smoking` adjusted `OR=1.44` lies opposite `95% CI 0.22–0.86` (`p=0.02`; unadjusted prints `1.75 [0.48–1.15]`).
- **Additional notable confirmed errors:**
  - **`PMC9293125.1`** (*Allergy* 2021 mepolizumab review, `direct_asthma`, `2` rows): Table 2 `COLUMBA` immunogenicity `1/346 (8%)` vs `0.29%` (`+7.7 pp`); `METREX` Placebo `2/395 (2%)` vs `0.51%`.
  - **`PMC8724831.1`** (*AAIR* 2022, `adjacent_respiratory_or_allergy`): `61/10,030 (0.006%)` (decimal proportion labeled `%` instead of `0.61%`).
  - **`PMC8502338.1`** (`adjacent_respiratory_or_allergy`, `2` rows): impossible `P=1.050` and `11/34 (23.4%)` vs `32.4%`.
  - **`PMC8615363.1`** (`direct_asthma`): Table 5 `41/98 (49.0%)` vs `41.8%`.
  - **`PMC9023083.1`** (`adjacent_respiratory_or_allergy`): `3/7181 (0.4%)` vs `0.04%` and `8/29986 (0.3%)` (column `N=3018`).
  - **`PMC8943578.1`** (`non_asthma_broad`): correlation coefficient `1.87` (`|r| > 1`).
  - Other confirmed rows across `PMC9039535.1` (`2`), `PMC8966116.1`, `PMC8949211.1`, `PMC8899503.1`, `PMC9704441.1` (`2`), `PMC8812987.1`, `PMC8847253.1`, `PMC8972864.1` (`1/9 [11.2%]`), `PMC8974817.1`, `PMC8535261.1`, `PMC9020248.1` (`t=0.23, P=0.66`), `PMC8575179.1` (`2`), `PMC8678853.1` (`3` `t_pairs`), and `PMC8594620.1` (`1/26 [2.8%]`) — exact rows in [`adjudications.csv`](adjudications.csv).

---

## 3. Benign (`23`) & Indeterminate (`2`) Highlights

- **Benign (`23`):**
  - **`PMC8547609.1`** (`11` `t_pairs`, `incidental_mention`): **11 / 11** printed `P` values fall inside exact `2`-dp half-ULP rounding bounds for `t` formatted with trailing `'0'` (e.g., `t=0.000` encloses `p=0.998`).
  - **`PMC8615363.1`** (`7` rows, `direct_asthma`): consistent `1`-dp rounding-up pattern (`41.75%→41.8%`, `20.74%→20.8%`, `12.35%→12.4%`, `12.95%→13.0%` ×3, `15.75%→15.8%`).
  - **`PMC9454084.1`** (`4` rows, `adjacent_respiratory_or_allergy`, unchanged in `.2`): `1`-decimal-then-integer double rounding (`39.47%→40%`, `31.46%→32%`, `13.48%→14%`, `11.46%→12%`).
  - **`PMC8972864.1`** (`1` row, `direct_asthma`): `11/87 (12.7%)` adjusts column sum to `100.0%` (`17.2+70.1+12.7`).
- **Indeterminate (`2`):** `PMC8594620.1` (`14/26=53.85%` vs `53.9%`, `56/95=58.95%` vs `59.0%`).
