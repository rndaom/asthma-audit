# Broad Full-Text Numerical Audit Review (Rows `10001..15000`: `52` Articles, `131` Items)

Check date: `2026-12-28`
Input: 1-based data rows `10001..15000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **52** unique flagged documents and **131** exact candidates (**127** `flags` + **4** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**131** rows, `BREV10000-001`..`BREV10000-131`, exact **25** columns matching `review-2500`–`broad-review-5000`; `52/52` S3 OA `.1` XMLs `sha256_verified = true`; exact `131/131` closure; zero patient-identifying data).

## 1. Verdict Summary (`131` Items across `52` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **84** | `49` `adjacent_respiratory_or_allergy`, `28` `non_asthma_broad`, `4` `direct_asthma`, `3` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **35** | `12` `non_asthma_broad`, `12` `incidental_mention`, `11` `adjacent_respiratory_or_allergy` |
| `parser_false_positive_column_or_unit_mismatch` | **12** | `10` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **131** | Exact `131 / 131` closure (`127` `flags` + `4` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `131 / 131` exact closure):**
- `tier1_title_abstract_keyword_table`: **`60`** (`45.8%`)
- `tier2_body_high_signal`: **`40`** (`30.5%`)
- `tier3_incidental_or_reference_only`: **`31`** (`23.7%`)

**Cumulative `broad` context (`1..15,000`):** Across `15,000` screened broad records (`136` flagged articles, `588` items; `T1 = 382`, `T2 = 128`, `T3 = 78`), **`3 / 136` (`2.2%`)** flagged documents are `direct_asthma` (`2` with confirmed discrepancies: `PMC13297123.1` in `broad-review-0000` and `PMC11937007.1` in this batch).

**Document relevance, version, and notice status (`52 / 52` articles):**
- Unique documents by relevance: **`1`** `direct_asthma` (**`PMC11937007.1`**, `BREV10000-063..066`, upgraded during QA because Table 2 directly models asthma alongside COPD and chronic bronchitis), `25` `adjacent_respiratory_or_allergy`, `21` `non_asthma_broad`, `5` `incidental_mention`. **40 / 52** documents carry at least one `confirmed_numerical_or_table_error` (`1` `direct_asthma`, `21` `adjacent_respiratory_or_allergy`, `16` `non_asthma_broad`, `2` `incidental_mention`). All **131 / 131** rows are rated `affects_conclusion = no` (including qualified `no_*` labels).
- **PMC version inventory (`52 / 52`):** **`PMC7985684`** (`1|2`, listed in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv)) was checked against `PMC7985684.2.xml`; the swapped Chongqing percentages (`58/65 [89.71%]` vs `61/68 [89.23%]`) persist unchanged in v2. All other **51 / 52** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from `current.csv`. *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **0 / 52** carry an erratum, expression of concern, or retraction in PubMed/Crossref records (`PMC12587280.1` has editorial `CommentIn PMID:40817860`). `PMC11829781.1` has no DOI recorded in XML metadata.

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations distinguish reporting discrepancies from study conclusions and remain conditional where raw data or software output are absent:

- **`PMC11937007.1`** (`BREV10000-063..066`, **`direct_asthma`**, *Front Public Health* 2025, `4` confirmed): Table 2 `Moderate` exposure prints Wald `p`-value conflicts for Asthma (`b = 0.62, SE = 0.14`, Wald `p = 9.5e-6` vs `0.002`), COPD (`b = 0.74, SE = 0.17`, Wald `p = 1.3e-5` vs `0.001`), and Chronic bronchitis (`b = 0.65, SE = 0.15`, Wald `p = 1.5e-5` vs `0.004`, plus `exp(0.65) = 1.916` vs printed `OR = 1.75`). Cross-referenced in [`../../datasets/rng-crosswalk/README.md`](../../datasets/rng-crosswalk/README.md) and [`../../replications/pollution/README.md`](../../replications/pollution/README.md).
- **`PMC13077355.1`** (`8` confirmed, `adjacent_respiratory_or_allergy`, *J Thorac Dis* 2026): Every row in Table 2 prints `OR` below its own 95% CI (e.g., `0.034 [0.160–0.754]`, geometric midpoint `0.347`; `0.413 [1.689–6.909]`, geometric midpoint `3.416`).
- **`PMC13010288.1`** (`8` confirmed, `non_asthma_broad`, *Front Med* 2026): Tables 3–4 display systematic `exp(B)` vs `OR` mismatches (e.g., `exp(2.23) = 9.30` vs `2.12`; `exp(3.02) = 20.49` vs `2.31`; `exp(3.25) = 25.79` vs `4.92`).
- **`PMC13593120.1`** (`9` confirmed, `adjacent_respiratory_or_allergy`, *Medicine* 2025): All `9/9` Table 8 rows print Wald chi-square values under column header `Z` (printed `P` values match chi-square `df = 1`).
- **`PMC7985684.1`/`.2`** (`2` confirmed, `adjacent_respiratory_or_allergy`, *CSBJ* 2021): Swapped `89.71%` / `89.23%` between Chongqing Severe (`58/65`) and Mild (`61/68`); confirmed persisting unchanged in `PMC7985684.2.xml`.
- **`PMC13018744.1`** (`4` confirmed, `adjacent_respiratory_or_allergy`, *Thorax* 2026): `RHF` prints `72/304 (21%)` (`30 + 32 = 62`, exact `23.7%` for `72/304`), and three `Severe` cells exceed printed ratios by `+5.1` to `+7.2 pp`.
- **`PMC12727393.1`** (`4` confirmed, `adjacent_respiratory_or_allergy`): `34/115 (29.79%)` and `81/115 (70.21%)` repeat the Table 2 `115/386` and `271/386` percentages verbatim.
- **`PMC13244200.1`** (`3` confirmed, `7` benign, `adjacent_respiratory_or_allergy`): Table 5 prints `1.73 (2.65 to 3.89)` (outside CI) plus two Table 4/5 negative CI discrepancies; `7` other rows are magnitude-ordered negative CIs matching midpoints.
- **`PMC12627029.1`** (`3` confirmed, `non_asthma_broad`): Table 5 `Total perioperative use` prints `OR = 0.512` outside `0.765–0.998` (`exp(-0.135) = 0.874`) and `Wald = 3.797, P = 0.051` vs `(-0.135/0.344)² = 0.154`.
- **`PMC10087516.1`** (`3` confirmed, `adjacent_respiratory_or_allergy`, *Allergy* 2022, baseline characteristics in tonsillar RNA-seq): `Asthma 5/21 (27%)` vs `23.8%`; swapped cough percentages (`2/18 [4%]`, `1/25 [11%]`).
- **Additional standout confirmed findings:** `PMC13061010.1` (`1.02 [3.24 to 127.13]`, AIT physician survey), `PMC11657521.1` (`OR = 0.76 [0.22–0.63]`, `exp(-0.27) = 0.763`), `PMC12908173.1` (`-0.018 [-0.014, 0.010], p = 0.754`), `PMC13825869.1` (`TGFBR2`: `exp(0.17) = 1.185` vs `1.28`; `CCL5`: `exp(0.13) = 1.139` vs `1.19`), `PMC11829781.1` (`OR = 13.164` vs `exp(2.719) = 15.165`, no DOI), `PMC12672305.1` (`-0.227 [-533.020, -1.860]`), `PMC13466433.1` (`R5/R20 t = 2.06, p = 0.002`), and `PMC13237986.1` (`0.49 [0.87–1.21]`).
- **Parser false positives (`12`):** `PMC13099877.1` (`10` Table 5 `IRR`/`CIhigh` misread as `p`-values; actual col 7 `p` values `0.0788`–`0.9575`) and `PMC13885838.1` (`2` Pearson `chi2(1)` values in a shared `'t'` row).
- **Benign (`35`):** `PMC9624320.1` (`8`), `PMC13244200.1` (`7`), `PMC13760888.1` (`5`), `PMC11665170.1` (`3`), `PMC13544915.1` (`3`), `PMC13103280.1` (`2`), `PMC13333820.1` (`2`), `PMC12301500.1` (`1`), `PMC12505592.1` (`1`), `PMC13048863.1` (`1`), `PMC13538029.1` (`1`), and `PMC13633457.1` (`1`).
