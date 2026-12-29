# Broad Full-Text Numerical Audit Review (Rows `70001..75000`: `61` Articles, `145` Items)

Check date: `2026-12-28`
Input: 1-based data rows `70001..75000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **61** unique flagged documents and **145** exact candidates (**114** `flags` + **31** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**145** rows, `BREV70000-001`..`BREV70000-145`, exact **25** columns matching `review-2500`–`broad-review-65000`; `61/61` S3 OA `.1` XMLs `sha256_verified = true`, plus `.2.xml` for `PMC10145209` and `PMC9524535`; exact `145/145` closure; zero patient-identifying data).

## 1. Verdict Summary (`145` Items across `61` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **99** | `42` `adjacent_respiratory_or_allergy`, `35` `non_asthma_broad`, `22` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **36** | `30` `adjacent_respiratory_or_allergy`, `6` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **10** | `5` `non_asthma_broad`, `4` `adjacent_respiratory_or_allergy`, `1` `incidental_mention` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **145** | Exact `145 / 145` closure (`114` `flags` + `31` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `145 / 145` exact closure):**
- `tier1_title_abstract_keyword_table`: **`36`** (`24.8%`)
- `tier2_body_high_signal`: **`63`** (`43.4%`)
- `tier3_incidental_or_reference_only`: **`46`** (`31.7%`)

**Cumulative `broad` context (`1..75,000`):** Across all `75,000` screened broad records (`811` flagged articles, `2,958` items; `T1 = 1,229`, `T2 = 850`, `T3 = 879`; `discrepancy = 1,644`, `explanation = 431`, `parser = 876`, `unresolved = 7`; `636` articles with confirmed discrepancies), **`3 / 811` (`0.37%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`61 / 61` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`0/61` mention asthma in title or abstract), `28` `adjacent_respiratory_or_allergy`, `25` `non_asthma_broad`, `8` `incidental_mention`. **51 / 61** documents carry at least one `confirmed_numerical_or_table_error` (`23` `adjacent_respiratory_or_allergy`, `20` `non_asthma_broad`, `8` `incidental_mention`). All **145 / 145** rows are rated `affects_conclusion = no` (`119` exact `no` plus `26` qualified `no_*` labels).
- **PMC version inventory & notices (`61 / 61`):** **59 / 61** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **2 / 61** have `versions = 1|2` (`current = 2`), and their flagged cells persist unchanged in `.2.xml`: **`PMC10145209.1/.2`** (*Lancet Reg Health Eur* 2023: `1186/2387 [49.5%]` using header `n = 2394`) and **`PMC9524535.1/.2`** (`Weight t = 0.501, P = .02, CI [0.8102, 9.402]`). **1 / 61** is **RETRACTED** in PubMed/Crossref: **`PMC9208997.1`** (`RetractionIn PMID:38152767`, `doi:10.1155/2023/9873825`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC10962375.1`** (`11 / 11` confirmed, `adjacent_respiratory_or_allergy`, *Advances in Dermatology and Allergology* 2024): All `11` flagged `P-value` cells across Tables 1, 3, and 4 print impossible values `2.461..5.257` (`>1.0`) beside a separate `χ²` column (`8.458..11.683`).
- **`PMC11728014.1`** (`7 / 7` confirmed, `incidental_mention`): Spurious minus sign on upper 95% CI bounds across all `7` flagged rows; negating the upper bound restores the `β` midpoint on all `7`.
- **`PMC11492789.1`** (`6 / 6` confirmed, `incidental_mention`, *BMC Public Health* 2024): Table 3 shows `B`/`Wald`/`Exp(B)`/`CI` conflicts across all `6` rows (e.g., `Abortion`: `exp(0.845) = 2.328` vs `1.430`; `Parity`: `(B/SE)^2 = 2.636` vs `Wald = 0.375`; `Rank`: `exp(0.873) = 2.394` vs `1.591`).
- **`PMC12173263.1`** (`5 / 5` confirmed, `non_asthma_broad`): Four printed Wald `p`-values are `5×..30×` larger than recomputed `p` (`0.00019 → .006`, `0.0016 → .011`, `0.0013 → .008`, `0.00017 → .005`), and `COPD` prints `OR = 3.071` vs `exp(1.082) = 2.951`.
- **`PMC9208997.1`** (`4 / 4` confirmed `t_pairs`, **RETRACTED `PMID:38152767`**, `adjacent_respiratory_or_allergy`): All `4` baseline `t`/`p` pairs fail both `p(t)` and `M/SD` checks (`FVC 2.51±0.22` vs `2.63±0.31`: `t = 0.874, P = 0.318` vs recomputed `t = -2.054, p = 0.043`).
- **`PMC11110373.1`** (`4 / 4` confirmed, `non_asthma_broad`, *BMC Cardiovasc Disord* 2024): Table 1 marital-status percentages (`63.4%, 4.6%, 3.0%, 16.8%`) divide by total cohort `N = 303` instead of printed non-missing `n = 266`.
- **`PMC10862452.1`** (`4 / 4` confirmed, `adjacent_respiratory_or_allergy`): All `4` Table 4 rows drop the minus sign on `B` (`WBC 0.540 → 0.583`, `PCT 0.540 → 0.583`, `CRP 1.108 → 0.330`).
- **`PMC11976057.1`** (`4` confirmed + `1` benign, `adjacent_respiratory_or_allergy`, *JPIDS* 2025): Dropped decimal `06–0.84`, plus `3` `exp(b)` vs `OR` mismatches.
- **`PMC12396344.1`** (`4` confirmed, `non_asthma_broad`): `45/77 (57.1% vs 58.4%)`, `14/32 (47% vs 43.8%)`, `6/32 (20% vs 18.8%)`, and `125/340 (37.8% vs 36.8%)`.
- **Multi-version docs (`1|2`, both unchanged in `.2.xml`):** `PMC10145209.1/.2` (`1186/2387 [49.5%]` using header `n = 2394`) and `PMC9524535.1/.2` (`Weight t = 0.501, P = .02, CI [0.8102, 9.402]`).
- **Additional standout confirmed findings:** `PMC9892331.1` (`3` confirmed + `5` parser FPs: `0.86 [0.70–2.06]`, `0.79 [0.99–2.40]`, `0.79 [0.66–0.94] p = 0.508`), `PMC11787040.1` (`3` confirmed + `1` benign: dropped decimals `SE = 2593, t = 2892`, `SE = 8227`), `PMC12039296.1` (`151/545 [17.7%]` using header `N = 853`), `PMC11095920.1` (`SE = 0.2504`, 10× shift of `2.504`), `PMC9682054.1` (`70/1,471 [0.3%]` vs `4.76%`), `PMC10645407.1` (`OR = 163 [0.68–3.65]`), `PMC9898364.1` (`Asthma* 197/795 [25.3%]` vs `24.78%`), `PMC12551400.1` (`p = 1.700`), `PMC10764657.1` (`p = 1.77`), `PMC13284978.1` (`2`), `PMC12607977.1` (`2`), `PMC10812141.1` (`2`), `PMC13098588.1` (`2`), `PMC12241325.1` (`11.532 [6.390–0.813]`), and `PMC10696810.1` (`0.90 [0.78–0.15]`).
- **Parser false positives (`36`):** `PMC11705663.1` (`20`: rule shifted left reading `S.E` as `t` and `T` as `p`; actual `(T, P)` pairs match two-sided normal `p` within `0.002`), `PMC9892331.1` (`5`: ratio scale mislabeled regression coefficient), `PMC11385816.1` (`4`: standardized `β` paired with unstandardized `B` CI), `PMC10707324.1` (`3`: binary splits), `PMC11375886.1` (`3`: `F(1,135)`/`chi2(1)` mislabeled `t`), and `PMC11238696.1` (`1`: `chi2(1)`).
- **Benign (`10`):** `PMC12641951.1` (`2`: 2-step double rounding) and `8` single-item cases (`PMC11976057`, `PMC12942728`, `PMC8835613`, `PMC12774376`, `PMC10503117`, `PMC11787040`, `PMC12900687`, `PMC11933869`).
