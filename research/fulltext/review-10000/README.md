# Full-Text Numerical Audit Review (Rows `10001..12500`: `27` Articles, `54` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`10001..12500`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **27** unique flagged documents containing **54** exact candidates (**39** `flags` + **15** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**54** rows, exact **25** columns matching `review-2500`, `review-5000`, and `review-7500`; `27/27` S3 OA XMLs **`sha256_verified = true`**; exact `54/54` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`54` Items across `27` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **32** | `21` `direct_asthma`, `5` `adjacent_respiratory_or_allergy`, `4` `incidental_mention`, `2` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **8** | `8` `direct_asthma` |
| `indeterminate_requires_raw_data_or_source` | **7** | `5` `direct_asthma`, `1` `adjacent_respiratory_or_allergy`, `1` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **7** | `5` `adjacent_respiratory_or_allergy`, `2` `direct_asthma` |
| **Total** | **54** | Exact `54 / 54` closure (`39` `flags` + `15` `pairs`) |

**Document, present-version, notice & overlap status (`27 / 27` articles):**
- Unique documents by relevance: `17` `direct_asthma`, `6` `adjacent_respiratory_or_allergy`, `2` `incidental_mention`, `2` `non_asthma_broad`; **18 / 27** documents have at least one `confirmed_numerical_or_table_error`.
- All **27 / 27** PMCIDs appear in committed [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`0` unlisted `.1` omissions) and **0 / 27** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **1 / 27** carries a linked notice: **`PMC10730871.1`** (`ErratumIn PMID:38374127` / `PMC10876518`, `2024-02-19`, DOI `10.1038/s41598-024-53866-8`), which fixes an Abstract phrase (`"international pharmaceutical federation"` → `"idiopathic pulmonary fibrosis"`) and does not revise Table 1. **0 / 27** others carry notices in this snapshot.
- **Cross-track overlaps (`research/abstracts/`, `research/replications/`):**
  - **`PMC10698450`** (`PMID:38078144`, `10` `t_pairs`) overlaps [`../../replications/column-c/README.md`](../../replications/column-c/README.md) and [`../../replications/column-c/METHODS.md`](../../replications/column-c/METHODS.md).
  - **`PMC11140317`** (`PMID:38827874`, `REV10000-03`) overlaps [`../../abstracts/partitions/checks.csv`](../../abstracts/partitions/checks.csv) (sex partition check `210+196=406`).

---

## 2. Highlighted Verified Discrepancies (`32` Confirmed Items)

- **High-impact `direct_asthma` (`12` items in `2` articles, `6` with `affects_conclusion = yes`):**
  - **`PMC10727686.1`** (`REV10000-53..54`, Table 2): `Sputum eosinophils%` non-adjusted prints `OR=1.91` vs `exp(0.09)=1.094` and `95% CI 1.0350–1.1581` (geometric mean `1.095`); adjusted prints `OR=1.53` vs `exp(0.11)=1.116` and `95% CI 1.0316–1.2117` (geometric mean `1.118`). The Abstract states `"every 1% increase in sputum eosinophils doubled the likelihood of a switch"`, conflating *odds* with *probability/likelihood* and reflecting the `1.91` figure rather than ~`9%–12%` higher odds per `1%` increase.
  - **`PMC10698450.1`** (`REV10000-31..40`, Tables 4–8, `10` `t_pairs`; overlaps `column-c`): all `10` fail two-sided `t` bounds (`df=64..128`); `4` cross `0.05` (`IL-6 t=1.891, P=0.012` vs `0.061–0.063`; `IL-4 t=1.673, P=0.018` vs `0.097–0.099`; pre/post `CD8+ t=0.794/0.947, P=0.001/0.003` vs `0.429–0.430` / `0.345–0.347`).
- **Additional confirmed errors (`20` items across `16` articles):**
  - `OR`/`Exp(B)` vs `B` or `95% CI`: `PMC11140317.1` (`B=+0.420` vs `Exp(B)=0.657`), `PMC11447306.1` (`R2`: `B=+0.012` vs `OR=0.987`, `exp(-0.012)=0.988`), `PMC10854120.1` (`OR=2.462` outside `[0.200, 0.827]`, `1/OR=0.406`), `PMC10862070.1` (`OR=0.141` outside `[3.085, 6.429]`), `PMC10827941.1` (`OR=0.882` outside `[1.075, 1.528]`), `PMC10730871.1` (`2` Table 1 COPD Alcohol rows unfixed by 2024 erratum), `PMC10803984.1` (`'02 to 1.11'`), `PMC10714015.1` (`0.24 [0.55–1.08]`), `PMC10676224.1` (`2`: `2.01` and `2.36` > UCL), `PMC10564573.1` (`3` Table 5 `Exp(B)` vs `exp(B)`), `PMC10559784.1` (`1.77 [1.30–1.41]`).
  - Proportion / `%` errors: `PMC11192640.1` (`R45`: `11/57 [16%]` vs `19%`, col sum `97%`), `PMC11099712.1` (`16/20 [78%]` vs `80%`), `PMC10764627.1` (`44/133 [33.3%]` vs `33.08%`, `+0.22 pp`; `44/132=33.33%` if 1 unstated missing), `PMC10768388.1` (`128/169 [47.6%]` vs `75.7%`), `PMC10540395.1` (`1/204 [1.6%]` vs `0.49%`; `57+5+1=63` sum `30.9%=63/204`, while `1/63=1.59%`).

---

## 3. Defensible Non-Error (`15`) & Indeterminate (`7`) Findings

- **Benign (`8`, all `direct_asthma`):** `PMC10600848.1` (`4` rows in Tables 2–4 where all printed `p`-values end in `'0'`, matching `2`-dp rounding: `0.744→0.740`, `0.022→0.020`, `0.814→0.810`, `0.923→0.920`), `PMC10768388.1` (`2` Table 2 rows `9/57 [16.1%]` and `11/57 [19.6%]` matching responding `n=56` with `1` missing), `PMC10839625.1` (`10/30 [30%]` matching total-cohort `10/33=30.3%`), `PMC11054093.1` (`4/164 [3%]` vs `2.44%`, yielding exact `68+29+3=100%` sum).
- **Parser false positives (`7`):** `PMC10890354.1` (`5` dual-subgroup `n1/n2` slash cells where `n2/N` matches every `%`: `2/51=4%`, `5/52=10%`, `14/51=27%`, `2/52=4%`, `4/51=8%`), `PMC10810485.1` (`2` Table 5 `Approximate T` values `-4.012`, `-4.387` misread as correlation `r`).
- **Indeterminate (`7`):** `PMC11192640.1` `R5` (`10/29=34.48%` vs `35%`, double rounding feasible), `PMC11024998.1` (`185/1263=14.648%` vs `14.7%`, double rounding feasible), `PMC11447306.1` `R3` (`exp(-0.003)=0.9970` vs `0.996`), `PMC11375676.1` (`t=0.26, p=.790` vs half-ULP bound `>=.7910`), `PMC10648896.1` (`-2.07/46.34=-0.04467` vs `T=-0.05`, double rounding feasible), `PMC10560749.1` (`2`: `exp(-0.62)=0.5379` truncates to `0.53`; `b=0.035→0.04` gives `exp(0.035)=1.0356`, truncating to `1.03`).
