# Independent Replication: `PMC4575194` (`pone.0138146.s003.xls`)

Access date: `2026-12-28`

Target article: Zheng et al., *Association between Air Pollutants and Asthma Emergency Room Visits and Hospital Admissions in Time Series Studies: A Systematic Review and Meta-Analysis*, *PLOS ONE* (2015), `PMID:26382947`, `DOI:10.1371/journal.pone.0138146`, <https://pmc.ncbi.nlm.nih.gov/articles/PMC4575194/>.

Source workbook: `pone.0138146.s003.xls` (`SHA-256: 54d2307bc63e811c42703678f292d02fd71c120fd250d51fe586c54eec126391`, `6` sheets: `CO`, `NO2`, `O3`, `PM2.5`, `PM10`, `SO2`), parsed strictly as static literal constants via `../../supplements/content/static_cells.py` (no macro execution or formula evaluation).

## 1. Pooling Method Reproduction (`recalculations.csv`)

The Methods state random-effects pooling in Stata 11.2, scaling single-pollutant effects to `+10 μg/m³` (`+1 mg/m³` for `CO`). Comparing DerSimonian-Laird (DL) pooling on the **linear scale** (`RR`, `ll`, `ul`, Stata `metan` without log transformation / `eform`) versus the **log scale** (`ln(RR)`, `ln(ul/ll) / 3.92`) demonstrates that the published Abstract and `Table 2` estimates match **linear-scale DL** to 3–4 decimal places across nearly all strata:

- `NO2` overall (`k = 66`): published `1.018 (1.014, 1.022), I² = 87.6%` vs linear DL **`1.0179 (1.0138, 1.0220), I² = 87.6%`** (log DL `1.0189, I² = 88.5%`).
- `PM2.5` overall (`k = 37`): published `1.023 (1.015, 1.031), I² = 82.8%` vs linear DL **`1.0230 (1.0150, 1.0310), I² = 82.8%`** (log DL `I² = 83.5%`).
- `PM10` overall (`k = 51`): published `1.010 (1.008, 1.013), I² = 69.1%` vs linear DL **`1.0100 (1.0080, 1.0130), I² = 69.1%`** (log DL `I² = 69.8%`).
- `CO` ERV (`k = 22`), `CO` adult (`k = 7`), `SO2` adult (`k = 15`), `SO2` elderly (`k = 9`), `SO2` cold (`k = 19`), `PM2.5` children (`k = 20`), `PM2.5` cold (`k = 13`), `NO2` warm (`k = 23`), and `NO2` cold (`k = 21`) all reproduce within `<= 0.001` on the linear scale.
- **Additional `Table 2` transcription mismatch (`CO` children):** `s003.xls` `CO` `children subgroup analyse` (`R3–R30`, `k = 28`) gives linear DL `1.0687 (1.0458, 1.0916), I² = 83.7%` (log DL `1.0920`), whereas published `Table 2` prints **`k = 29, 1.018 (1.013, 1.023), I² = 70%`** — the exact same `RR (95% CI)` string printed in the adjacent `NO2` children column (`k = 39, 1.018 [1.013, 1.023], I² = 87%`).
- **Linear-scale `metan` side effect:** pooling `RR`, `ll`, and `ul` linearly forces symmetric intervals and down- or up-weights studies with asymmetric CIs relative to log-scale inverse-variance pooling (`CO` overall: linear DL `1.0482` vs log DL `1.0603` vs published `1.045`).

## 2. Priority Primary-Source Traces (`primary_trace.csv`)

- **`Lavigne E (2010; published 2012)`** (`PMID:22338320`, `PMC6974053`; S3 XML HTTP `404` = absent from public OA S3 bucket, not paywalled; PMC HTML HTTP `200` without embedded result tables):
  - All sibling `Lavigne` `SO2` rows in `s003.xls` invert cleanly with linear factor `0.45` (`Δ_orig / Δ_std = 4.5 / 10`) to exact 2-decimal ratios (`1.044 -> 1.02`, `0.933 -> 0.97`, `1.089 -> 1.04`, `1.222 -> 1.10`, `0.978 -> 0.99`, `1.244 -> 1.11`, `1.289 -> 1.13`). By contrast, `SO2` elderly `R63C21:C23` (`1.277 [0.911, 1.289]`, `36.1×` log asymmetry) inverts to **`1.1246`** (non-2-decimal) inside `[0.96, 1.13]`, consistent with an extraction typo carried through linear scaling.
  - `NO2` children `R23C21:C23` (`1.055 [0.945, 1.055]`, `high` strict-containment flag) is symmetric around `1.000` (`±0.055`) and scales linearly by `10 / 9.1 (~1.099)` from `~1.05 [0.95, 1.05]`.
  - `SO2` adult `R48C21:C23` (`1.000 [0.978, 1.244]`) inverts to `1.00 [0.99, 1.11]` (linear midpoint `1.05`).
- **`Yamazaki S (2009)`** (`PMID:19398846`, `PMC3924139`; S3 XML HTTP `200`; detailed tables embedded as figures):
  - `PM2.5` `R16C19:C21` (children) and `R10C25:C27` (cold season): **`1.0 [1.0, 1.05]`** reflect `rounded_1.0_boundary` at 2 decimals in native `10 μg/m³` units (consistent with the article Results text reporting weak/null `PM2.5` associations in those strata).
  - `O3` `R36C3:C5` (`1.009 [1.005, 1.110]`, `24.0×` log asymmetry) shows a likely upper-bound digit error (Results text reports `O3` per `10 ppb`, e.g., `1.16 [1.00–1.33]`).
- **`Cassino C (1999)`** (`PMID:10351917`; abstract only, `AJRCCM` full text not open access):
  - `CO` `R40C20:C22` (**adult** subgroup `k = 7`, not children; `1.0 [0.998, 2.523]`, `462.3×` log asymmetry) reflects either a rounded `1.00` point estimate or a shifted/misplaced upper bound. The abstract reports `O3` results only.
- **Additional high-weight / extreme-asymmetry rows:** `Lin M (FL) (2004)` (`PMID:14742290`, abstract reports no significantly positive `CO` association), `Ito K (2007)` (`PMID:18079764`, abstract only — notably `SO2` cold `1.058 [1.005, 1.060]`, `27.2×` asymmetry), `Chew FT (1999)` (`PMID:10371090`), `Walters S (1994)` (`PMID:8128402`, `PMC474324`, S3 HTTP `404`, HTML HTTP `200` scanned PDF/image layout), and `Wong TW (1999)` (`PMID:10658547`).

## 3. Consequential vs Negligible Sensitivity Impacts (`recalculations.csv`)

- **Consequential (`2` strata):**
  1. **`SO2` elderly (`k = 9`):** dropping `Lavigne E 2010` `R63` (`1.277 [0.911, 1.289]`, `1.07%` linear weight) shifts pooled linear DL **`1.0245 (1.0048, 1.0442) -> 1.0164 (1.0044, 1.0284)`** (`Δ = −0.0081`) and collapses **`I²` from `24.8%` to `0.0%`**.
  2. **`SO2` cold season (`k = 19`):** dropping `Ito K 2007` `R12` (`1.058 [1.005, 1.060]`, `6.59%` linear weight) + `Walters S (C) 1994` `R19` (`1.012 [1.000, 1.345]`, `0.34%` weight) shifts pooled linear DL from statistically significant **`1.0118 (1.0017, 1.0220)`** to non-significant **`1.0078 (0.9984, 1.0172)`** (`Δ = −0.0040`, crossing `1.0`).
- **Additional `Table 2` mismatch (`1` stratum):** `CO` children prints `1.018 (1.013, 1.023)` (matching `NO2` children) vs `s003.xls` `1.0687 (1.0458, 1.0916)`.
- **Moderate same-direction shifts (`2` strata):** `NO2` cold season (`−Ito R12`: `1.0263 -> 1.0292`, `Δ = +0.0029`) and `PM2.5` warm season (`−Ito R27`: `1.0276 -> 1.0228`, `Δ = −0.0048`); both remain strongly significant.
- **Negligible (`<= 0.0019` shift, unchanged conclusions):** `Lavigne` `NO2` children `R23` (`0.71%` wt, `Δ = 0.0000`), `Cassino` `CO` adult `R40` (`0.29%` wt, `Δ = +0.0003`), `Yamazaki` `O3` overall `R36` + `Wong` `R44` (`0.21%` wt, `Δ = 0.0000`), `Yamazaki` `O3` ERV `R27` (`0.31%` wt, `Δ = 0.0000`), `Yamazaki` `PM2.5` children `R16` (`6.88%` wt, `Δ = +0.0019`) and cold `R10` (`6.14%` wt, `Δ = +0.0004`), `Lin M (FL)` `CO` overall `R14` (`0.97%` wt, `Δ = −0.0012`), `Chew` `NO2` overall `R15` (`1.04%` wt, `Δ = +0.0002`), and `SO2` adult/warm (`Δ <= +0.0003`).

## 4. Notices and Citation Status (`notices_check.csv`, `2026-12-28`)

- CrossRef (`HTTP 200`), OpenAlex (`HTTP 200`), and PubMed `CommentsCorrectionsList` returned **`0` retractions, errata, or expressions of concern** across `PMC4575194` (`401` CrossRef / `530` OpenAlex citations) and all `10` checked priority primary studies.

## 5. Limits

- Full tabular primary PDFs were not openly accessible via PMC OA S3 XML for `Lavigne 2012` (tables omitted from PMC HTML), `Yamazaki 2009` (tables embedded as figures), `Walters 1994` (image scan), `Cassino 1999`, `Lin 2004`, `Ito 2007`, `Chew 1999`, `Jalaludin 2008`, and `Wong 1999` (abstract-only). Primary-value reconstructions from linear inverse scaling are labeled accordingly.
- No inference about intent is made.

## Reproduction

```bash
python3 -B check_pollution_review.py
```
