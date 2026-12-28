# Follow-Up Verification: `PMC7783204`, `PMC7492512`, `PMC7423095`, and `PMC7840874`

This folder documents bounded, read-only follow-up checks on four open-access articles flagged in [flags.csv](../../supplements/batch14000/flags.csv) (`2026-12-28`). All workbook coordinates below are true 1-based Excel coordinates matching `static_cells.py` and [flags.csv](../../supplements/batch14000/flags.csv). Findings record observed numerical and reporting discrepancies only, without inferring intent.

## Files

- [check_batch14000_followup.py](check_batch14000_followup.py): standalone Python 3 standard-library script with embedded source values (no `scratch/` or `.local/` runtime dependency) that reproduces all three CSVs deterministically. Accepts `--out DIR`.
- [table_checks.csv](table_checks.csv): 66 checks across main XML tables, prose, and supplementary workbooks (11 columns).
- [alternative_explanations.csv](alternative_explanations.csv): 21 quantitative hypothesis checks comparing candidate explanations (10 columns).
- [notices_and_citations.csv](notices_and_citations.csv): 4 target notice summaries and 89 PubMed-indexed citing articles (17 columns).

Reproduce in any isolated directory:

```bash
python3 -B check_batch14000_followup.py --out /path/to/out
```

## Summary of Findings

### 1. `PMC7783204` (`PMID:34754459`, `DOI:10.35371/aoem.2020.32.e38`, *Ann Occup Environ Med* 2020;32:e38)

- **Supplementary Table 4 (`aoem-32-e38-s005.xls`, `R10C6–R15C6`, Allergic rhinitis):** All six monthly visit rates per 100 population fail their own row's `100 × count / pop` by `2.6–20.2` per 100, and instead match the computed rate of the next row down (skipping `Overall` and header rows `R16–R18`): `R10` (`22.3` vs `16.39`, matches `R11` `22.27`), `R11` (`17.4` vs `22.27`, matches `R12` `17.41`), `R12` (`20.0` vs `17.41`, matches `R13` `20.01`), `R13` (`26.1` vs `20.01`, matches `R14` `26.15`), `R14` (`34.6` vs `26.15`, matches `R15` `34.62`), `R15` (`14.4` vs `34.62`, matches `R19` `14.41`). Asthma, atopic dermatitis, and overall columns match their own rows (`0` discrepancies).
- **Supplementary Table 5 (`aoem-32-e38-s006.xls`):** `R9C9` (`Control Overall Asthma ED Pre-CHP`: `1.239 (1.018–1.307)`, geometric CI center `1.153`, `|ln| = 0.143`) and `R9C18` (`AD ED Pre-CHP`: `1.151 (0.872–1.471)`, center `1.133`, `|ln| = 0.032`).
- **Supplementary Table 6 (`aoem-32-e38-s007.xls`, quasi-Poisson):** Inverted CIs in `R9C3` (`1.125 (1.165–1.087)`), `R16C3` (`1.068 (1.235–0.924)`), and `R17C3` (`1.010 (1.502–1.056)`). Point-estimate swaps confirmed by log-CI centers: `R17C3/C4` (`Sema-dong Total Pre/Post`: `1.010 ↔ 1.258`, matching main `Table 2` `Pre = 1.258`, `Post = 1.010`) and `R16C9/C11` (`Sutaek 3-dong AD Pre/Intercept`: `0.981 ↔ 1.016`). Copied CI in `R5C9` (`Mok 5-dong AD Pre`: `1.332 (0.561–1.602)`, matching `R5C11` `0.947 (0.561–1.602)`). Asymmetric CI in `R19C8` (`Yangjeong 2-dong Asthma Intercept`: `1.056 (0.639–2.527)`, center `1.271`; main `Table 2` Poisson reports `1.056 (0.885–1.260)`).
- **Supplementary Table 7 (`aoem-32-e38-s008.xls`):** `R12C6` (`Byeollae-dong Age AR`) prints `0.972 (0.972–10.972)`, consistent with a stray leading `1` on the upper bound (`0.972`).
- **Additional main `Table 2` (Poisson) discrepancies:** Five cells have point estimates outside their own 95% CIs:
  - `Control Sutaek 3-dong, AD Post-CHP`: `4.346 (0.863–1.135)` (geometric center `0.990`, matching `s007.xls` `R16C10`).
  - `Control Janggi-dong, Asthma Pre-CHP / Post-CHP`: swapped point estimates `1.550 (1.243–1.259)` and `1.251 (1.482–1.622)` (matching `s007.xls` `R18C6:C7` `1.251` and `1.550`).
  - `Control Janggi-dong, AR Post-CHP`: `1.442 (1.412–1.437)` (implied symmetric upper bound `1.473`, digit transposition).
  - `Control Overall, AD Intercept`: `0.980 (0.857–0.962)` (geometric center `0.908`, matching `s007.xls` `R20C11`).
- **Impact on conclusions:** Intervention-group overall estimates and conclusions on pre/post trends near combined heat and power plants are unaffected by the `s005` shift, `s008` typo, and control-dong cells, though `Table 2` `Control Overall AD Intercept` (`0.980` vs `0.908`) and multiple control-dong rows require correction before quantitative reuse.

### 2. `PMC7492512` (`PMID:32935489`, `DOI:10.4168/aair.2020.12.6.964`, *Allergy Asthma Immunol Res* 2020;12(6):964)

- **Supplementary Table S6 (`aair-12-964-s006.xls`, labeled `2010–2012` 8-week current cough):** All six value cells (`R3C2:R5C3`) are verbatim string copies of `Supplementary Table S1` (`aair-12-964-s001.xls`, `2010–2016` period prevalence, rows `R3, R4, R6`), omitting the `6.35% ± 0.23%` phlegm-only row so prevalences sum to `93.66%` instead of `100%`. Discussion prose repeats `0.79 ± 0.02 vs. 0.86 ± 0.00` as the `2010–2012` sensitivity check, so that sensitivity check is not supported by distinct published numbers.
- **Supplementary Table S5 (`aair-12-964-s005.xls`, `R5:R7C4`, Men aged 40–64 Mobility, No CC):** Prints `92.91 ± 0.39`, `16.98 ± 0.39`, `0.11 ± 0.05` (sum `110.00%`). Under `p = 6.98%` (sum `100.00%`), binomial-scaled SE from `R5C4` (`0.39%`) equals `0.39%` exactly (vs `0.57%` for `16.98%`), consistent with a stray leading `1` in `R6C4`.
- **Supplementary Table S2 (`aair-12-964-s002.xls`, `R8C5`, Elderly women No CC, Current smoker):** Prints `2.77 ± 3.65%` (sum `R6:R8C5 = 100.00%`). Binomial SE scaling from `Former` (`3.60 ± 0.44%`) implies SE `~0.39%` (`9.4×` smaller; note `R16C4` `COPD` prints `12.00 ± 3.65`, and `0.365` shifted by one decimal place also equals `3.65`).
- **Supplementary Table S3 (`aair-12-964-s003.xls`, `R3C3`, Age):** Prints `−0.006 (−0.006 to −0.007)` (inverted 95% CI bounds).
- **Additional main `Table 1` finding (`Stroke`, No CC):** Prints `3.48 ± 1.78%` (`3.48` matches row 1 chronic cough prevalence `3.48 ± 0.17%`, and SE `1.78%` is `12×` the `~0.15%` scaled from adjacent `Angina/MI 2.26 ± 0.12%`).
- **Impact on conclusions:** Primary `2010–2016` findings (`Table 1`–`Table 3`, `S1`, `S4`) are unaffected by `S5` `R6C4`, `S2` `R8C5`, and `S3` `R3C3`. The `S6` duplication affects the `2010–2012` 8-week point-prevalence sensitivity claim cited in Discussion prose.

### 3. `PMC7423095` (`PMID:32785232`, `DOI:10.1371/journal.pone.0237186`, *PLoS One* 2020;15(8):e0237186)

- **S1 Table (`pone.0237186.s001.xlsx`, `R16:R25` vs `R3:R12`):** The second block titled `total patients (n=589)` duplicates `140/140` non-empty literal cells from the `total prescriptions (n=4,386)` block (`R3:R12`).
- **S4 Table (`pone.0237186.s004.xlsx`, `R15`, `Anxiety/Depression`, `MAI`):** Prints `OR = 1.31 (0.79–2.17)`, `P = 0.006`. The printed 95% CI crosses `1.0` widely (`SE_log = 0.2578`, `z = 1.048`, **Wald `P = 0.2949`**). Reconciling `P = 0.006` would require either a CI of `[1.08, 1.59]` (if `OR = 1.31`) or `OR = 2.03` (if `SE_log = 0.2578`). No other cell in `S4` prints `0.006`. In the same row, `STOPP 2014` (`P = 0.056`, Wald `0.0483`) and `STOPP 2008` (`P = 0.092`, Wald `0.0946`) are also non-significant; only `Beers 2015` (`OR = 1.51 (1.23–1.85)`, `P < 0.001`) reaches `P < 0.05`. Nevertheless, Results prose cites anxiety or depression as related to inappropriate prescribing *"across the four main criteria"*.
- **S2 Table (`pone.0237186.s002.xlsx`, `R2C4` / `R6C1`):** Labels the column/row `STOPP 2018` (`r = 0.1928` vs `MAI`), whereas the paper analyzes `STOPP 2008` and `STOPP 2014` (and Results prose assigns `r = 0.192` to `STOPP 2014` and `r = 0.185` to `STOPP 2008`).
- **Additional main-table findings:**
  - `Table 1` (`Diabetes`, `N = 593`): prints `250 (43.3; 38.1–46.1)` (`250/593 = 42.16%`; CI midpoint `42.10%`; `43.3%` matches the `5–6 drugs` row `257/593 = 43.34%`).
  - `Table 3` (`Effectiveness`, `4,386` drugs): prints `724 (16.1; 15.4–17.3)` (`724/4,386 = 16.51%`; CI midpoint `16.35%`).
  - `Table 5` (`Postgraduate Medical Education Trainers`): prints `−5.52 (−9.60; −1.44)`, `P < 0.001`, whereas CI-implied Wald gives `SE = 2.082`, `z = −2.652`, **`P = 0.0080`** (adjacent row `Asthma` directly above prints `P < 0.001`). All other 7 `Table 5` rows match their CI-implied Wald p-values.
- **Impact on conclusions:** Main findings on polypharmacy (`≥10` drugs), omeprazole prevalence, and criterion agreement are unaffected. The `S4` `R15` discrepancy affects the prose statement that anxiety/depression is associated across all four criteria, and `S1` `R16:R25` cannot be used for patient-level counts.

### 4. `PMC7840874` (`PMID:33474861`, `DOI:10.4168/aair.2021.13.2.271`, *Allergy Asthma Immunol Res* 2021;13(2):271)

- **Supplementary Table S1 (`aair-13-271-s001.xls`, asthma subgroup `n = 16` Suspected, `n = 22` Confirmed, `n = 38` All):**
  - `R5C4` (`Mild persistent, Confirmed PID`): prints `6 (20.0)` — `6/30 = 20.00%` (main `Table 1` Confirmed PID total `n = 30`) instead of `6/22 = 27.27%`.
  - `R5C3–R7C3` (`Mild persistent/Moderate/Severe, Suspected PID`): print `2 (11.8)`, `10 (58.8)`, `4 (23.5)` — exact matches to `n/17` (main `Table 1` Suspected PID total `n = 17`: `11.76%, 58.82%, 23.53%`) instead of `n/16` (`12.50%, 62.50%, 25.00%`). Control-status rows `R9C3–R11C3` immediately below correctly divide by `n = 16`.
  - Minor truncations: `R4C5` prints `2 (5.2)` (`2/38 = 5.26%`), `R5C5` prints `8 (21.0)` (`8/38 = 21.05%`).
  - `R3`/`R8` p-values (`0.069`, `0.321`) differ from Pearson `χ²` on the reported counts (`0.146`, `0.799`), possibly reflecting exact or trend tests with sparse cells.
- **Additional main-table and prose findings:**
  - `Table 1` (`All`, `n = 47`): `Bronchiectasis` (`7 + 22 = 29`, `61.7%`) and `Malignancy` (`2 + 1 = 3`, `6.4%`) both print `2 (4.3)`, matching the `Family history of PID` `All` row. `Family history of PID` Confirmed prints `2 (7.0)` (`2/30 = 6.67%`).
  - `Table 1` vs `Table 2` (`Age`): `Table 1` lists Suspected (`n = 17`) `47.9 ± 12.6`, Confirmed (`n = 30`) `51.9 ± 10.0`, `All` `48.8 ± 12.0`. The weighted mean under `17/30` is `50.45`, not `48.8`. Those exact means and SDs match `Table 2`'s `SAD−` (`n = 36`: `47.9 ± 12.6`) and `SAD+` (`n = 11`: `51.9 ± 10.0`), whose weighted mean is **`48.84`**.
  - `Table 2` (`History of recurrent URI, SAD−`): prints `25 (64.9)` vs `25/36 = 69.44%` (digit transposition `69.4 → 64.9`).
  - Results prose swaps the `SAD` percentages: writes Confirmed `7/30 (23.5%)` and Suspected `4/17 (23.3%)`; `Table 1` has the correct values (`23.3%` and `23.5%`).
- **Impact on conclusions:** Main findings on `SAD` prevalence (`11/47 = 23.4%`) and pneumococcal serotype non-response (`Table 3`) are unaffected, but `Table 1` `All` comorbidity counts, `Table 1` age rows, and `S1` asthma-severity percentages should not be reused without correction.

## Public Notices and Downstream Citations (`2026-12-28`)

No retractions, errata, or expressions of concern were listed in PubMed (`CommentsCorrections`), CrossRef (`update-to`/`updated-by`), or OpenAlex (`is_retracted = False`) for any of the four articles on `2026-12-28`.

| Target | Citation counts (`PM / CR / OA`) | PubMed citing XMLs (`HTTP 200` on S3) | Limits | Flagged errors repeated in checked XMLs |
| --- | --- | --- | --- | --- |
| `PMC7783204` | `1 / 3 / 5` | `1 / 1` | none | `0 / 1` |
| `PMC7492512` | `43 / 47 / 64` | `16 / 43` | `1` S3 `404` (`PMC11216896`), `6` no PMCID, `20` beyond sequential cap (`43/43` abstracts scanned) | `0 / 16` (`PMC9309344` quotes correct `3.48%` CC prev) |
| `PMC7423095` | `38 / 60 / 97` | `12 / 38` | `1` no PMCID, `25` beyond sequential cap (`38/38` abstracts scanned) | `0 / 12` |
| `PMC7840874` | `7 / 9 / 13` | `6 / 7` | `1` S3 `404` (`PMC12687353`; `7/7` abstracts scanned) | `0 / 6` |

All 89 unique PubMed-indexed citing papers are recorded in [notices_and_citations.csv](notices_and_citations.csv).

## Limits

- For `PMC7492512` and `PMC7423095`, sequential PMC S3 XML fetching was capped (`8` most recent plus abstract-hit papers and previously cached XMLs); the remaining `20` and `25` PubMed-indexed citing articles were checked via PubMed abstracts only.
- Two PMC IDs (`PMC11216896`, `PMC12687353`) returned HTTP `404` on PMC OA S3; no access-restriction cause is inferred.
- CrossRef and OpenAlex report higher total citation counts than PubMed `elink`; non-PubMed citing records were not fetched.
- Individual-level data were unavailable, so `PMC7423095` `S4` `R15` (`P = 0.006`), `PMC7492512` `S2` `R8C5` (`SE = 3.65%`) / `Table 1` `Stroke` (`SE = 1.78%`), and `PMC7840874` `S1` `R3`/`R8` exact/trend tests and spirometry missingness could not be independently recomputed.
- `PMC7783204` `aoem-32-e38-s002.xls`–`s004.xls` were excluded in [status.csv](../../supplements/batch14000/status.csv) as non-clinical reference/station lists and were not re-audited.
- This review covers only the four named articles and their cached tables/workbooks; it makes no claim regarding unexamined figures, other supplements, or other records in the source corpus.
