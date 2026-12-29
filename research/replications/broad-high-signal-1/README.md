# Replication check: broad-high-signal-1

Independent verification of five sole-`v1` PMC Open Access `.1.xml` articles from `research/fulltext/broad/files.csv` that carried high-signal regression or table-consistency flags in earlier screening passes. All five have zero overlap with `research/abstracts/` or `research/datasets/`, and are listed as sole `v1` records in `research/discovery/pmc/versions.csv` (absent from `research/discovery/pmc/current.csv`). Checks report arithmetic, internal consistency, notices, and citing-article text without inferring intent.

## Targets and SHA-256 checksums

| Target | PMID | DOI | Journal (Year) | Bytes | SHA-256 (`broad/files.csv`) | Prior batch |
|---|---|---|---|---:|---|---|
| `PMC12558242.1` | `41137299` | `10.1097/MD.0000000000044772` | *Medicine* (2025) | 77,792 | `2add6227c4d505688da16bdbd521b1bc5424f8fc2eee23476b8e8a1e9391b25d` | `broad-review-30000` |
| `PMC13265645.1` | `42305418` | `10.1016/j.eurox.2026.100465` | *Eur J Obstet Gynecol Reprod Biol X* (2026) | 126,053 | `d98b181ad0d4167507ecbda11612768f9dbe670a0757c58f5a1c144f834170b2` | `broad-review-20000` |
| `PMC13037103.1` | `41735905` | `10.1186/s12887-026-06603-1` | *BMC Pediatr* (2026) | 105,683 | `934251f4cb239e25cf355331c86baadb163364fed17ae40f2c5ab2f50a74d3ba` | `broad-review-20000` |
| `PMC13433200.1` | `42553150` | `10.3389/fimmu.2026.1831585` | *Front Immunol* (2026) | 123,614 | `fa9b9f8f0976f71524b673acb4af5ed671674fa4fb9eabf99693dc52f4d5e928` | `broad-review-45000` |
| `PMC12189655.1` | `40564119` | `10.3390/biomedicines13061401` | *Biomedicines* (2025) | 162,421 | `f9bace2b460160472c7789eac27b246ea65cd8a47d856f72e473aa10468707ff` | `broad-review-50000` |

## Key findings

Row locators in [table_checks.csv](table_checks.csv) use zero-based XML `<tr>` indices (`tr0` is the first header row).

1. **`PMC12558242.1` (*Medicine* 2025, `12/12 yes` in `broad-review-30000`):**
   - **Verbatim duplication:** Table 3 (clinical risk factors) and Table 5 (biomarker predictive factors) print identical values across all 30 numeric cells (5 rows × 6 columns: `B`, `SE`, `Wald`, `P`, `OR`, `95% CI`) even though rows 1–3 name different predictors (`Recurrent URTI` vs `WBC`, `Collective life` vs `CRP`, `Malnutrition` vs `PCT`).
   - **Internal regression mismatches:** Rows 1–3 fail both `exp(B) = OR` (`2.115` vs `1.137`, `2.016` vs `1.213`, `2.134` vs `1.009`) and `OR` containment inside the 95% CI (`1.286–1.773`, `1.679–1.681`, `1.692–1.825`). Rows 4–5 (`IL-6`, `STAT3`) are internally plausible on `exp(B)` but copied verbatim between both tables.
   - **10× sample-size scaling:** The Abstract reports `73` infected children vs `730` controls, while Methods, Table 1, and Table 4 print `n = 730` for both groups. Recomputing Table 1 chi-square values at `n = 73` per group reproduces the printed figures (`0.028`, `5.521`, `3.887`, `4.547`); at `n = 730`, Gender gives `0.276`. In Table 4, `n = 73` pooled `t` matches `CRP` (`6.334`) and `STAT3` (`6.647`), while `WBC` (`7.217` vs `8.217`), `PCT` (`15.861` vs `8.513`), and `IL-6` (`7.057` vs `28.657`) still diverge.
   - **Table 2 and Abstract:** Table 2 lists `140` infected cases (vs `73` in Abstract), prints `20/100 (17.68%)` instead of `20.00%`, sums to `729`/`729`/`728` on three blocks, and retains translation artifacts (`"Bedroom symptoms"`, `"Increase in height"`). The Abstract cites `OR = 1.988, 2.123`, absent from Tables 3 and 5.

2. **`PMC13265645.1` (*Eur J Obstet Gynecol Reprod Biol X* 2026, `135` confirmed in `broad-review-20000`):**
   - All `135` prior confirmed errors partition into `121` in Table 2 univariate logistic regression (`55` `beta_exp`, `51` `beta_stat`, `14` `beta_wald_p` with `6` crossing `0.05`, `1` `ci_outside` on Poverty: `OR = 0.956` vs `0.972–1.016`) and `14` in Table 4 multivariate regression (`8` `beta_exp`, `6` `beta_wald_p`, including `8` `yes` conclusion-level flags).
   - **Table 4 (8 predictors):** Every predictor fails `exp(B) = OR` (e.g., Supine `4.162` vs `1.044`; Tongue `6.271` vs `2.883`; Berlin `3.040` vs `1.534`; ESS `9.602` vs `4.105`) and four rows cross `P = 0.05` under Wald `z` (`Age` `0.01888` vs `0.062`, `Smoking` `0.02428` vs `0.083`, `Uterine height` `0.00988` vs `0.097`, `Berlin` `0.07708` vs `0.028`).
   - **Additional mismatches:** Abstract and Results state `"five variables"` were selected, whereas Tables 3 and 4 include `8` non-zero predictors. LASSO signs flip from Table 3 to Table 4 for Tongue (`−0.839` to `+1.836`) and Berlin (`−2.009` to `+1.112`). Table 1 Alcohol in the abnormal group (`n = 302`) prints `212 (71.2%)` and `90 (28.8%)` instead of `70.20%` and `29.80%`; `HDP` flips direction between Table 1 (`26.0%` vs `16.9%`, `p = 0.010`) and Table 2 (`OR = 1.083`, `p = 0.668`).

3. **`PMC13037103.1` (*BMC Pediatr* 2026, `11` confirmed in `broad-review-20000`):**
   - **Table 4 (`n = 214`, `df = 208`):** All 6 rows fail `B/SE = t`. Four predictors cited as significant in Abstract and Conclusion have non-significant printed `t` values: Children's age (`t = −1.754`, `P(df=208) = 0.0809` vs `0.014`), Only child (`t = 1.402`, `P = 0.1624` vs `0.017`), Caregivers' age (`t = 1.156`, `P = 0.2490` vs `0.024`), and Educational background (`t = −1.774`, `P = 0.0775` vs `0.008`). Even one-sided `P` values do not reach `0.008–0.024`. Caregivers' age also flips sign between Table 3 (`r = −0.585`) / Abstract (`"younger caregiver age"`) and Table 4 (`B = +1.804`).
   - **Additional checks:** Summary-derived Table 1 `t`/`F` values disagree sharply with printed values (`Gender t = −0.632` vs `4.270`, `Age F = 6.075` vs `1.668`, `Relationship F = 0.280` vs `1.775`, `Education F = 6.717` vs `1.270`, `Residence t = −2.846` vs `4.771`). Table 2 dimension means sum to `45.65` vs printed Total `46.18`. Both supplementary `.docx` files (`MOESM1`, figures S1–S2; `MOESM2`, qualitative intervention table) contain zero macros and no regression tables.

4. **`PMC13433200.1` (*Front Immunol* 2026, `4 yes` in `broad-review-45000`):**
   - **Table 11 (`n = 152`):** All 3 rows are cited in Results/Discussion and all 3 fail `exp(B) = OR`, `(B/SE)² = Wald`, and `P`. In addition to the two rows flagged in `broad-review-45000` (`Age`: `exp(1.463) = 4.319` vs `3.594`, `P(B/SE) = 0.0647` vs `0.016`; `Basal oxygenation`: `exp(1.265) = 3.543` vs `2.843`, `P(B/SE) = 0.0602` vs `0.024`), **`Combination therapy` (`tr1`) was not previously flagged** (en-dash minus `–0.389`) and fails similarly: `exp(−0.389) = 0.678` vs `0.516`, `(B/SE)² = 0.280` vs `0.435`, `P(B/SE) = 0.5966` (`P(printed Wald) = 0.5095`) vs printed `0.002`.
   - **Tables 2 & 10:** Table 2 total effectiveness `68/76` vs `50/76` gives `χ² = 12.275` (Yates `10.949`, `P = 0.00046`) vs printed `8.102 (P = 0.004)`; Table 10 adverse reactions `6/76` vs `10/76` gives `χ² = 1.118` (Yates `0.629`) vs printed `0.140`. Neither significance direction changes.

5. **`PMC12189655.1` (*Biomedicines* 2025, `13` confirmed + `3` benign in `broad-review-50000`):**
   - All `13` confirmed Table 4 errors are covered across 9 check rows in [table_checks.csv](table_checks.csv), including the **3 `yes_secondary_claim` mortality p-value crossings**: `CRP` (`z = 1.40`, `P = 0.1615` vs `0.003`), `Creatinine` (`z = 1.75`, `P = 0.0801` vs `0.028`), and `Albumin` (`z = −0.79`, `P = 0.4295` vs `0.046`; `OR = 0.237` vs `exp(−0.64) = 0.527`). In addition, `ESR` Death prints `OR = 0.010` (duplicating `B = 0.010`, outside `0.98–1.03`), and `Age` Death duplicates `Age` Relapse `B/SE/z` (`0.061`, `0.091`, `−0.669`) with `OR = 0.540` outside `0.60–2.42`.
   - **Additional table count defects:** Table 1 prints Corticosteroid `GPA = 88` (`n = 44`) and `MPA = 60` (`n = 30`), and `MMF Total = 27 (23.1%)` (`10 + 8 + 0 = 18`, `18/78 = 23.08%`). Table 2 prints Arthritis `GPA = 16 (18.2%)` and `MPA = 4 (6.7%)` (`8/44 = 18.2%`, `2/30 = 6.7%`, Total `10`). Table 3 prints Mortality `RI = 30 (51.7%)` and `Non-RI = 2 (5%)` (sum `32` vs Total `16`; `2/20 = 10.0%`), `MPO Total = 32` (vs Table 1 `33`), and Non-PI Male `4/22 (22.2%)` vs `18.18%`.

## Notices and citing-article check

PubMed `efetch` and CrossRef work metadata (access date `2026-12-28`, HTTP `200` for all 5 targets) report **zero** retractions, errata, corrigenda, or expressions of concern (`CommentsCorrections = []`, `updated-by = []`, `update-to = []`). OpenAlex single batch lookup returned HTTP `429` (no retry loop).

Four targets have `0` PubMed `elink` citers and `0` CrossRef citations. `PMC12189655` (`PMID:40564119`) has `3` PubMed `elink` citers (`CrossRef = 7`): all `3` were downloaded from PMC OA S3 (`HTTP 200`, sequential `>= 1.3s` spacing), matched in bibliography, and checked in full text (`PMC13098294`, `PMC13500893`, `PMC13573694`). None of the three repeats any flagged mortality/relapse value.

## Files and reproduction

- [check_broad_high_signal_1.py](check_broad_high_signal_1.py): standalone Python 3 stdlib script (`--out DIR`) with no external or cached-file runtime dependency.
- [table_checks.csv](table_checks.csv): 42 check rows covering flagged items, cross-table checks, and additional main-table defects across all 5 articles.
- [alternative_explanations.csv](alternative_explanations.csv): 6 structured checks of alternative explanations.
- [notices_and_citations.csv](notices_and_citations.csv): 5 target summaries + 3 PubMed citing articles (`8` rows).

Reproduce from a clean directory:

```bash
python3 -B check_broad_high_signal_1.py --out /tmp/broad-high-signal-1-check
```

## Limitations

- Primary datasets and statistical software outputs are unavailable; intended values behind mismatched coefficients, `OR`s, `t`/`Wald` values, and `P` values cannot be confirmed.
- Sole-`v1` status in `versions.csv` and absence of PubMed/CrossRef notices do not exclude unindexed publisher updates.
- OpenAlex returned HTTP `429` on the single batch request. Four of seven CrossRef citations to `PMC12189655` are not indexed in PubMed `elink`.
- `PMC13037103` supplementary figures (`MOESM1`) are embedded images; no numeric tables were extracted from them.
