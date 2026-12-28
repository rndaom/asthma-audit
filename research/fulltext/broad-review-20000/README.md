# Broad Full-Text Numerical Audit Review (Rows `20001..25000`: `57` Articles, `298` Items)

Check date: `2026-12-28`
Input: 1-based data rows `20001..25000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **57** unique flagged documents and **298** exact candidates (**276** `flags` + **22** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**298** rows, `BREV20000-001`..`BREV20000-298`, exact **25** columns matching `review-2500`–`broad-review-15000`; `57/57` S3 OA `.1` XMLs `sha256_verified = true`; exact `298/298` closure; zero patient-identifying data).

## 1. Verdict Summary (`298` Items across `57` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **244** | `190` `adjacent_respiratory_or_allergy`, `52` `non_asthma_broad`, `2` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **45** | `33` `adjacent_respiratory_or_allergy`, `11` `non_asthma_broad`, `1` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **9** | `6` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad`, `1` `incidental_mention` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **298** | Exact `298 / 298` closure (`276` `flags` + `22` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `298 / 298` exact closure):**
- `tier1_title_abstract_keyword_table`: **`83`** (`27.9%`)
- `tier2_body_high_signal`: **`191`** (`64.1%`)
- `tier3_incidental_or_reference_only`: **`24`** (`8.1%`)

**Cumulative `broad` context (`1..25,000`):** Across `25,000` screened broad records (`252` flagged articles, `1,058` items; `T1 = 527`, `T2 = 415`, `T3 = 116`), **`3 / 252` (`1.2%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`57 / 57` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`PMC11328856.1`, `PMC11334246.1`, and `PMC13483684.1` all have `0` abstract asthma mentions and remain `adjacent_respiratory_or_allergy`), `32` `adjacent_respiratory_or_allergy`, `23` `non_asthma_broad`, `2` `incidental_mention`. **48 / 57** documents carry at least one `confirmed_numerical_or_table_error`. `affects_conclusion` is `yes` (`14`: `8` in `PMC13265645.1`, `4` in `PMC13037103.1`, `1` in `PMC12276770.1`, `1` in `PMC13483684.1`), `yes_subgroup_claim` (`1` in `PMC12276770.1`), and `no` or qualified `no_*` (`283`).
- **PMC version inventory (`57 / 57`):** **`PMC12170923`** (`1|2`, listed in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv)) was checked against `PMC12170923.2.xml`; Table 4 `65–74 years` prints `0.26 (0.39 to 0.48), P < 0.001` unchanged in v2. All other **56 / 57** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from `current.csv`. *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices (`1 / 57`):** **`PMC12934414.1`** (*Ann Intensive Care* 2026, `BREV20000-228`) has linked `ErratumIn PMID:42471931` ([`PMC13380067`](https://pmc.ncbi.nlm.nih.gov/articles/PMC13380067/)), which corrects country/acknowledgement text only and leaves Table 2 `NIV failure 155/307 (18.1%)` unchanged (`155/856 = 18.1%`; `155/307 = 50.5%`). **0 / 56** others carry notices.

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations distinguish reporting discrepancies from study conclusions and remain conditional where raw data or software output are absent:

- **`PMC13265645.1`** (`135 / 135` confirmed, `8` `affects_conclusion = yes`, `adjacent_respiratory_or_allergy`, *Eur J Obstet Gynecol Reprod Biol X* 2026, OSA in obese pregnancy):
  - **Table 2 (`121` confirmed):** widespread `exp(B) != OR` (`55`), `B/SE` vs Wald (`51`), Wald `p` conflicts (`14`, `6` crossing `0.05`), and `ci_outside` (`1`).
  - **Table 4 (`14` confirmed, `8` `affects_conclusion = yes`):** all `8/8` predictors disagree between `exp(B)` and printed `OR` (e.g., `Supine`: `exp(1.426) = 4.162` vs `1.044 [0.508–1.142]`, `P = 0.034`; `Size of tongue`: `6.271` vs `2.883`; `Berlin High`: `3.040` vs `1.534`; `ESS`: `9.602` vs `4.105`) and `4` Wald `p`-values cross `0.05` (`Age`: `0.019` vs `0.062`; `Smoking`: `0.024` vs `0.083`; `Uterine height`: `0.010` vs `0.097`; `Berlin High`: `0.077` vs `0.028`). These conflicts are not explained by a simple standardized/unstandardized scale shift alone without source output.
- **`PMC13037103.1`** (`11` confirmed, `4` `affects_conclusion = yes`, `non_asthma_broad`, *BMC Pediatr* 2026): Table 4 (`n = 214`) prints `P = 0.008`–`0.024` on predictors whose printed `t`-values (`-1.754`, `1.402`, `1.156`, `-1.774`) yield two-sided `p = 0.078`–`0.249` (`df = 208`), conflicting with the stated conclusions.
- **`PMC12276770.1`** (`3` confirmed, `1` `yes`, `1` `yes_subgroup_claim`, `non_asthma_broad`, *Cureus* 2025): Table 5 smoking comparisons print `PSS` `t = -0.177, P = 0.006` (vs `p = 0.860`, CI `[-0.895, 0.747]`) and `FSS` `t = 1.590, P = 0.001` (vs `p = 0.112`, CI `[-0.209, 1.985]`).
- **`PMC13483684.1`** (`BREV20000-085`, `affects_conclusion = yes`, `adjacent_respiratory_or_allergy`, *BMC Pulm Med* 2026): `Baseline symptom score` prints `B = 0.242, SE = 0.147, W = 2.705, P = 0.020, OR = 1.274 [1.031–1.572]`. Printed `W = 2.705` yields `p = 0.100`, whereas the printed CI implies `SE(B) = 0.108` (`p ≈ 0.025`); source model output is needed to identify which column is discordant.
- **Additional standout confirmed findings:** `PMC12934414.1` (`155/307 [18.1%]`, corrigendum `PMC13380067` text-only), `PMC12170923.1/.2` (`0.26 [0.39 to 0.48]` unchanged in v2), `PMC12905564.1` (`6`: log-odds `B` CIs printed beside `OR`), `PMC13818376.1` (`9` `t_pairs`), `PMC11745778.1` (`6`: `0.95 [0.80–0.10]` + `5` `ci_outside`), `PMC11809754.1` (`5` p-values `2.020`–`6.582`), `PMC11238786.1` (`4`: CIs exclude `1.0` yet `P = 0.415`–`0.642`), `PMC13180934.1` (`4`: `CitH3`, `TSLP`), `PMC13443367.1` (`3`: `LDH 1.109` vs `1.009`, `CRP .79` vs `0.079`), `PMC9988751.1` (`3`: dividing by `23` instead of `22`), `PMC12985481.1` (`3`: `3/30` printed `3%`), and `PMC11328856.1` (`B = 4.41` vs `OR = 62.781`).
- **Parser false positives (`45`):** Led by **`PMC11334246.1`** (`33` Tables 4–5: parser paired `B` with `OR` 95% CI; `33/33` `exp(B)` match `OR`), **`PMC13765119.1`** (`7` standardized `Beta*` vs `B` CI), `PMC12328010.1` (`2`), `PMC13006711.1` (`2`), and `PMC13343688.1` (`1`).
- **Benign (`9`):** `PMC13483684.1` (`2`), `PMC11604684.1` (`1`), `PMC13068010.1` (`1`), `PMC13082798.1` (`1`), `PMC13154856.1` (`1`), `PMC13172980.1` (`1`), `PMC13181647.1` (`1`), and `PMC13870942.1` (`1`).
