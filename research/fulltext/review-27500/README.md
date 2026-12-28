# Full-Text Numerical Audit Review (Rows `27501..30000`: `25` Articles, `52` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`27501..30000`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **25** unique flagged documents containing **52** exact candidates (**51** `flags` + **1** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**52** rows, `REV27500-001`..`REV27500-052`, exact **25** columns matching `review-2500`–`review-25000`; `25/25` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `52/52` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`52` Items across `25` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `benign_explanation_weighted_or_denominator_or_rounding` | **22** | `16` `adjacent_respiratory_or_allergy`, `6` `direct_asthma` |
| `confirmed_numerical_or_table_error` | **21** | `16` `direct_asthma`, `3` `non_asthma_broad`, `2` `adjacent_respiratory_or_allergy` |
| `parser_false_positive_column_or_unit_mismatch` | **9** | `9` `direct_asthma` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **52** | Exact `52 / 52` closure (`51` `flags` + `1` `pairs`) |

**Document, version, notice & overlap status (`25 / 25` articles):**
- Unique documents by relevance: `19` `direct_asthma`, `3` `adjacent_respiratory_or_allergy`, `3` `non_asthma_broad`; **19 / 25** documents carry at least one `confirmed_numerical_or_table_error` (`0` rows rated `affects_conclusion = yes`).
- **PMC version inventory (`25 / 25`):** All **25 / 25** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`0` unlisted `.1` omissions) and **0 / 25** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **1 / 25** carries a linked notice: **`PMC6023216.1`** (`ErratumIn PMID:30753244`, `10.1371/journal.pone.0212522`, `2019-02-12`, Competing Interests only; does not address Table 4). **0 / 25** others carry notices in this snapshot.
- **Cross-track overlaps:** **`PMC6182197`** (`PMID:30306750`, `REV27500-047..050`) overlaps [`../../abstracts/crosswalk.csv`](../../abstracts/crosswalk.csv) and [`../../clinical/independent-extension/`](../../clinical/independent-extension/probabilities_ext.md) (`PEX-27`, which flags 3 `<0.000` p-values separately from the 4 binary-split Table 1 parser FPs here). `0` other prior overlaps.

---

## 2. Reporting Conflicts vs Reevaluation-Supported Conclusions

Several confirmed discrepancies reflect **reporting conflicts** where adjacent values or reevaluation point to a specific underlying result rather than overturning the study conclusion (all unconfirmed hypotheses remain conditional without raw data/source output):

- **`PMC5772657.1`** (`REV27500-013`, `direct_asthma`, Table IV): printed `FVC t=1.933` gives two-sided `p=0.0562` (`df=94`), whereas recomputing from printed `M±SD` (`2.69±0.87` vs `2.35±0.73`, `n=48/48`) yields Student **`t=2.074`** (`p=0.041`), matching the printed `P=0.041` — so `t` is the discordant cell while the reported significance matches the summary statistics.
- **`PMC5953316.1`** (`REV27500-024`, `direct_asthma`, Table 3): `Caregiver gender` prints `3.4 (-8.5, 1.7)`, whose CI midpoint is **`-3.4`** (missing minus sign hypothesis; CI still spans `0`).
- **`PMC5872241.1`** (`REV27500-023`, `direct_asthma`, Table 3): `Absolute Treg count` prints `β=0.41 (0.23–0.50), P=0.14` — point estimate/CI disagree with the non-significant `P=0.14`; cannot resolve which cell is erroneous without source output.
- **`PMC6048726.1`** (`REV27500-027`, `direct_asthma`, Table 2): `Adherence Good` prints `COR=3.840 (0.657–2.429), p=0.135` — CI spans `1.0` matching `p=0.135`, while `COR=3.840` lies outside the printed interval.
- **`PMC6155548.1`** (`REV27500-043`, `direct_asthma`, Table 3): `No Tobacco Use` prints `COR=1.07 (524–2.186)` — missing decimal on `0.524` (`sqrt(0.524 × 2.186)=1.070`), consistent with non-significant `p=0.853`.
- **`PMC5650135.1`** (`REV27500-007`, `direct_asthma`, Table 3): `Asthma Pre-FP` prints `β=1.85 (0.601–1.028), P=0.008` — point estimate lies outside the printed `95% CI` while `P=0.008` and `F=10.63` remain reported.

---

## 3. Additional Confirmed Errors (`15`), Benign (`22`), & Parser FPs (`9`)

- **Other confirmed errors (`15`):** `PMC5836860.1` (`2`: `GINIplus` `2839/5830 [49.7%]`, `1148/1268 [89.1%]`), `PMC5774767.1` (`2`: Model 2 `-0.009 [-0.003, -0.002]`, Model 6 `-0.010 [-0.016, -0004]`), `PMC5673723.1` (`p=1.04`), `PMC5708647.1` (`-2.49 [-2.92 to -2.92]`), `PMC5751874.1` (`-0.14 [-0.017, -0.0099]`), `PMC5763358.1` (`17/210 [9%]`), `PMC5870296.1` (`150/377 [38%]`), `PMC6023216.1` (`1.17 [0.90–0.98]`, COI-only erratum `PMID:30753244`), `PMC6041717.1` (`0.84 [0.72–0.72]`), `PMC6158376.1` (`aOR=1.1` vs `1.16–1.17`), `PMC6170973.1` (`641/1884 [54.14%]`, matches `641/1184`), `PMC6180395.1` (`136/192 [72.18%]`), and `PMC6966973.1` (`24/42 [64.3%]`, matches `27/42`).
- **Benign (`22`):** **`PMC6130535.1`** (`15` WHY Table 3 rows: every `%` matches `/50` total physicians while fractions show the preceding cascade step), **`PMC5836860.1`** (`3` MAS 2-step rounding), **`PMC5707706.1`** (`2` magnitude-ordered negative CIs), **`PMC5644536.1`** (`24/85=28.24%→28.3%`, sum-to-100.0%), and **`PMC6944204.1`** (`13/17=76.47%→76.5%→77%`).
- **Parser false positives (`9`, all `direct_asthma`):** **`PMC5603476.1`** (`5` `Never-smoker/ex-smoker` `b/(a+b)%` shares) and **`PMC6182197.1`** (`4` `Male/female (% male)` binary splits; overlaps `PEX-27`).
