# Independent Replication: `PMC8569023` and `PMC9523419` (*Allergy Asthma Immunol Res*)

**Access date:** `2026-12-28`
**Scope:** Independent verification of supplementary `.xls` workbooks and main-article XML from `research/supplements/batch6000/` (`PMC8569023` items `354–356`; `PMC9523419` items `515–521`, read statically via `research/supplements/content/static_cells.py`), primary citation-reliance checks via NCBI PubMed `elink` + PMC OA S3 full-text XML, and errata checks via PubMed XML and CrossRef. `batch4000/` and `batch6000/` remain untouched.
**Companion note:** Safe BIFF8 continued-SST resolution for `batch4000` item `440` (`PMC11982639`) and `batch6000` item `229` (`PMC7984952`) is documented separately in [biff8_continued_note.md](biff8_continued_note.md).

## Deliverables & Reproduction

| File | Description | Shape |
|---|---|---|
| [recalc.py](recalc.py) | Standalone Python 3 stdlib script (zero `scratch/` or network dependency) | Clean-copy verified |
| [pmc8569023_checks.csv](pmc8569023_checks.csv) | Side-by-side Cox mortality Wald checks, Table 4 comparators, cohort reconciliations | `13 cols × 17 rows` |
| [pmc9523419_checks.csv](pmc9523419_checks.csv) | `s002.xls` / Table 4 `328` vs `338` OR tests, `508` vs `498` sum, `s006.xls` `9/419` checks | `14 cols × 16 rows` |
| [citations_audit.csv](citations_audit.csv) | Citation-reliance audit across all `14` PubMed-indexed citing papers (`7 + 7`) | `11 cols × 14 rows` |
| [README.md](README.md) | This synthesis report | — |

```bash
python3 -B recalc.py
```

---

## 1. `PMC8569023` — Asthma–Bronchiectasis Overlap & Mortality (`PMID:34734508`, `DOI:10.4168/aair.2021.13.6.908`)

- **Metadata & corrections (`2026-12-28`):** *Allergy Asthma Immunol Res* 2021;13(6):908–921. OpenAlex `13` citations (diamond OA); CrossRef `HTTP 200` (`13` citations, `update-to: None`, `updated-by: None`); PubMed XML `0` `CommentsCorrections`. Publisher PDF URL (`e-aair.org/.../aair-13-908.pdf`) returned a `1,730 B` JS shell; authoritative full text verified via PMC OA S3 `PMC8569023.1.xml` (`119,790 B`, `HTTP 200`).
- **Mortality outcomes side-by-side (`Table 2`, `Table 4`, `s005.xls`, Results prose):**
  - Follow-up total deaths: `471 / 8,034 (5.8%)` (exact `5.863%`, truncated down to 1 decimal — consistent with `55/8,034 = 0.685% -> 0.6%`, `54/7,892 = 0.684% -> 0.6%`, `481/8,034 = 5.987% -> 5.9%`, and `465/7,892 = 5.892% -> 5.8%`; causes: `respiratory 9.7%`, `cardiovascular 20.8%`, `cancer 36.9%`, `miscellaneous 32.4%`); bronchiectasis overlap `13 / 141 (9.1%)` (note `13/141 = 9.220%` vs `13/142 = 9.155%`, which truncates to `9.1%`; causes: `resp 7.6%`, `CV 23.0%`, `cancer 53.8%`, `misc 15.3%`, matching `1/13, 3/13, 7/13, 2/13` truncated). `Table 2` separately prints `Death 55 (0.6%)` (distinct acute-exacerbation-related count). **No dedicated cardiovascular-mortality Cox model is reported.**
  - **`s005.xls` `R11C5–C6` (`Previous cerebrovascular disease`; abbreviated `"Previous CVD"` with footnote `CVD, cerebrovascular disease`, all-cause mortality):** Prints **`aHR = 0.35 (95% CI: 1.03–1.76), P = 0.027`**, **repeated verbatim in main Results prose** (*"patients with previous cerebrovascular disease had a lower risk for all-cause mortality (aHR, 0.35; 95% CI, 1.03–1.76)"*). The geometric mean of `[1.03, 1.76]` is **`1.346`**: substituting **`1.35`** gives Wald `z = 2.196, P = 0.0281` (matching `0.027`), whereas `0.35` lies outside its CI and yields Wald `P = 1.58e-14`. Adjacent `Respiratory mortality` for previous cerebrovascular disease is null (`0.94 [0.38–2.29], P = 0.895`), and `CHF` all-cause mortality is `1.66 (1.23–2.24), P < 0.001`.
  - **`s005.xls` `R19C3–C6` (`Underweight`, Model 2\*) — Wald sensitivity & conditional cross-model comparison:** Both `Respiratory mortality` (`1.89 [0.57–6.21], P < 0.001`; same-test Wald `P = 0.2961`) and `All-cause mortality` (`1.78 [1.16–2.72], P < 0.001`; same-test Wald `P = 0.00800`) print `P < 0.001`. Conditionally comparing the CCI-adjusted main **`Table 4` `Model 2*`** shows pairwise `Underweight` respiratory **`1.81 (0.55–5.88), P = 0.322`** (Wald `P = 0.3263`) and all-cause **`1.77 (1.16–2.70), P = 0.007`** (Wald `P = 0.00807`). Published summary tables alone cannot confirm the test procedure or cause behind `s005.xls` `R19C4` and `R19C6`.
- **Non-Wald context & clinical relevance:** Likelihood-ratio, score, and profile-likelihood tests are not observable from printed `aHR` and `95% CI` summaries and can diverge modestly from same-test Wald `P` values under sparse events — relevant to `s005.xls` `R14C5` liver disease (`2.35 [1.30–4.25], P < 0.001` vs Wald `0.00469`, `n = 30`, `0` BRC), `R17C5` `AE_1yr` (`1.56 [1.17–2.07]`, Wald `0.00225` vs Table 4 `P = 0.001`), and `R6C3` `Men` resp (`3.01 [1.52–5.94]`, Wald `0.00153` vs Table 4 `P = 0.001`). By contrast, `R11C5`'s `0.35` falls strictly outside its own printed `95% CI [1.03–1.76]`, reversing the stated direction for previous cerebrovascular disease in Results text; bronchiectasis overlap remains a non-significant mortality predictor (`1.17 [0.93–1.47]`).
- **`s004.xls` Period 1 BRC `141` vs `142` & `Table 1` `8,033` vs `8,034` (aggregate marginal differences only):** `Table 1` prints total `8,033` (`BRC = 141`, `non-BRC = 7,892`) and `s004.xls` `R3C5` prints header `141` (`141 + 7,892 = 8,033`), whereas `s003.xls` prints total `8,034` (`+1` marginals vs `Table 1`: `Normal BMI 2,597 vs 2,596`; `Men 3,446 vs 3,445`; `CCI 1 = 2,352 vs 2,351`), `Table 2` prints total `8,034` (`BRC` header `141`), and `s004.xls` prints total `8,034` with BRC strata summing to `142` (`112+29+1 = 142`, `85+28+29 = 142`, `142+7,892 = 8,034`). No individual-level attributes are inferred from marginal table differences. Separately, `Table 2` prints `ICU care: 12 (0.0)` (`12 / 8,034 = 0.149%`). Both truncation and ordinary rounding to one decimal yield 0.1%. This entry remains inconsistent.

---

## 2. `PMC9523419` — PSKC AD/Food Allergy & Childhood Asthma/AR (`PMID:36174996`, `DOI:10.4168/aair.2022.14.5.565`)

- **Metadata & corrections (`2026-12-28`):** *Allergy Asthma Immunol Res* 2022;14(5):565–577. OpenAlex `14` citations (diamond OA); PubMed XML `0` `CommentsCorrections`; CrossRef returned `HTTP 429`; publisher PDF URL returned a `1,730 B` JS shell; authoritative full text verified via PMC OA S3 `PMC9523419.1.xml` (`171,312 B`, `HTTP 200`).
- **Key new finding — `Current AR` `328` vs `338` AND header `+10` carryover (`508` vs `498`):**
  - `s002.xls` `R14C3` prints `No AD: 338/906 (36.2)` (`37.31%` actual), while main `Table 4` prints **`328/906 (36.2)`** (`36.20%` exact).
  - **All 9 crude 2×2 Woolf ORs** (`s002.xls`: `2.52, 1.71, 1.88`; main `Table 4`: `7.05, 2.13, 1.76, 1.71, 3.52, 1.80`) **match `ref = 328/906`**, NOT `338/906` (`2.41, 1.63, 1.80` in `s002.xls`; `6.72, 2.03, 1.68, 1.63, 3.36, 1.72` in `Table 4`).
  - **Header sum discrepancy:** Both `s002.xls` `R13` and main `Table 4` header print **`508 / 1,229 (41.3%)`**, which equals `338 + 53 + 70 + 47 = 508`. Using the OR-confirmed `328` gives **`498 / 1,229 (40.5%)`** (`+10` carryover in both tables; denominators sum cleanly to `1,229`).
- **Other checks:**
  - `s002.xls` `R7C4` (`Late-onset` bronchiolitis `< 3 yr`, `26/106` vs `220/1,085`): double-hyphen typography `1.29 (0.81–-2.06)`. Woolf 2×2 OR is `1.28 (0.80–2.04)` (diff `0.01–0.02`, consistent with rounding/logistic tolerance); exact Fisher `P = 0.3148` (null conclusion unchanged).
  - `s006.xls` `R14C3` (`SPT Molds`, `No AD`): prints `9/419 (2.3)` (`2.148%` actual). Numerator `9` is confirmed exact by both header sum (`9+1+1+2 = 13/594`, `2.2%`) and all 3 crude Woolf ORs (`0.91, 0.60, 2.02` vs `0.82, 0.54, 1.82` at `10/419`).
  - Clinical relevance: none of the `PMC9523419` discrepancies reverse primary conclusions (e.g., `EOP` vs `No AD` current AR Fisher `P = 3.58e-5`). Minor typo noted in `Table 2` (`"Late-onset onset with FA"`).

---

## 3. Citation-Reliance Audit (`citations_audit.csv`, `n = 14`)

All `14` PubMed-indexed citing papers returned by NCBI `elink` (`pubmed_pubmed_citedin`, `2026-12-28`) were audited:

- **`PMC8569023` (`7 / 7` PubMed citing papers verified in full-text PMC OA S3 XML, `HTTP 200`):** **`0 / 7` repeat** `"lower risk for all-cause mortality (aHR, 0.35; 95% CI, 1.03–1.76)"` or `R19C3` `1.89`. They cite `PMC8569023` for exacerbation risk, prevalence (`1.7%–37.6%`), comorbidity context, or `CCI` definition. (`OpenAlex` counts `13` total citing works; `6` non-PubMed/PMC works were not individually inspected.)
- **`PMC9523419` (`5 / 7` verified in full-text PMC OA S3 XML, `HTTP 200`; `2 / 7` paywalled PubMed abstract-only):** **`0 / 5` full texts** (and `0 / 2` abstracts) repeat `338/906`, `508/1,229`, `0.81–-2.06`, or `9/419 (2.3%)`. (`OpenAlex` counts `14` total citing works; `7` non-PubMed/PMC works were not individually inspected.)

*Neutrality note:* Summary-level verification documents discrepancies between printed estimates, confidence intervals, and totals without inferring intent or recovering participant-level records.
