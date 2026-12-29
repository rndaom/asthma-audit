# Broad Full-Text Numerical Audit Review (Rows `60001..65000`: `58` Articles, `165` Items)

Check date: `2026-12-28`
Input: 1-based data rows `60001..65000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **58** unique flagged documents and **165** exact candidates (**156** `flags` + **9** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**165** rows, `BREV60000-001`..`BREV60000-165`, exact **25** columns matching `review-2500`–`broad-review-55000`; `58/58` S3 OA `.1` XMLs `sha256_verified = true`; exact `165/165` closure; zero patient-identifying data).

## 1. Verdict Summary (`165` Items across `58` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **116** | `71` `non_asthma_broad`, `39` `adjacent_respiratory_or_allergy`, `6` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **27** | `22` `adjacent_respiratory_or_allergy`, `4` `incidental_mention`, `1` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **22** | `12` `non_asthma_broad`, `8` `incidental_mention`, `2` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **165** | Exact `165 / 165` closure (`156` `flags` + `9` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `165 / 165` exact closure):**
- `tier1_title_abstract_keyword_table`: **`70`** (`42.4%`)
- `tier2_body_high_signal`: **`18`** (`10.9%`)
- `tier3_incidental_or_reference_only`: **`77`** (`46.7%`)

**Cumulative `broad` context (`1..65,000`):** Across all `65,000` screened broad records (`684` flagged articles, `2,592` items; `T1 = 1,113`, `T2 = 730`, `T3 = 749`; `discrepancy = 1,414`, `explanation = 392`, `parser = 779`, `unresolved = 7`; `534` articles with confirmed discrepancies), **`3 / 684` (`0.44%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`58 / 58` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`PMC10803833.1` uses 40 patients with asthma pathology as a control group in an eating-disorders study and stays `adjacent_respiratory_or_allergy`), `25` `adjacent_respiratory_or_allergy`, `24` `non_asthma_broad`, `9` `incidental_mention`. **49 / 58** documents carry at least one `confirmed_numerical_or_table_error` (`24` `adjacent_respiratory_or_allergy`, `20` `non_asthma_broad`, `5` `incidental_mention`). All **165 / 165** rows are rated `affects_conclusion = no` (`138` exact `no` plus `27` qualified `no_*` labels: `no_external_denominator_offset = 8`, `no_secondary_covariate_row = 7`, `no_covariate_row = 3`, `no_descriptive_table_2_only = 2`, and `7` single-item labels).
- **PMC version inventory & notices (`58 / 58`):** All **58 / 58** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **0 / 58** carry an erratum, expression of concern, or retraction in PubMed/Crossref records (`PMC10803833.1` has no DOI in XML).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC11676594.1`** (`26 / 26` confirmed, `non_asthma_broad`, *Life* 2024): Systemic denominator offsets across Tables 2–3 — `14` cells in Table 3 rows 4–8 divide by `n - 1` (`47`, `46`, `21`) rather than printed `48`, `47`, `22`; `11` cells in rows 13–16 divide by full group totals (`141`, `108`, `43`) instead of subset denominators (`14`, `18`, `16`); and Table 2 row 13 prints `3/95 (3.12%)` matching `3/96 = 3.125%`.
- **`PMC12755641.1`** (`9` confirmed, `non_asthma_broad`): Multiple Table 1–3 `n/N` vs `%` mismatches including `Male sex 86/144 (45.8%)` vs `59.7%`, `8/63 (8.7%)` vs `12.7%`, `2/17 (9.7%)` vs `11.8%`, `6/63 (7.7%)` vs `9.5%`, and `55/63 (85.7%)` vs `87.3%`.
- **`PMC11161707.1`** (`8` confirmed, `adjacent_respiratory_or_allergy`, *JMIR Public Health Surveill* 2024): All `8` flagged Table 3 national influenza vaccination percentages lie `0.38..0.66 pp` below printed `n/N`.
- **`PMC11793801.1`** (`7` confirmed, `non_asthma_broad`, *Anatol J Cardiol* 2025): Table 3 AMI logistic regression carries widespread `OR`/`CI`/`p` contradictions (`Age 0.023 [0.290–0.055]`, `Smoking 2.942 [0.065–3.391] p = .009`, `Diabetes 0.511 [1.732–2.174]`, `Dyslipidemia 0.501 [1.291–2.386]`, `Total cholesterol 0.254 [0.492–0.830]`, `CD 0.113 [0.019–0.681] p = .234`, `GPx 0.035 [0.015–0.068] p = .121`); the headline `Conclusion` focuses on `THBD −33G>A`, `albumin` (`2.352 [1.601–3.736] p = .002`), and `fibrinogen` (`1.323 [1.152–2.137] p = .046`), which remain internally consistent.
- **`PMC13479811.1`** (`7` confirmed + `1` benign, `non_asthma_broad`, *BMC Cardiovasc Disord* 2026): Table 4 `Haemoglobin` (`B/SE = 1.833` vs `t = 0.159`), Table 5 `Statin use` (pastes `p = 0.554` into `t`), `Antiplatelet use` (drops minus on `t = 0.844`), and `DM` (`B/SE = -1.671` vs `t = -1.329`).
- **`PMC9872545.1`** (`2` confirmed, `no_covariate_row`, `non_asthma_broad`): `Asthma` covariate row in Table 5 prints `B = -10.130`, an extra-digit typo for `-1.130` (`exp(-1.130) = 0.3230` matches `Exp(B) = 0.323`, `(-1.130/0.697)^2 = 2.628` matches `Wald = 2.629`, `p = 0.105`).
- **`PMC11320210.1`** (`5` confirmed, `adjacent_respiratory_or_allergy`): All `5` Table 3 rows drop the minus sign on the upper 95% CI bound (e.g., `-0.003 [-0.004 to 0.002]`, `-0.070 [-0.115 to 0.025]`).
- **`PMC12209217.1`** (`5` confirmed, `non_asthma_broad`): Table 3–4 rows show `B` disagreeing with `OR` and CI geometric mean (e.g., `0.540` vs `OR = 1.271`; `-0.447` vs `0.693 [0.257, 1.588]`).
- **Additional standout confirmed findings:** `PMC12350753.1` (`B = 2.436, SE = 0.962, Wald = 6.412, CI 1.734–75.340` printed `P = 0.11` vs `p = 0.0113`), `PMC13261080.1` (`2`: sign-flipped CIs `3.61 [-4.60 to -2.26]`, `-0.06 [-0.00831 to 0.127]`), `PMC12005463.1` (`2`: `1.17 [0.24–0.71] p = .60`; `0.42 [0.65–2.12] p = .001`), `PMC11488220.1` (`p = -0.75` copied from `t = B/SE`), `PMC10803833.1` (`p = 022`, no DOI), `PMC11122882.1` (`1/1 [2.70%]` typo for `1/37`), `PMC10429070.1` (`20/33 [39%]` matching complement `13/33`), `PMC9897746.1` (`SE = 0.12`, 10× shift of `0.0126`), `PMC11666781.1` (`2` confirmed + `2` benign: `110/235 [46.4%]`, `114/197 [48%]`, adjacent cell `114/237 [48.1.1%]`), `PMC12198070.1` (`2`), `PMC12835438.1` (`2`), `PMC11905546.1` (`8/1251 [1.4%]`), `PMC9891050.1` (`17/17 [94.4%]`), `PMC11099097.1` (`0.952 [0.543–0.671]`), `PMC12196532.1`, `PMC10733115.1`, `PMC12661254.1`, `PMC9113672.1`, `PMC11545396.1` (`t = 1.32, p = 0.109` vs `0.187`), `PMC12058840.1`, `PMC12703315.1`, `PMC13179762.1`, and `PMC11669309.1`.
- **Parser false positives (`27`):** `PMC12450981.1` (`22`: Table 2 column `"P"` denotes precipitation correlation `r`), `PMC12418644.1` (`3`: shifted `F`-value), `PMC12659611.1` (`1`: `chi2(1)` in shared `t` column), and `PMC11761108.1` (`1`: stacked subtable misalignment).
- **Benign (`22`):** `PMC12987703.1` (`5`: 2-step double rounding), `PMC11381719.1` (`4`: compensating rounding), `PMC11620447.1` (`3`), `PMC13191928.1` (`2`: omitted `<`), `PMC12332428.1` (`2`: 1-sided paired `t`), `PMC11666781.1` (`2`), and `4` single-item cases.
