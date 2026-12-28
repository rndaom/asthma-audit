# Broad Full-Text Numerical Audit Review (Rows `40001..45000`: `54` Articles, `149` Items)

Check date: `2026-12-28`
Input: 1-based data rows `40001..45000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **54** unique flagged documents and **149** exact candidates (**143** `flags` + **6** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**149** rows, `BREV40000-001`..`BREV40000-149`, exact **25** columns matching `review-2500`–`broad-review-35000`; `54/54` S3 OA `.1` XMLs `sha256_verified = true`; exact `149/149` closure; zero patient-identifying data).

## 1. Verdict Summary (`149` Items across `54` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **67** | `39` `adjacent_respiratory_or_allergy`, `24` `non_asthma_broad`, `4` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **56** | `34` `adjacent_respiratory_or_allergy`, `19` `non_asthma_broad`, `3` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **26** | `17` `non_asthma_broad`, `9` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **149** | Exact `149 / 149` closure (`143` `flags` + `6` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `149 / 149` exact closure):**
- `tier1_title_abstract_keyword_table`: **`38`** (`25.5%`)
- `tier2_body_high_signal`: **`48`** (`32.2%`)
- `tier3_incidental_or_reference_only`: **`63`** (`42.3%`)

**Cumulative `broad` context (`1..45,000`):** Across all `45,000` screened broad records (`467` flagged articles, `1,798` items; `T1 = 839`, `T2 = 576`, `T3 = 383`; `discrepancy = 978`, `explanation = 275`, `parser = 538`, `unresolved = 7`; `363` articles with confirmed discrepancies), **`3 / 467` (`0.64%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`54 / 54` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`PMC5635285.1` enrolls 5,307 bronchospasm ED visits and 916 controls with `0` title/abstract asthma mentions and remains `adjacent_respiratory_or_allergy`), `31` `adjacent_respiratory_or_allergy`, `17` `non_asthma_broad`, `6` `incidental_mention`. **40 / 54** documents carry at least one `confirmed_numerical_or_table_error` (`22` `adjacent_respiratory_or_allergy`, `14` `non_asthma_broad`, `4` `incidental_mention`). All **149 / 149** rows are rated `affects_conclusion = no` (`144` exact `no` plus `5` qualified `no_*` labels: `no_descriptive_table_1_only`, `no_formatting_concatenation`, `no_secondary_ci_typo`, `no_copied_ci_or_typo`, `no_minor_table_rounding`).
- **PMC version inventory & notices (`54 / 54`):** All **54 / 54** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **1 / 54** carries a published erratum in PubMed/Crossref (`PMC12465424.1`: `ErratumIn PMID:41266991`, `doi:10.1186/s12879-025-12034-7`, Crossref `2025-11-20`) and **1 / 54** carries a linked comment (`PMC12596073.1`: `CommentIn doi:10.1093/rheumatology/keaf354`; truncated notice string completed during verification).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC11904110.1`** (`23 / 23` benign, `adjacent_respiratory_or_allergy`, *Health Science Reports* 2025): Table 5 prints all `23` flagged 95% CIs upper-first (e.g., `1.028 [1.067–0.990]`, `0.913 [1.483–0.562]`, `1.680 [4.162–0.678]`); reversed bounds match each printed OR.
- **`PMC12774940.1`** (`11 / 11` parser FPs, `non_asthma_broad`, *Aging Clinical and Experimental Research* 2026): Table 2 pairs unstandardized `Coef`/`SE` with per-SD `OR (95% CI)` (e.g., `BMI`: `-0.344 / 0.028 = -12.29` vs `ln(0.21)/SE_lnOR = -11.7`; `Cognition`: `-0.033 / 0.012 = -2.75` vs `ln(0.79)/SE_lnOR = -2.95`); z-scores agree.
- **`PMC12465424.1`** (`1` confirmed, `adjacent_respiratory_or_allergy`, *BMC Infectious Diseases* 2025): Table 3 prints `2/175 (1.5%)` vs exact `1.1%` in a cohort with a published erratum (`ErratumIn PMID:41266991`, `10.1186/s12879-025-12034-7`).
- **`PMC11821732.1`** (`5` confirmed + `5` benign, `adjacent_respiratory_or_allergy`, *Canadian Journal of Anaesthesia* 2024): Table 1 `Diabetes mellitus` prints `90/600 (32%)` vs exact `15.0%` (`+17.0 pp`) and `484/1042 (47%)` vs `46.45%`, alongside `5` two-step rounded percentages (`763/1642 = 46.47%` → `47%`).
- **`PMC13521439.1`** (`4` confirmed, `adjacent_respiratory_or_allergy`, *Annals of the American Thoracic Society* 2026): Table 3 prints `62/97 (68.1%)` vs `63.9%`, `139/197 (72.6%)` vs `70.6%` (repeating adjacent column `72.6`), `81/107 (78.5%)` vs `75.7%`, and `19/150 (79.3%)` vs `119/150 = 79.3%` (`56+63 = 119`).
- **`PMC12394050.1`** (`4` confirmed, `adjacent_respiratory_or_allergy`, *Frontiers in Endocrinology* 2025): Table 4 conflicts include `Bilirubin` (`β = -0.09, SE = 0.02, Z = -3.99, P = 0.046` vs implied `p = 6.6e-5`), `BMI` (`β = 0.05` vs `OR = 1.16, Z = 7.56`), and `b/SE = -11.07` vs printed `Z = -10.56`.
- **`PMC5635285.1`** (`3` confirmed `t_pairs`, `adjacent_respiratory_or_allergy`, *Canadian Respiratory Journal* 2017): Table 2 air-pollutant/weather comparisons print `t = 1.655, P = 0.055` (two-sided bound `0.098`), `t = 0.884, P = 0.041` (two-sided `0.376`), and `t = -0.345, P = 0.102` (two-sided `0.730`).
- **Additional standout confirmed findings:** `PMC11121026.1` (`2`: dropped decimals on OR `3667 [0.849–15.844]` and `5010 [1.397–17.971]`), `PMC12510598.1` (`2`: dropped minus signs on `β = 0.176, 0.309` matching `OR = 0.838, 0.734`), `PMC11129023.1` (`10×` shift `-0.68 [-0.76 to -5.9]` for `-6.8 [-7.6 to -5.9]`), `PMC10850747.1` (`Polyp OR = 2.774 [1.287–1.710]`, duplicated CI), `PMC10780847.1` (`OR = 1.19 [1.23–3.17]`, duplicated from next row `1.23–3.16`), `PMC13385563.1` (`2`: `SE = 0.04` vs `Wald = 4.40, P = 0.036`; `β = 0, SE = 1.52` vs `OR = 1.00 [1.00–1.01]`), `PMC12596073.1` (`HR = 1.57 [0.98–1.35]`, `CommentIn doi:10.1093/rheumatology/keaf354`), `PMC13459158.1` (`0.422 [0.277–0.007]`), `PMC10589509.1` (`Female vaccinated 98/234 [48.3%]` vs `41.9%`), `PMC11609297.1` (concatenated p-value cell `'10.09'`), `PMC12591177.1` (`4` confirmed + `1` benign: `1/6 [20%]`, `13/16 [80%]`, `5/8 [60%]`, `10/26 [39%]`), `PMC13191795.1` (`4` confirmed + `13` two-step rounded benign), and `PMC12490160.1` (`5/163 [3.2%]` vs `3.07%`).
- **Other parser false positives (`15`):** `PMC13566357.1` (`5`: Wald statistic column read as p-value), `PMC13545557.1` (`3`), `PMC11273637.1` (`3`), `PMC11179378.1` (`2`), `PMC11009035.1` (`1`), and `PMC13085294.1` (`1`).
- **Other benign (`15`):** `PMC8907722.1` (`5`), `PMC13232901.1` (`3`), `PMC13489823.1` (`2`: 1-sided `t`-test `p = .267, .245` at `df = 102`), `PMC13071033.1` (`1`), `PMC11024297.1` (`1`), `PMC11468093.1` (`1`), and `PMC13088491.1` (`1`).
