# Full-Text Numerical Audit Review (Rows `30001..32500`: `22` Articles, `43` Items)

Check date: `2026-12-28`
Input: 1-based data rows `30001..32500` of [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv), yielding **22** unique flagged documents and **43** exact candidates (**40** `flags` + **3** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**43** rows, `REV30000-001`..`REV30000-043`, exact **25** columns matching `review-2500`–`review-27500`; `22/22` S3 OA `.1` XMLs `sha256_verified = true`; exact `43/43` closure; zero patient-identifying data).

## 1. Verdict Summary (`43` Items across `22` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `benign_explanation_weighted_or_denominator_or_rounding` | **23** | `13` `adjacent_respiratory_or_allergy`, `8` `direct_asthma`, `2` `non_asthma_broad` |
| `confirmed_numerical_or_table_error` | **20** | `14` `direct_asthma`, `6` `adjacent_respiratory_or_allergy` |
| `parser_false_positive_column_or_unit_mismatch` | **0** | `0` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **43** | Exact `43 / 43` closure (`40` `flags` + `3` `pairs`) |

**Document, version, notice, and overlap status (`22 / 22` articles):**
- Unique documents by relevance: `13` `direct_asthma`, `7` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad`. **15 / 22** documents carry at least one `confirmed_numerical_or_table_error` (`10` `direct_asthma`, `5` `adjacent_respiratory_or_allergy`). `affects_conclusion` is `no` (`36`) or `no_bound_order_reversal_only` (`7`).
- **PMC version inventory (`22 / 22`):** All **22 / 22** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and **0 / 22** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **1 / 22** carries a linked PubMed editorial comment: **`PMC5080970.1`** (`CommentIn PMID:27594439`). **0 / 22** carry an erratum, expression of concern, or retraction in PubMed records for the target article itself.
- **Cross-track overlap:** **`PMC5355290.1`** (`PMID:28086224`, `DOI:10.18632/oncotarget.14595`, `REV30000-034`) overlaps [`../../notices/reconciliation/notice_zero_master_audit.csv`](../../notices/reconciliation/notice_zero_master_audit.csv) (**`NZ-087`**, linked target of separate erratum **`IDX-582`**, *Correction: Asthma and the risk of lung cancer: a meta-analysis*, 2017).

## 2. Reporting Conflicts vs Reevaluation-Supported Conclusions

Where adjacent columns disagree, reevaluation indicates which cell is discordant only when raw summary statistics agree; absent raw data or statistical software output, underlying causes remain conditional hypotheses:

- **`PMC4807945.1`** (`REV30000-005..007`, `direct_asthma`, Table 2): `Phlegm` prints `B=-1.13, SE=8.50, OR=0.32 (0.09–0.98), P=0.04` (Wald `p=0.894`, whereas the printed CI implies `SE~0.61`); `Rhinitis` prints `B=-1.30, SE=3.81, OR=1.27 (0.07–0.97), P=0.04` (`exp(-1.30)=0.273` aligns with `0.07–0.97`, not `1.27`; Wald `p=0.734`, whereas the CI implies `SE~0.67`).
- **`PMC4935459.1`** (`REV30000-010..011`, `direct_asthma`, Table VII): `IL-13` `t=1.528` gives two-sided `p=0.129` vs printed `0.109` (`6.24±3.58` vs `7.59±5.04` give `p=0.088`); `IL-10` `t=2.598` gives two-sided `p=0.011` vs printed `0.006` (`2.39±2.47` vs `3.74±1.98` give `p=0.001`). Source software output is not archived.
- **`PMC5478625.1`** (`REV30000-042`, `direct_asthma`, Table 5): Morisky unadjusted prints `OR=2.3 (0.27–0.71)`, whereas the adjusted column prints `2.43 (1.45–4.08)` (`1/2.43=0.412`, reciprocal CI `[0.245, 0.690]`). Point estimate and CI conflict without raw model output.
- **`PMC5355290.1`** (`REV30000-034`, `direct_asthma`, Table 2, overlaps `NZ-087`/`IDX-582`): Non-smoker subgroup prints `1.28 (1.10–.50)`, consistent with a dropped leading digit on `1.50`.
- **`PMC5541452.1`** (`REV30000-043`, `direct_asthma`, Table 3): BMI prints `−0.10 (−0.17 to 0.03), P=0.0034`, consistent with a dropped minus sign on `−0.03`.
- **`PMC5036728.1`** (`REV30000-018`, `direct_asthma`, Table 2): `Asthma (477)` prints `10/375 (1.5%)`, whereas `10/375=2.67%` and `10/656=1.52%` (Table 1 Male `N=656`).

## 3. Additional Confirmed Errors (`12`) and Benign Explanations (`23`)

- **Other confirmed errors (`12`):** `PMC4729505.1` (`2`: `1/333 [1%]` vs `0.30%`), `PMC4769392.1` (`0.76 [0.76 to 0.52]`), `PMC4899882.1` (`2`: `2.03*** [1.72–1.39]` and `0.99** [1.01–1.03]`), `PMC4974724.1` (`0.12 [0.41–3.11]`), `PMC5080970.1` (`21/78 [28%]` vs `26.9%`; `21/75=28.0%`; `CommentIn PMID:27594439`), `PMC5103193.1` (`16/45 [37.8%]` vs `35.6%`), `PMC5270317.1` (`1.31 [1.08, 1.19]`), `PMC5405446.1` (`0.62 [0.98–3.26], p=0.059`), and `PMC5446948.1` (Table 4 Obesity places `1.453` in the `P value` column with OR/CI blank).
- **Benign (`23`):** **`PMC4976338.1`** (`5`: `TLR8 F CC` `31/144=21.6%` and `TLR10 AG` `47/328=14.4%` sum-to-100.0%; `TLR9` `87/130/53` over `270` integer-rounded `32.0/48.0/20.0%`), **`PMC5473485.1`** (`5`: `3` Table 2 hospital rows dividing by total `14` instead of `10`, `2` Table 3 `44/54=81.48%->81.5%->82%` 2-step rounding), **`PMC5066866.1`** (`4`: magnitude-ordered negative CIs matching midpoints), **`PMC5115756.1`** (`3`: upper-before-lower CI bound order matching geometric means), **`PMC5080970.1`** (`3`: 1-dp-then-0-dp double rounding on `23/78`, `15/77`, `30/78`), **`PMC4727908.1`** (`522/577=90.47%->91%`), **`PMC5164917.1`** (`B=.000` rounding yielding `Exp(B)=.999`), and **`PMC5320072.1`** (one-sided `t[df=48]=0.147` rounded to `0.15`).
