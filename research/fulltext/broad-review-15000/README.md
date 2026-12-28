# Broad Full-Text Numerical Audit Review (Rows `15001..20000`: `59` Articles, `172` Items)

Check date: `2026-12-28`
Input: 1-based data rows `15001..20000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **59** unique flagged documents and **172** exact candidates (**148** `flags` + **24** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**172** rows, `BREV15000-001`..`BREV15000-172`, exact **25** columns matching `review-2500`–`broad-review-10000`; `59/59` S3 OA `.1` XMLs `sha256_verified = true`; exact `172/172` closure; zero patient-identifying data).

## 1. Verdict Summary (`172` Items across `59` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **106** | `68` `adjacent_respiratory_or_allergy`, `35` `non_asthma_broad`, `3` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **38** | `25` `incidental_mention`, `7` `non_asthma_broad`, `6` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **28** | `15` `non_asthma_broad`, `13` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **172** | Exact `172 / 172` closure (`148` `flags` + `24` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `172 / 172` exact closure):**
- `tier1_title_abstract_keyword_table`: **`62`** (`36.0%`)
- `tier2_body_high_signal`: **`96`** (`55.8%`)
- `tier3_incidental_or_reference_only`: **`14`** (`8.1%`)

**Cumulative `broad` context (`1..20,000`):** Across `20,000` screened broad records (`195` flagged articles, `760` items; `T1 = 444`, `T2 = 224`, `T3 = 92`), **`3 / 195` (`1.5%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`59 / 59` articles):**
- Unique documents by relevance: **`0`** `direct_asthma`, `31` `adjacent_respiratory_or_allergy`, `23` `non_asthma_broad`, `5` `incidental_mention`. **49 / 59** documents carry at least one `confirmed_numerical_or_table_error` (`28` `adjacent_respiratory_or_allergy`, `18` `non_asthma_broad`, `3` `incidental_mention`). `affects_conclusion` is `yes` (`1`, `BREV15000-031`), `yes_baseline_imbalance` (`1`, `BREV15000-125`, refined during QA), and `no` or qualified `no_*` (`170`).
- **PMC version inventory & notices (`59 / 59`):** All **59 / 59** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **0 / 59** carry an erratum, expression of concern, or retraction in PubMed/Crossref records (`PMC12060751.1` has editorial `CommentIn PMID:40075465`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations distinguish reporting discrepancies from study conclusions and remain conditional where raw data or software output are absent:

- **`PMC12640629.1`** (`BREV15000-031`, `adjacent_respiratory_or_allergy`, **`affects_conclusion = yes`**, *Cureus* 2025): Table 1 (`Difference in length of stay as a function of the number of viruses`, primary outcome comparison) prints `2.86 ± 1.698` (`n = 240`) vs `3.36 ± 1.376` (`n = 57`), `t = -1.736, p = 0.077`. Recomputing from `t = -1.736` (`df = 295`) yields `p = 0.0836`, whereas recomputing from summary means and SDs gives **Student `t = -2.067, p = 0.0396`** and **Welch `t = -2.351, p = 0.0207`** (both `< 0.05` if raw data match printed summary statistics).
- **`PMC11881604.1`** (`BREV15000-122..125`, `adjacent_respiratory_or_allergy`, `4` confirmed, *Int J COPD* 2025): All 4 baseline (`Before intervention`) `t`/`P` pairs (`n = 43` vs `57`, `df = 98`) disagree with summary means and SDs. Notably, **`BREV15000-125`** (Table 5 baseline `Social function`: `64.26 ± 0.98` vs `65.26 ± 0.98`, printed `t = 1.056, P = 0.098`) recomputes to **`t = -5.052, p < 0.0001`** — refined during QA to **`affects_conclusion = yes_baseline_imbalance`** because the paper's conclusion rests on post-intervention differences while this row masks an unadjusted baseline imbalance.
- **`PMC12552793.1`** (`BREV15000-068..076`, `9` confirmed, `adjacent_respiratory_or_allergy`, *Pan Afr Med J* 2025): All 9 ORs lie outside their printed 95% CIs (including Table 3 `Asthma = Yes` fatigue row `OR = 3 [0.9–1.32]` and `OR = 25.37 [1.68–2.94]`).
- **`PMC13848070.1`** (`8` confirmed, `adjacent_respiratory_or_allergy`, *Front Oncol* 2026): Tables 3–4 show widespread `(B/SE)²` vs printed `Wald`/`P` conflicts (e.g., `Age`: `Wald = 5.531, P = 0.003` vs `0.018`; `chemotherapy`: `Wald = 5.913, P = 0.015` vs `0.145`).
- **`PMC13237287.1`** (`12` confirmed, `adjacent_respiratory_or_allergy`): All 12 `beta` values lie outside their printed 95% CIs (e.g., `0.578 [1.330, 5.358]`, `-0.420 [-55.383, -3.656]`; standardized `beta` paired with unstandardized CI remains an unconfirmed hypothesis without raw output).
- **`PMC13599563.1`** (`6` confirmed, `non_asthma_broad`), **`PMC13615156.1`** (`5` confirmed, `non_asthma_broad`), **`PMC13580761.1`** (`5` confirmed, `non_asthma_broad`), **`PMC12553377.1`** (`5` confirmed, `adjacent_respiratory_or_allergy`), **`PMC12060751.1`** (`3` confirmed, `6` benign, `adjacent_respiratory_or_allergy`: `AHI < 5` prints `5/127 [44.1%]` for residual `56/127`, denominator `2125` vs `2135`), **`PMC13404159.1`** (`2` negative p-values `-0.264`, `-0.487`; `6` benign 2-dp truncated `t_pairs`), **`PMC11743651.1`** (`2` `pairs`: Age `t`/`p`, swapped Male `%`), **`PMC12112784.1`** (`116.622` for `11.662`), **`PMC10045988.1`** (`0.08 [0.20–1.12], p = 0.08`), **`PMC12493111.1`** (`exp(2.105) = 8.207` vs `OR = 16.820`), **`PMC12239430.1`** (`0.47 [0.25–0.27]`), **`PMC13269601.1`** (`p = 1.338`), and **`PMC12683286.1`** (`p = 1.01`).
- **Parser false positives (`38`):** Led by **`PMC12967411.1`** (`23` Table 3 standardized `Beta` paired with unstandardized `SE`), **`PMC11255800.1`** (`6` `chi2(1)` values in a shared `"t value"` row; `2` other rows confirmed), **`PMC13572688.1`** (`5` standardized `Beta` vs unstandardized `B` CI), **`PMC12711982.1`** (`2`), and **`PMC13896821.1`** (`2`).
- **Benign (`28`):** `PMC12486630.1` (`7`), `PMC12060751.1` (`6`), `PMC13404159.1` (`6`), `PMC13430816.1` (`4`), `PMC13436060.1` (`2`), `PMC12340257.1` (`1`), `PMC13459946.1` (`1`), and `PMC13678000.1` (`1`).
