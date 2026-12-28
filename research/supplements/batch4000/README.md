# Remaining Supplementary Table Batch (`batch4000`)

Access date: `2026-12-28`

This directory freezes and checks the remaining `642` supplementary table keys in `../objects.csv` (`type == "table"`, 1,232 rows) after excluding `../content/candidates.csv` (100 rows) and `../content-next/batch.csv` (490 rows). Public PMC Open Access S3 XML and positively allowlisted small aggregate summary files were retrieved at `<= 1` request/second (`>= 1.15s` delay for XML, `>= 1.25s` for files). All `.xls`/`.xlsx` files were parsed strictly as static literal constants via `../content/static_cells.py` (no macro execution, no formula evaluation, strict size and XML entity guards).

## Stage 1 Coverage and Triage (`status.csv`)

- Frozen queue (`batch.csv`): `642` keys across `243` unique PMCIDs (`247` S3 prefixes); extensions: `.xlsx` 505, `.xls` 103, `.csv` 33, `.tsv` 1 (0 `.xlsm`).
- Article XML metadata: HTTP `200` for `247/247` S3 prefixes (`642/642` rows; `0` HTTP `404` or unresolved errors; `PMC10823143.1` succeeded on retry after a transient connection reset).
- Excluded (`597` keys, unopened):
  - `skip_experimental_omics_or_mr`: `327` (experimental, wet-lab, animal, cell-line, omics, DEG, GWAS, Mendelian randomization, primer, metabolite, or pathway studies, including `PMC9903683` GBMI GWAS, `PMC9709687`, `PMC10359643`, `PMC10359649`, `PMC10186128`, `PMC10643854`, `PMC10823138`, `PMC10823139`, `PMC11953320`, `PMC10757619`, `PMC9709688`, `PMC11791367`, and `PMC10668474`).
  - `skip_oversized`: `170` (`> 150,000` bytes).
  - `skip_topic_unclear`: `48`.
  - `skip_no_aggregate_cue`: `42`.
  - `skip_risky_or_individual_data_cue`: `6` (including `PMC10752294` IPD network meta-analysis).
  - `skip_vague_caption`: `4` (empty, table-number-only, or combined code/classifier-feature captions).
- Selected safe aggregate workbooks (`digests.csv`): `45` files (`15` unique PMCIDs, `1,536,610` bytes total), all `<= 54,784` bytes, retrieved and SHA-256 verified (including local cache hits) (`44` parsed statically; `1` BIFF8 continued-SST parse limit on item `440`).

## Stage 2 Static Check Summary (`checks.csv`, `flags.csv`)

The first pass recorded 1,551 checks in 35 files from 14 articles. The checks file also counts one reader limitation (item 440). Together these make 76 rule groups, producing `49` flags (`17` major, `25` moderate, `3` minor, `3` note, `1` parse limit). Note: unadjusted 2x2 comparisons below report the calculated crude odds ratio and **Woolf/Wald 95% CI** (`exp(ln(OR) ± 1.96 * SE)`), distinguished from exact/Cornfield/Fisher or regression profile-likelihood CIs.

### 1. Primary Findings: `PMC11331189` (43 of 49 flags)

Article: *Incidence of New Asthma in Pregnancy and Associated Risk Factors: A 10-Year Nationwide Population-Based Study*, *Allergy, Asthma & Immunology Research* (2024), <https://pmc.ncbi.nlm.nih.gov/articles/PMC11331189/>.

Workbooks checked: items `277` (`aair-16-434-s001.xls`), `278` (`aair-16-434-s002.xls`), `279` (`aair-16-434-s003.xls`), and `280` (`aair-16-434-s004.xls`), cross-checked against main-article `Table 1` and `Table 2` in the PMC Open Access XML.

- **Point estimate outside its own 95% CI / inverted CI bounds:**
  - Item `280` (`s004.xls`) `R29C8` (Rhinitis `>= 3` vs `< 1` yr, unadjusted): reported `2.108 (2.989–3.229)` vs crude 2x2 Woolf `6.108 (5.989–6.229)` (`~integer offsets` of `-4.000` on OR and `-3.000` on both bounds, within `±0.001`: residuals `-4.0000`, `-3.0000`, `-3.0005`).
  - Main-article `Table 1` (Multiple vs Single fetus, unadjusted): reported `3.48 (3.37–3.36)` (upper bound `<` lower bound and `<` point estimate) vs crude 2x2 Woolf `3.478 (3.366–3.594)`.
- **Approximate integer offsets in unadjusted ORs and both 95% CI bounds simultaneously (within `±0.001` at 3 decimals or 2-decimal rounding):**
  - Item `280` (`s004.xls`) `R25C8` Rhinitis (yes/no): `1.895 (1.586–2.216)` vs crude 2x2 Woolf `7.894 (7.585–8.216)` (`~-6.000` offset, within `±0.001`: residuals `-5.9992`, `-5.9993`, `-5.9997`).
  - Item `280` (`s004.xls`) `R28C8` Rhinitis `2–3` vs `< 1`: `1.328 (1.257–1.400)` vs crude 2x2 Woolf `3.328 (3.257–3.400)` (`~-2.000` offset, within `±0.001`: residuals `-2.0000`, `-2.0001`, `-2.0004`).
  - Item `280` (`s004.xls`) `R27C8` Rhinitis `1–2` vs `< 1`: `0.816 (0.799–1.084)` vs crude 2x2 Woolf `0.816 (0.799–0.834)` (`~+0.250` offset on upper bound, within `±0.001`: residual `+0.2499`, moving CI across `1.0`).
  - Item `278` (`s002.xls`) `R28C7` Rhinitis `2–3` vs `< 1`: `3.06 (2.90–3.22)` vs crude 2x2 Woolf `6.060 (5.902–6.223)` (`~-3.00` offset; residuals `-3.0002`, `-3.0018`, `-3.0029`, matching `-3.00` after 2-decimal rounding).
  - Item `278` (`s002.xls`) `R29C7` Rhinitis `>= 3` vs `< 1`: `5.33 (4.85–5.83)` vs crude 2x2 Woolf `15.328 (14.845–15.826)` (`~-10.00` offset; residuals `-9.9979`, `-9.9955`, `-9.9960`, matching `-10.00` after 2-decimal rounding).
  - Main-article `Table 1` Rhinitis yes/no, `2–3` vs `< 1`, and `>= 3` vs `< 1`: reported `1.76 (1.67–1.86)`, `1.55 (1.48–1.62)`, `2.58 (2.47–2.70)` vs crude 2x2 Woolf `3.762 (3.669–3.857)`, `3.548 (3.480–3.618)`, `6.583 (6.466–6.701)` (`~-2.00`, `~-2.00`, `~-4.00` offsets after 2-decimal rounding; max unrounded residual `0.0035`).
- **Inverted unadjusted ratios (`~1/OR`):**
  - Item `280` (`s004.xls`) `R6C8` Age 30s vs 20s: `1.236 (1.218–1.255)` vs crude 2x2 Woolf `0.809 (0.797–0.821)` (`1/0.8089 = 1.2362`).
  - Item `280` (`s004.xls`) `R7C8` Age 40s vs 20s: `2.666 (2.485–2.860)` vs crude 2x2 Woolf `0.375 (0.350–0.402)` (`1/0.3751 = 2.6660`).
  - Main-article `Table 1` Age 30s vs 20s: `1.27 (1.13–1.43)` vs crude 2x2 Woolf `0.789 (0.779–0.800)` (`1/0.789 = 1.267`).
- **Additional unadjusted OR and CI discrepancies:**
  - Item `280` (`s004.xls`) season (`R15C8`, `R16C8`, `R17C8`) and parity (`R19C8`) differ from crude 2x2 Woolf ORs (`1.066` vs `1.466`, `1.143` vs `1.643`, `1.187` vs `1.587`, `1.522` vs `1.330`).
  - Item `278` (`s002.xls`) `R23C7` Fetus Multiple vs Single: `1.97 (1.85–2.10)` vs crude 2x2 Woolf `3.171 (3.041–3.306)`; `R20C7` Parity CI widened (`1.08–1.51` vs Woolf `1.329–1.369`).
  - Main-article `Table 2` mismatches vs crude 2x2 Woolf estimates from displayed counts: Placenta previa `1.03 (0.92–1.05), P = 0.5289` vs `0.932 (0.917–0.947)`; Preeclampsia `1.15 (0.98–1.76), P = 0.0867` vs `2.510 (2.283–2.759)`; Gestational DM `1.13 (0.91–1.26), P = 0.1021` vs `1.233 (1.209–1.257)`.
- **Count-sum mismatches and denominator note:**
  - Item `278` (`s002.xls`) Parity (`R18C4`, `R18C5`): Case sum `49,076 + 44,728 = 93,804` vs `Total = 102,799` (`-8,995`); Control sum `189,995 + 128,397 = 318,392` vs `Total = 309,392` (`+9,000`).
  - Main-article `Table 2` Cesarean section: `All = 597,938 (41.1%)`, while `Case + Control = 48,778 + 519,160 = 567,938` (`+30,000`; `567,938 / 1,381,845 = 41.10%`).
  - Main-article `Table 1` Birth year: Case sum `103,304` vs `103,126` (`+178`); Control sum `1,278,542` vs `1,278,719` (`-177`).
  - Item `279` (`s003.xls`) `R18C4` (note): Control rhinitis visits sum to `92,911` rather than `231,711`; displayed percentages match `92,911` (`22.2%`, `61.1%`, `16.7%`).
- **Log-scale CI asymmetry (`> 2x`) and repeated 4-digit P values (weak indicator, `note`):**
  - `24` `OR (95% CI)` cells across items `277` (`12`), `278` (`2`), and `280` (`10`) exceed `2x` log-scale asymmetry (largest: `280` `R27C8` `13.49x`, `277` `R7C8` `11.70x`, `278` `R29C8` `8.61x`).
  - Item `277` (`s001.xls`) repeats two 4-digit P values in column 5 (`0.2689` at `R5C5` and `R28C5`; `0.2391` at `R18C5` and `R29C5`), classified strictly as `note` (weak indicator).

### 2. Other Minor Flags, Checks, and Parse Limit

- **`PMC10079523`** (*Allergy, Asthma & Immunology Research*, 2023), item `11` (`aair-15-160-s003.xls`) `R3C3`: `1.05 (0.99–1.19), P = 0.097` (log-asymmetry `2.13x`, Wald `P = 0.299`; upper bound `1.11` would give `P = 0.095`).
- **`PMC11621484`** (*Allergy, Asthma & Immunology Research*, 2024), item `344` (`aair-16-640-s005.xls`) `R8C1`: quintile label gap `Q4 (8.23–8.56)` vs `Q5 (> 8.65)`, also present in main-article `Table 1`. Cross-checking main-article `Table 1` further shows header sample sizes `(324, 317, 333)` for `Q1–Q3` are permuted relative to the asthma row denominators (`317, 333, 324`). Crude ORs in `s002.xls` (item `341`) and `s005.xls` (item `344`) match their own displayed counts exactly.
- **`PMC11621477`** (*Allergy, Asthma & Immunology Research*, 2024), item `337` (`aair-16-601-s001.xls`) `R11C3`: `15 (34.19%)` vs `15/44 = 34.09%`.
- **`PMC11441695`** (*PLOS ONE*, 2024), item `295` (`pone.0310647.s003.xlsx`): meta-analysis extraction sheet (`10` cohort studies, `14` effect rows in Sheet 3 because three cohorts contribute separate prenatal/postnatal rows and one contributes boys/girls). All NOS totals in Sheet 2 sum identically. DerSimonian-Laird random-effects recomputation across all `14` rows yields `RR = 1.246 (95% CI 1.191–1.303), Q = 7.60, I² = 0.0%, τ² = 0.00000`, consistent with the published `RR = 1.24 (95% CI 1.19–1.30), I² = 0%`. Sensitivity omitting duplicate-cohort rows (`k = 11`) yields `1.241 (1.186–1.298)` (prenatal-preferred) and `1.239 (1.184–1.296)` (postnatal-preferred), both `I² = 0.0%`.
- **`PMC11982639`** (*Allergy, Asthma & Immunology Research*, 2025), item `440` (`aair-17-196-s007.xls`): `static_cells.py` raised `ValueError: Unsupported continued strings` (BIFF8 continued SST parsing limit); the remaining `9` sibling tables (`435–439`, `441–444`) were readable, including cluster totals (`89 + 100 + 103 = 292`, `21 + 23 + 32 = 76` in item `442`).
- The reader also parsed 9 files with no applicable comparison recorded in this pass (items 7, 8, 283, 284, 435–437, 457, 458). The [coverage check](../batch_coverage.py) distinguishes these files from tested files without flags. A successful read alone gives no assurance about the contents.

## Competing Explanations and Limits

- Single-cell discrepancies (`PMC10079523` `R3C3`, `PMC11621477` `R11C3`, `PMC11621484` `Q5 > 8.65` vs `8.56`) are consistent with isolated transcription or typographical errors during table preparation.
- For `PMC11331189`, competing ordinary explanations include manual copy-editing shifts, mismatched model outputs, reversed reference coding (for age `30s`/`40s`), and unadjusted tables updated separately from counts; however, rounding, covariate adjustment, or matching alone cannot explain an upper CI bound below its lower bound (`3.48 [3.37–3.36]`), a point estimate outside its own CI (`2.108 [2.989–3.229]`), or approximate integer offsets (within `±0.001` at 3 decimals or 2-decimal rounding) applied consistently to point estimates and both CI bounds across both main and supplementary tables.
- Only `45/642` keys passed the strict manual safety gate (explicit aggregate clinical/epidemiologic/evidence-synthesis caption and `<= 150,000` bytes). Unopened files (`597`) and item `440` (parser limit) are not evaluated. Crude 2x2 Woolf/Wald 95% CIs are asymptotic approximations and can differ slightly from exact (Cornfield/Fisher) or regression profile-likelihood CIs in small cells, though the `PMC11331189` cell counts are large (`N > 10^5`). Adjusted regression estimates cannot be re-estimated from summary tables alone. No inference about intent is made.

## Reproduction

```bash
python3 freeze.py
python3 context.py
python3 triage.py
python3 retrieve.py
python3 verify.py
```
