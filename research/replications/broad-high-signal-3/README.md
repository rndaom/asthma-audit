# Replication check: broad-high-signal-3

Independent verification of five sole-`v1` PMC Open Access `.1.xml` articles from `research/fulltext/broad/files.csv` that carried high-signal regression, decimal-shift, column-mapping, or confidence-interval flags in earlier screening passes. All five have zero overlap with `research/abstracts/` or `research/datasets/`, and are listed as sole `v1` records in `research/discovery/pmc/versions.csv` (absent from `research/discovery/pmc/current.csv`). Checks report arithmetic, internal consistency, notices, and citing-article text without inferring intent.

## Targets and SHA-256 checksums

| Target | PMID | DOI | Journal (Year) | Bytes | SHA-256 (`broad/files.csv`) | Prior batch |
|---|---|---|---|---:|---|---|
| `PMC13433181.1` | `42553073` | `10.3389/fcvm.2026.1884303` | *Front Cardiovasc Med* (2026) | 179,641 | `8dee6961c25b70af7833403c421d00e3e0652e3e24f91268e84ef09902277151` | `broad-review-55000` |
| `PMC12323848.1` | `40767661` | `10.1590/1807-3107bor-2025.vol39.078` | *Braz Oral Res* (2025) | 151,569 | `2631342d4eb1c3e27d5d9e5f48561eb0ed46ac43a87bc890397315ddeea8fb80` | `broad-review-35000` |
| `PMC12384857.1` | `40859527` | `10.1097/MD.0000000000043765` | *Medicine* (2025) | 81,761 | `fdcabc68f29590ca416f7bdcbf1429f1d39c85ad08bbbaebb9c4c45fa9b4a6bf` | `broad-review-35000` |
| `PMC11869749.1` | `40022256` | `10.1186/s13102-025-01082-w` | *BMC Sports Sci Med Rehabil* (2025) | 184,047 | `3a5726e74f4699052087bfcda680b70794c58e401543b9b6f11052590b7c65eb` | `broad-review-55000` |
| `PMC10926337.1` | `38476546` | `10.4103/ija.ija_620_23` | *Indian J Anaesth* (2024) | 88,087 | `e58bf849bd556c12c2438096efd97029bfba8e3f1342d44af683658de791b9f5` | `broad-review-55000` |

## Key findings

Row locators in [table_checks.csv](table_checks.csv) use zero-based XML `<tr>` indices (`tr0` is the first header row).

1. **`PMC13433181.1` (*Front Cardiovasc Med* 2026, `9/9` confirmed incl. `1 yes` in `broad-review-55000`):**
   - **Table 4 Coronary stenosis (`tr5`):** `B = 0.816`, `SE = 0.643`, `Wald = 1.613`, `OR = 0.442 (0.125–1.558)`, printed `P = 0.024`. Both `Wald = 1.613` (`P = 0.20407`) and `(B/SE)² = 1.610` (`P = 0.20442`) cross `0.05` and the 95% CI includes `1.0`. `B` is also missing a minus sign relative to `exp(−0.816) = 0.442`.
   - **Other 8 confirmed Table 3/4 errors:** Table 3 Smoking prints `SE = 0336` (missing decimal; `P = 0.005` vs `Wald P = 0.01503`), Table 3 Coronary stenosis misses a minus sign (`exp(−1.530) = 0.217`), Table 3 and Table 4 MAS disagree with `exp(B)` (`15.235` vs `16.039`; `5.569` vs `6.417`), Table 4 PB prints `9.967` vs `exp(2.994) = 19.965`, and Table 3/4 CACS `P` values disagree with printed `Wald` (`0.005` vs `0.00012`; `0.025` vs `0.01077`).
   - **Additional cross-cohort duplication:** Table 6 (external validation, `n = 91` vs `n = 197`) copies Table 1's derivation rows (`n = 46` vs `n = 234`) verbatim for Age (`58.93 ± 7.20` vs `56.32 ± 6.41`, `t = 2.29`, `P = 0.026`; pooled `t` at `91/197` is `3.088`), BMI (`24.87 ± 3.09` vs `23.98 ± 2.90`), and Height (`168.70 ± 5.32` vs `170.24 ± 6.37`). Supplemental Table S1 (`Table1.docx`, zero macros) confirms distinct external-cohort means (`Age 57.14 ± 6.89`, `BMI 24.26 ± 3.01`, `Height 169.08 ± 6.11`) vs derivation weighted means (`56.75`, `24.13`, `169.95`).
   - **Additional Tables 2, 5, 7 checks:** Table 2 Plaque length pooled `t = 8.557` vs printed `19.557`; Table 5 MAS `AUC = 0.689` lies below its printed 95% CI (`0.750–0.892`); Table 7 prints external ROC `SE = 6.484` (Stenosis, `Youden = 0.729` vs `0.653`) and `SE = 395.765` (Plaque length).

2. **`PMC12323848.1` (*Braz Oral Res* 2025, `47/47` confirmed in `broad-review-35000`):**
   - All `47` confirmed errors across Tables 3–6 are consistent with systematic `10×` or `100×` decimal-place shifts:
     - **Table 3 (`7` predictors):** `OR` shifted `10×` (e.g., Sex `14.149` vs `exp(0.347) = 1.4148`; Dep/Anx `18.550` vs `1.8552`) and lower CI bounds shifted `100×` (`100.497–1.992` vs `1.005–1.992`). The Abstract prints unshifted `OR = 1.855 (1.267–2.717)`, `1.729 (1.189–2.516)`, and `1.630 (1.123–2.367)`.
     - **Table 4 (`7` rows):** `Z` and lower CI bounds shifted `10×` (e.g., Sex `Z = 21.432` vs `0.402/0.188 = 2.138`; `CI 10.350–2.161`).
     - **Table 5 (`5` predictors):** `OR` and both CI bounds shifted `10×` (e.g., Sex `16.643 [10.361–26.734]`).
     - **Table 6 (`7` rows):** Intercept `B` (`−27.127`), Malaise `B` (`12.494`), all `6` `OR`s, and all `6` lower CI bounds shifted `10×`.
   - **Table 2:** Bleeding gum prints `24 (3.9%)` vs exact `24/846 = 2.84%`; Burning sensation CI (`3.19–5.97`) duplicates Salivary gland disorder right above it.

3. **`PMC12384857.1` (*Medicine* 2025, `23/23` confirmed in `broad-review-35000`):**
   - **All `35/35` rows of Table 2** copy the upper 95% CI bound verbatim into the `P value` column (`23` rows exceed `1.0`, flagged previously; `12` rows are `≤ 1.0`, including `NP` triglycerides/phosphoglycerides IVW `.9685` vs Abstract `P = .0091`).
   - Results prose preserves valid `P` values (`3-hydroxybutyrate P = .0056`, `histidine P = .0034`, `VLDL TC/TL P = .0461`, `NP TG/PG P = .0091`). Supplementary file `medi-104-e43765-s001.pdf` (`489,172` B) contains leave-one-out plots only.

4. **`PMC11869749.1` (*BMC Sports Sci Med Rehabil* 2025, `29/29` confirmed in `broad-review-55000`):**
   - **Table 2 (`26` flags: `25 ci_outside`, `1 ci_reversed`) and Table 3 (`3` flags: `2 ci_outside`, `1 ci_reversed`):** Dash-fusion removes minus signs from negative upper bounds (e.g., 6-MWT CG `MD = 8.67`, printed `−14.65–2.68`), while several cells cannot be explained by dash-fusion alone: `QF R IMT` duplicates `CG`'s CI verbatim (`−7.34–0.25`) for `MD = 13.70`; `HG R F-IMT` prints `−5.32 (−7.62–7.62)`; `SF-36 PH IMT` prints `−2.70 (−2.08–7.49)`; and `IPAQ total CG` reverses its CI (`257.09–35.93`).
   - Raw pre/post `TUG` differences (`CG = 0.36`, `IMT = 3.50`, `F-IMT = 1.91`) and `IPAQ vigorous IMT` (`0.00 -> 0.00`, `MD = −75.73`, `P = 0.341`) differ from printed MDs; table footnotes cite ANCOVA, so covariate adjustment may contribute.

5. **`PMC10926337.1` (*Indian J Anaesth* 2024, `18/18` confirmed in `broad-review-55000`):**
   - **Primary outcome contradiction (Table 3 `tr1`–`tr2`):** Successful extubation (`16/30` vs `24/30`, printed `P = 0.044`) and Incidence of reintubation (`14/30` vs `6/30`, printed `P = 0.305`) are exact complements; standard tests give `χ² = 4.800 (P = 0.0285)`, Yates `3.675 (P = 0.0552)`, and two-sided Fisher exact `P = 0.0539`.
   - **Time of reintubation, duplicate rows, and prose direction:** Table 3 duplicates `5 | 4 | 0.336` across both reintubation windows (sum `18` vs `20`), whereas Results prose states `9/14` and `2/6` (`11` total) within 24 hours. Table 3 duplicates `HR 36h` into `48h`, duplicates `SpO2 1h` (omitting `12h`), and duplicates `MAP 1h` (omitting `12h`). Table 2 Cough Group B sums `2 + 8 = 10` (vs `n = 30`). Results prose states `"RR and MAP were significantly higher in Group B"`, whereas Table 3 `RR` is higher in Group H at 1h, 12h, and 24h (`27.6 vs 21.4`, `29.2 vs 21.6`, `25.1 vs 22.0`).
   - **CI errors (`18/18`):** Most rows flip the CI sign relative to the `Group H − Group B` MD, and `SpO2 24h` prints a detached CI (`MD = 0.4`, `CI 4.6, 6.6`). Comfort score prints `P = "0/005"`.

## Notices and citing-article check

PubMed `efetch` and CrossRef work metadata (access date `2026-12-28`, HTTP `200` for all 5 targets) report **zero** retractions, errata, corrigenda, or expressions of concern (`CommentsCorrections = []`, `updated-by = []`, `update-to = []`). OpenAlex single batch lookup returned HTTP `429` (no retry loop).

- `PMC13433181`, `PMC12323848`, and `PMC12384857` have `0` PubMed `elink` citers (`CrossRef = 0, 0, 1`).
- `PMC11869749` has `3` PubMed citers (`CrossRef = 6`): `2/3` fetched from PMC OA S3 (`HTTP 200`, `0` flagged values repeated) and `1` lacks a PMCID (abstract-only).
- `PMC10926337` has `5` PubMed citers (`CrossRef = 13`): `4/5` fetched from PMC OA S3 (`HTTP 200`) and `1` (`PMC13519360`) returned HTTP `404`. One citing article, **`PMC12338465`** (`PMID:40800695`, *Indian J Anaesth* 2025), repeats the primary-outcome row **`16/30 vs 24/30, P = 0.044`** (rather than exact `0.0285` / Yates `0.0552` / Fisher `0.0539`, and without noting the Table 3 complement `P = 0.305`). Two 2026 systematic reviews (`PMC13155773`, `PMC13446969`) cite `PMC10926337` without repeating the flagged `P = 0.044/0.305` or detached CIs.

## Files and reproduction

- [check_broad_high_signal_3.py](check_broad_high_signal_3.py): standalone Python 3 stdlib script (`--out DIR`) with no external or cached-file runtime dependency.
- [table_checks.csv](table_checks.csv): 23 check rows covering flagged items, cross-table/supplement checks, and additional main-table defects.
- [alternative_explanations.csv](alternative_explanations.csv): 6 structured checks of alternative explanations.
- [notices_and_citations.csv](notices_and_citations.csv): 5 target summaries + 8 PubMed citing articles (`13` rows).

Reproduce from a clean directory:

```bash
python3 -B check_broad_high_signal_3.py --out /tmp/broad-high-signal-3-check
```

## Limitations

- Primary datasets and statistical software outputs are unavailable; intended values behind mismatched coefficients, `OR`s, `SE`s, `CI`s, and `P` values cannot be confirmed.
- Sole-`v1` status in `versions.csv` and absence of PubMed/CrossRef notices do not exclude unindexed publisher updates.
- OpenAlex returned HTTP `429` on the single batch request; `PMC13519360.1` returned HTTP `404` on PMC OA S3 (does not establish access status); `1` citer of `PMC11869749` lacks a PMCID (checked by abstract only).
