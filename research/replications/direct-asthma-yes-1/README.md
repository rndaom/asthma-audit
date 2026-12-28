# Follow-Up Verification: `PMC7651839.1`, `PMC8893278.1`, `PMC8763256.1`, and `PMC12183960.1`

This folder documents bounded, read-only follow-up checks on four direct-asthma articles flagged in full-text adjudications (`2026-12-28`): [review-20000](../../fulltext/review-20000/adjudications.csv), [review-17500](../../fulltext/review-17500/adjudications.csv), and [review-5000](../../fulltext/review-5000/adjudications.csv). Findings record observed numerical and reporting discrepancies only, without inferring intent.

## Files

- [check_direct_asthma_yes_1.py](check_direct_asthma_yes_1.py): standalone Python 3 standard-library script with embedded source values (no `scratch/` or `.local/` runtime dependency) that reproduces all three CSVs deterministically. Accepts `--out DIR`.
- [table_checks.csv](table_checks.csv): 34 checks across main XML tables, prose, and `PMC12183960.1/Table_1.xlsx` (11 columns).
- [alternative_explanations.csv](alternative_explanations.csv): 12 quantitative hypothesis checks comparing candidate explanations (10 columns).
- [notices_and_citations.csv](notices_and_citations.csv): 4 target notice summaries, 4 *ERJ* `CommentIn` records, 1 related preprint record, and 139 PubMed-indexed citing articles (17 columns).

Reproduce in any isolated directory:

```bash
python3 -B check_direct_asthma_yes_1.py --out /path/to/out
```

## Verified XML Digests, Versions, and Public Supplements

All four `.1.xml` files were reused from local caches with exact SHA-256 matches against [files.csv](../../fulltext/direct/files.csv), and all four are sole `v1` in [versions.csv](../../discovery/pmc/versions.csv):

| PMCID | Version | PMID | DOI | `.1.xml` SHA-256 | Public supplements checked |
| --- | --- | --- | --- | --- | --- |
| `PMC7651839` | `1` | `33154029` | `10.1183/13993003.03142-2020` | `8b4d34efba97839e692a0e10878865feddf875a0902bcdb1e60ea849af656da4` | `ERJ-03142-2020.SUPPLEMENT.pdf` (search-terms list only) |
| `PMC8893278` | `1` | `35252385` | `10.3389/fcvm.2022.797623` | `3032fe3d67c60c9165b10a183c6dd020303f0116ba0ac8ecfe07350e60d46a05` | `Table_1.DOCX` (ICD-9 code list only) |
| `PMC8763256` | `1` | `35046669` | `10.2147/JAA.S345427` | `135670151c04e49deb880994b4a5012be4ec4a3553bb863a9e3f77dd98ae83a7` | none listed in `objects.csv` |
| `PMC12183960` | `1` | `40552234` | `10.3389/fpubh.2025.1615521` | `d98b29f2a485b4caf2d133e4986fd409adc3102c2b9bf2d5dfec2a389d67b39c` | `Table_1.xlsx` (140-row panel; `n = 138` complete, `R140–R141` `N/A`) |

## Summary of Findings

### 1. `PMC7651839.1` (*Eur Respir J* 2021, `PMID:33154029`)

- **`TABLE 4`, `Mortality` (`r4c4`):** Prints `2.29 (4.35–6.66)`. Results prose reports the exact intended estimate and 95% CI: **`OR 4.35 (2.84–6.66)`**. The table duplicates `2.29%` from column 2 into the OR slot, places `4.35` into the lower-CI slot, and drops `2.84`. Geometric center check confirms `sqrt(2.84 × 6.66) = 4.349` (vs `5.382` for `4.35–6.66`), and crude 2×2 OR from `23/1,006` (`2.29%`) vs `379/70,176` (`0.54%`) is `4.31 (2.82–6.59)`.
- **Additional main-table and prose findings:**
  - `TABLE 4` vs Results (`Age` of deceased): `TABLE 4` prints `78 ± 17` (with COVID-19) vs `76 ± 17` (without COVID-19), while Results prose prints `76 ± 12` vs `78 ± 17` (swapped means and `SD = 12` vs `17`).
  - `TABLE 1` (`Eczema`): prints `1%` vs `7%`, `OR = 0.50 (0.40–0.76)`. Crude OR from rounded `1%` vs `7%` is `0.13`, whereas all other six `TABLE 1` ORs (`2.02, 1.72, 1.72, 1.35, 0.42, 1.25`) match their rounded percentages to `±0.01`. `OR = 0.50` corresponds to `~37/1,006` (`~3.7%`, rounding to `4%`).
  - `TABLE 1` prints `00.02` for `Tobacco use` p-value.
  - `TABLE 1` vs `TABLE 2` (same `n = 1,006` Asthma+COVID-19 group): `Tobacco use` (`11%` vs `7%`), `Dyslipidaemia` (`26%` vs `27%`), `Diabetes mellitus` (`16%` vs `15%`).
  - `TABLE 3` prints `Asthma + ≤1 ICS` and `Asthma + ≤1 biologic` where text describes `≥1`.
- **Impact on conclusions:** Main qualitative conclusions (higher in-hospital mortality in COVID-19 asthma patients, driven by older age and comorbidities) match the prose `OR = 4.35 (2.84–6.66)`; only readers extracting from `TABLE 4` directly encounter the shifted `2.29 (4.35–6.66)` entry.

### 2. `PMC8893278.1` (*Front Cardiovasc Med* 2022, `PMID:35252385`)

- **`Table 5`, `LABA >2,300 DDD` (`r6c9`):** Prints `aHR = 11.4 (0.45–10.5)`. Point estimate `11.4` exceeds the upper 95% CI bound `10.5` (`geom = 2.174`, `|ln| = 3.314`, crude IR ratio `1.83`, crude HR `1.84 [0.73–4.64]`). Results prose and `Table 6` both classify `LABA >2,300 DDD` as **not associated** with heart disease or stroke, consistent with the printed CI spanning `1.0` (`Wald P = 0.3339` at `geom = 2.174`).
- **Additional main-table and prose findings:**
  - `Table 5`, `SAMA ≤1.5 DDD` vs `1.6–5 DDD`: the `0`-event / `0`-PY row (`≤1.5`, crude `–`) prints `aHR = 2.18 (1.17–4.09)***`, while the adjacent `52`-event row (`1.6–5`) prints `aHR = –` (one-row upward shift).
  - `Table 5`, `OSs Non-use` (`r28c9`): prints `2.77 (1.44–2.97)***` (geometric CI center `2.068`, `|ln| = 0.584`).
  - `Table 5`, `LABA 416–2,300 DDD`: punctuation typo `18.7 (1.29,.272.7)*` (prose writes `1.29–272.7`).
  - `Table 5`, `LAMA 31–210 DDD`: prints `2.97 (1.36, 6.51)` without a significance mark despite lower bound `> 1.0` (`Wald P = 0.006`); prose classifies LAMA as non-significant at any dose.
  - `Table 1`, `PS-matching Non-BCAS` (`n = 1,118`): `Female 569 (60.9%)`, `Male 549 (49.1%)` (sum `110.0%`; `569/1,118 = 50.89%`). Original `Non-BCAS` age prints `34.35 (49.6)` (`BCAS`: `54.92 (32.3)`), unusually wide SDs.
  - `Table 4`, `Alprazolam Recent use (30–90 d)`: `777.8 (1.34–451590.0)*` (`2` vs `4` events, quasi-complete separation).
  - Results prose vs `Table 3` (`LABAs`): prose quotes `2.36 (1.25–4.33)`, `Table 3` prints `2.36 (1.25–4.43)*` (log-symmetric around `2.36`).
- **Impact on conclusions:** The prose conclusion that `LABA >2,300 DDD` is non-significant aligns with the CI `(0.45–10.5)`, not `aHR = 11.4`, but multiple `Table 5` cells (`LABA >2,300`, `SAMA ≤1.5`, `LAMA 31–210`, `OSs Non-use`) require original Cox output before quantitative reuse.

### 3. `PMC8763256.1` (*J Asthma Allergy* 2022, `PMID:35046669`)

- **`Table 8` (all 5 rows fail internal consistency between OR, 95% CI, and/or P-value):**
  - `Duration of asthma`: `1.62 (1.02–2.58), P = 0.01` (`geom = 1.622`, symmetric; `Wald P = 0.0416`).
  - `Duration of misdiagnosis`: **`0.43 (0.65–3.42), P = 0.01`** (`0.43 < 0.65`; `1/0.43 = 2.326` does not match `geom = 1.491`; `Wald P` at `1.491` is `0.3457`).
  - `Mucus plugs`: `2.20 (0.31–15.65), P = 0.04` (`geom = 2.203`, symmetric, yet CI spans `1.0` widely; `Wald P = 0.4306`).
  - `FEV1%`: `0.52 (0.21–3.04), P = 0.03` (`geom = 0.799`; CI spans `1.0` widely; `Wald P = 0.3375` at `0.52`, `0.7421` at `0.799`).
  - `FEV1/FVC`: **`1.85 (1.87–65.87), P = 0.04`** (`1.85 < 1.87`; `geom = 11.099`, `6×` gap from `1.85`).
- **Additional main-table and prose findings:**
  - `Table 1` vs `Table 3` (`Coexisting Asthma`): `Table 1` prints `180 (77.61%)` (`Table 5` uses `180 + 13 = 193` with `39` unknown), while `Table 3` sums to `126 + 93 = 219 (94.4%)`.
  - `Table 1` (`Smoking`, `n = 232`): prints `53 (23.27%)` (`53/232 = 22.84%`; `54/232 = 23.28%`).
  - `Table 2` vs Results (`Pneumonia` misdiagnosis): `Table 2` prints `36 (27.27%)`, prose writes `34 (25.76%)`.
  - `Table 1` vs `Table 3` (`Total eosinophil count`): `Table 1` prints `0.63 ± 0.12`, below both `Table 3` subgroup means (`0.89 ± 0.23`, `n = 132`; `1.34 ± 0.21`, `n = 100`; pooled `1.084`).
  - `Table 4` (`ABPA-CB Sp-IgE Grade 1–2`, `n = 174`): prints `29 (26.7%)` (`29/174 = 16.67%`; column sum `110.1%`).
  - `Table 7` (`Mucus plugs` duplicated in same table): row 4 prints `33 (44.00%)` vs `20 (25.31%)` (`sum = 53`), while row 10 (`HRCT findings`) prints `37 (49.33%)` vs `19 (24.05%)` (`sum = 56`).
- **Impact on conclusions:** Because all five rows of `Table 8` fail internal consistency and raw regression output is unavailable, the reported multivariable predictors of acute ABPA exacerbation (especially duration of misdiagnosis, mucus plugs, `FEV1%`, and `FEV1/FVC`) cannot be independently relied upon from the published table.

### 4. `PMC12183960.1` (*Front Public Health* 2025, `PMID:40552234`)

- **`Table 5`, `LN(Gini)` (`r2c2`):** Prints `1.675`, `95% CI [−0.84; −0.46]`, `SE = 0.32`, `P < 0.001`. The printed 95% CI is an exact verbatim copy of **`Table 4` row 1 (`LN(GRP per capita)`: `−0.65`, `95% CI [−0.84; −0.46]`)**.
- **Direct OLS refit on `PMC12183960.1/Table_1.xlsx` (`n = 138` complete rows; `R140–R141`, South Kazakhstan `2018–2019`, are `N/A`):**
  - Log-log OLS reproduces `Table 5` `LN(Gini)` identically to 3 decimals: **`b = 1.675, SE = 0.319, t = 5.25, P = 6.05e-07, 95% CI [1.04; 2.31]`** (`t_0.975(128) = 1.9787`). `LN(Housing)` (`4.227, SE = 0.673`), `LN(PedDens)` (`−0.756, SE = 0.240`), and `LN(GRP)` (`−0.241, SE = 0.124`) also match `Table 5` to 3 decimals.
- **Additional finding (`Table 4`, `LN(Gini)`, nervous system diseases):** Prints `0.12`, `95% CI [−0.36; 0.61]`, `SE = 0.25`, **`P < 0.001`**. The CI crosses `0` widely (`z = 0.12/0.25 = 0.48`, `P = 0.6312`; direct `n = 138` OLS gives `b = 0.153, SE = 0.249, t = 0.61, P = 0.5406`). The printed `P < 0.001` matches row 1 `LN(GRP per capita)` directly above.
- **Impact on conclusions:** For `Table 5` (asthma), the substantive conclusion (`+1.68%` per `1%` increase in Gini, `p < 0.001`) is **confirmed** by the raw panel data in `Table_1.xlsx`; only the printed 95% CI was copy-pasted from `Table 4` row 1. For `Table 4` (nervous system diseases), `LN(Gini)` is not statistically significant (`P = 0.54–0.63`), contradicting the printed `P < 0.001`.

## Public Notices and Downstream Citations (`2026-12-28`)

No retractions, errata, or expressions of concern were listed in PubMed, CrossRef, or OpenAlex (`is_retracted = False`) for any of the four articles on `2026-12-28`.

| Target | Citation counts (`PM / CR / OA`) | PubMed citing XMLs (`HTTP 200` on S3) | Limits | Flagged errors repeated in checked XMLs |
| --- | --- | --- | --- | --- |
| `PMC7651839` | `115 / 167 / 255` | `6 / 115` + `4 / 4` *ERJ* `CommentIn` | `2` no PMCID, `107` beyond prioritized cap (`115/115` abstracts scanned) | `0 / 10` (`PMC7778875` editorial notes eczema/mortality qualitatively; none quotes `2.29 [4.35–6.66]`) |
| `PMC8893278` | `1 / 2 / 3` | `1 / 1` | none | `0 / 1` |
| `PMC8763256` | `22 / 31 / 38` | `21 / 22` | `1` no PMCID (`22/22` abstracts scanned) | `0 / 21` |
| `PMC12183960` | `1 / 2 / 5` | `1 / 1` | none | `0 / 1` |

`PMC7651839` has a CrossRef `has-preprint` link to `10.1101/2020.07.24.20161596` (medRxiv; metadata only, full preprint not fetched). All records are in [notices_and_citations.csv](notices_and_citations.csv).

## Limits

- For `PMC7651839`, sequential PMC S3 XML fetching was prioritized to the `4` *ERJ* `CommentIn` letters and the `6` PubMed-citing articles whose abstracts matched numeric keywords; the remaining `107` citing articles were checked via PubMed abstracts only.
- CrossRef and OpenAlex report higher total citation counts than PubMed `elink`; non-PubMed citing records were not fetched.
- Individual-level data were unavailable for `PMC7651839`, `PMC8893278`, and `PMC8763256`, so exact adjusted regression outputs (e.g., `PMC8893278` `Table 5` Cox HRs, `PMC8763256` `Table 8` logistic ORs/CIs/P-values, `PMC7651839` `TABLE 1` `Eczema` counts) could not be recomputed.
- `PMC7651839` preprint `10.1101/2020.07.24.20161596` was recorded from CrossRef metadata only.
- This review covers only the four named articles and their linked public files; it makes no claim regarding unexamined figures, other supplements, or other records in the source corpus.
