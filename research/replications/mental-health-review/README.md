# Replication and Source Audit of `PMC12133172` (Asthma Status and Suicidal Behavior Risk)

**Access date:** 2026-12-28
**Target review:** *PLOS One* 2025; `PMC12133172` (`PMID:40460338`, `DOI:10.1371/journal.pone.0325150`), *"Asthma status and suicidal behavior risk: A meta-analysis of cohort studies"* (12 included studies, 19 plotted rows across Figs 2 and 3; `S2 File` workbook `pone.0325150.s002.xls`).
**Scope:** Independent replication of Figs 2 (`pone.0325150.g002.jpg`) and 3 (`pone.0325150.g003.jpg`), primary-source tracing of all 12 included studies (4 open-access PMC full texts, 8 PubMed XML + CrossRef records), overlap/metric/exposure/outcome audit, correction/citation check, and sensitivity recalculations.
**Files:** [recalc_pmc12133172.py](recalc_pmc12133172.py), [primary_trace.csv](primary_trace.csv), [recalculations.csv](recalculations.csv), [citations_and_notices.csv](citations_and_notices.csv).

## 1. Exact Reproduction of Published Forest Plots and Workbook Masking

Sheet 4 of `pone.0325150.s002.xls` lists the pooling command in A1. Column J calculates the standard error as the difference between the log upper and log lower limits divided by 3.92. The replication script uses twice the normal critical value (approximately 3.919928). Both divisors give the same two-decimal overall estimates under DerSimonian–Laird (DL) pooling for Figures 2 and 3. Recomputing directly from `Sheet 4` reproduces **every plotted estimate, CI, `I²`, and study weight** in both `pone.0325150.g002.jpg` and `pone.0325150.g003.jpg` to the printed decimal place (`R01–R08` in [recalculations.csv](recalculations.csv)):

- **Fig 2 (`Current asthma`, 9 rows):** Overall `1.62 (1.38, 1.88)`, `I² = 74.3%`; Mortality `1.58 (1.26, 1.98)`, `I² = 82.1%`; Ideation `1.69 (1.10, 2.59)`, `I² = 72.8%`; Attempt `2.27 (1.33, 3.89)`, `I² = 24.3%`.
- **Fig 3 (`Asthma history`, 10 rows):** Overall `1.43 (1.12, 1.83)`, `I² = 91.0%`; Mortality `1.87 (1.64, 2.14)`, `I² = 12.5%`; Ideation `1.04 (0.86, 1.25)`; Attempt `1.20 (0.86, 1.67)`, `I² = 79.8%`.

The plots use the width of each log interval and center it on the log estimate. This makes two unusual inputs difficult to spot. One estimate falls outside its interval and another equals its lower limit.

| Study / row | `s002.xls` (`Sheet 3` & `4`) | Published plot | Primary source |
| --- | --- | --- | --- |
| `Hoffman 2022` (`F2-05`, SI) | `1.28 (0.99, 1.26)` (`OR > Up-CI`) | `g002.jpg`: **`1.28 (1.13, 1.44)`** (`19.46%` wt) | `PMC9775696` Table 3 Model 3: **`1.28 (0.99, 1.66), p = 0.066`** (NS) |
| `Singhal 2014` (`F3-03`, Mortality) | `1.85 (1.85, 1.90)` (`Low-CI == OR`) | `g003.jpg`: **`1.85 (1.83, 1.87)`** (`15.19%` overall wt; **`83.56%`** of Mortality subgroup DL wt) | `PMC4023515` Table 2 **self-harm**: `1.8 (1.8–1.9)`; Table 4 **death from suicide**: **`1.2 (1.1–1.3)`** |

## 2. Primary-Source Findings Across All 12 Studies (`20` rows in [primary_trace.csv](primary_trace.csv))

1. **Singhal 2014** ([primary article](https://pmc.ncbi.nlm.nih.gov/articles/PMC4023515/)). The asthma hospital cohort numbered 2,500,814. Review Table 1 lists 31,700 as its size and 662 as the event count. The first number matches the self-harm count in primary Table 2 and the second matches deaths from suicide in Table 4. The workbook estimate 1.85 resembles the self-harm rate ratio of 1.8, but its origin is unclear. Table 4 gives 1.2 (1.1–1.3) for death from suicide, with other hospital patients as the reference group.
   - The four mortality rows account for 38.11% of Figure 3’s displayed weight. Singhal’s 15.19% amounts to 39.9% of that share. Refitting those four rows separately changes the estimated between-study variance and gives Singhal 83.56% of the weight in the mortality analysis.
2. **Wrong exposure and wrong outcome (`Crawford 2015`, `PMC4326175`, Glasgow Alumni 1948–1968 traced to 2012, `n = 11,463`, `32` suicide deaths total, `1` death in asthma):** The study measured **death from suicide only** (no suicide-attempt endpoint). Fig 3 enters:
   - `Table 2` **`"Family history of atopy (with or without atopy themselves)"`** (`n = 693`, `6` suicides, **`HR = 4.25 [1.73, 10.44]`**) into **`Asthma history → Suicide mortality`** (not asthma, and not participant diagnosis; Table 2 `"Family history of asthma"` is `2.44 [0.74, 8.06]`).
   - `Table 1` `"Asthma (with or without atopy)"` (**`HR = 0.92 [0.13, 6.73]`**, `1` death from suicide) into **`Asthma history → Suicide attempt`**.
3. **Wrong comparator (`Schumock 2012`, `PMID:22698520`, LifeLink nested case-control, `344` SA cases / `3,438` controls):** Conducted **entirely within asthmatic patients**, comparing **current LTMA users vs never-users** (`aOR = 0.70 [0.36, 1.39]`), not asthma vs non-asthma. Fig 3 pools it in `Asthma history → Suicide attempt` (`7.00%` weight).
4. **Corrupted CI + exposure mismatch (`Hoffman 2022`, `PMC9775696`, US ABCD Study, `n = 11,876`, baseline 9–12y to 2y):** Beyond the `1.66 → 1.26` upper-CI typo in `F2-05`, both `F2-05` and `F2-08` map `"history of asthma attack"` (`medhx_6l`, `n = 927`, including `33` participants without asthma history) as `"Current asthma"`.
5. **Possible overlap between Taiwan school cohorts (`Chen 2024`, `PMID:39182318` & `Kuo 2010`, `PMID:20634368`):** The reports share investigators, exposure definitions and a baseline age range of `11–16` years (`Kuo`: `n = 162,766`, 1995–1996 to Dec 2007; `Chen`: `n = 153,526`, 123 schools, followed to 2015). Figures 2 and 3 each include both reports. The abstracts cannot establish whether participants overlap. Note also that `Kuo 2010`'s abstract reports `aHR = 2.26 (1.43–3.58)` (current) and `1.76 (0.90–3.43)` (previous) vs workbook `2.51 (1.61–3.93)` and `1.91 (0.98–3.71)` (full text unavailable for comparison).
6. **Within-figure double counting:** `Hoffman 2022` and `Goodwin 2005` are each pooled twice in Fig 2 (`SI` + `SA`); `Hoffman 2022` and `Crawford 2015` are each pooled twice in Fig 3.
7. **Other design, labeling, and citation discrepancies:**
   - `Huh 2021` (`PMID:33418459`): abstract describes a cross-sectional KNHANES logistic regression (`n = 16,059`, `OR = 2.10 [1.42–3.11]`), whereas review Table 1 calls it a 4-year prospective cohort (`n = 830`, `63` events).
   - `Kim 2024` (`PMID:39608752`, Epub Nov 2024, print *JACI Pract* Mar 2025): Fig 2 matches the abstract's overall `aHR = 1.26 (1.19–1.33)`. The unplotted `Sheet 3` row `Non-obese` (`1.37 [1.27, 1.64]`) reproduces an asymmetry verbatim from the primary abstract (`S3-KIM-NO`).
   - `Crump 2014` (`PMID:23611178`): Swedish national cohort (`7,140,589` adults, 2001–2008); review Table 1 lists Country as `USA`.
   - `Goodwin 2005` (`PMC1449246`, Table 4): matches `s002.xls` verbatim; Wave 2 outcome follow-up is `1981 → 1982` (~1 year), though Table 1 lists `13 years`.
   - `Bolton 2015` (`PMID:25032807`) and `Christiansen 2012` (`PMID:20947873`): matched/nested case-control designs; exact asthma-specific ORs are behind closed publisher full texts (`2026-12-28`).
   - [Bolton](https://pubmed.ncbi.nlm.nih.gov/25032807/) reports 2,100 deaths and 6,300 controls. Their sum matches the 8,400 in review Table 1. Figure 3 places this study under attempts, for which the abstract reports 8,641 cases and 25,923 controls. For [Schumock](https://pubmed.ncbi.nlm.nih.gov/22698520/), the 3,438 in review Table 1 matches the controls alone. The abstract reports 344 additional cases. Neither check identifies which participants contributed to an adjusted estimate.
   - **Metric mixing:** `OR`, `aOR`, `HR`, `aHR`, and `RR` are pooled directly as `"RR"` without conversion.
   - **Bibliography mismatch:** Discussion cites *"A 2021 meta-analysis by Moitra et al. [43]"* while Reference `[43]` in the XML bibliography is *Rønnstad et al. 2018* (*JAAD*, atopic dermatitis).

## 3. Key Sensitivity Results ([recalculations.csv](recalculations.csv))

The REML intervals shown here use a modified Knapp–Hartung adjustment (columns `hksj_lo` and `hksj_hi`). For two or more rows, the script uses a t critical value with k − 1 degrees of freedom and floors the residual variance multiplier at one. Prediction intervals use the unadjusted REML standard error, the estimated between-study variance and k − 2 degrees of freedom. In R06, REML estimates zero between-study variance, giving greater influence to the narrow Singhal interval.

| ID | Analysis | `k` | DL `RR [95% CI]` | `I²` | REML with modified KH `[95% CI]` | 95% PI |
| --- | --- | ---: | --- | ---: | --- | --- |
| `R01` | Fig 2 Overall (printed) | 9 | `1.615 [1.385, 1.884]` | 74.3% | `1.673 [1.342, 2.085]` | `[0.95, 2.95]` |
| `S02` | Fig 2 Overall — Hoffman SI CI fixed (`0.99–1.66`; wt `19.46% → 14.38%`) | 9 | `1.677 [1.399, 2.011]` | 74.0% | `1.683 [1.352, 2.095]` | `[0.97, 2.91]` |
| `S06` | Fig 2 Overall — 1 row/cohort (SI; drop Kuo) | 6 | `1.501 [1.272, 1.772]` | 69.1% | `1.498 [1.209, 1.855]` | `[0.94, 2.40]` |
| `S07` | Fig 2 Overall — 1 row/cohort (SA; drop Kuo) | 6 | `1.646 [1.337, 2.027]` | 76.3% | `1.636 [1.248, 2.145]` | `[0.90, 2.96]` |
| `S08` | Fig 2 Overall — excl. cross-sectional Huh 2021 (1 row/cohort, SI) | 5 | `1.424 [1.225, 1.655]` | 62.1% | `1.418 [1.160, 1.734]` | `[0.93, 2.17]` |
| `S03` | Fig 2 Mortality — assume Taiwan overlap (keep Chen abs, drop Kuo) | 3 | `1.441 [1.192, 1.740]` | 76.6% | `1.436 [0.969, 2.127]` | `[0.19, 11.09]` |
| `R06` | Fig 3 Mortality (printed) | 4 | `1.872 [1.636, 2.143]` | 12.5% | `1.850 [1.808, 1.894]` | `[1.80, 1.91]` |
| `S10` | Fig 3 Mortality — Singhal Table 4 fix (`1.2 [1.1–1.3]`; wt `83.56% → 37.42%`) | 4 | `1.744 [1.138, 2.672]` | 75.2% | `1.757 [0.826, 3.736]` | `[0.27, 11.26]` |
| `S11` | Fig 3 Mortality — Singhal T4 + Crawford T1 (`0.92`, replacing atopy `4.25`) | 4 | `1.392 [1.069, 1.811]` | 38.5% | `1.412 [0.879, 2.269]` | `[0.49, 4.07]` |
| `S12` | Fig 3 Mortality — sensitivity (Chen abs + Singhal T4 + Crawford T1, drop Kuo) | 3 | `1.322 [1.017, 1.718]` | 37.1% | `1.342 [0.677, 2.660]` | `[0.06, 32.19]` |
| `S13` | Fig 3 Mortality — alternative (Kuo abs `1.76` + Singhal T4 + Crawford T1) | 3 | `1.206 [1.111, 1.311]` | 0.0% | `1.212 [0.943, 1.557]` | `[0.49, 3.00]` |
| `R05` | Fig 3 Overall (printed) | 10 | `1.433 [1.123, 1.827]` | 91.0% | `1.430 [1.072, 1.908]` | `[0.68, 3.00]` |
| `S15` | Fig 3 Overall — Singhal Table 4 fix only | 10 | `1.309 [1.101, 1.555]` | 74.7% | `1.323 [1.018, 1.720]` | `[0.72, 2.44]` |
| `S16` | Fig 3 Overall — 1 row/cohort (keep Hoffman SA) | 6 | `1.326 [1.099, 1.599]` | 75.8% | `1.329 [1.021, 1.729]` | `[0.72, 2.46]` |
| `S17` | Fig 3 Overall — 1 row/cohort (keep Hoffman SI) | 6 | `1.261 [1.055, 1.507]` | 78.8% | `1.267 [0.965, 1.662]` | `[0.65, 2.46]` |
| `S14` | Fig 3 Attempt — drop Crawford (`0.92`) & Schumock (`0.70`) | 3 | `1.321 [0.925, 1.887]` | 87.9% | `1.321 [0.665, 2.621]` | `[0.03, 55.68]` |

### Qualification of Published Conclusions

- **Asthma history and suicide mortality.** The published summary is 1.87 (1.64–2.14). Substituting the mortality estimate for personal asthma from each of Singhal and Crawford and retaining just one Taiwan report gives 1.32 (1.02–1.72) with Chen or 1.21 (1.11–1.31) with Kuo under DL. The modified Knapp–Hartung intervals with REML include one in both scenarios. These are sensitivity analyses. The three estimates differ in comparison groups, adjustment and effect measures. Neither scenario establishes a single corrected risk.
- **Current asthma → suicidal behaviors (`R01` → `S02–S09`):** Positive point-estimate direction persists across overall sensitivity analyses (`DL 1.42–1.68`, `REML with modified KH` lower bounds `1.16–1.35`), though all 95% prediction intervals cross `1.0` (`[0.90, 2.96]`), `S03` mortality `REML with modified KH` crosses `1.0` (`[0.97, 2.13]`), and `S09` ideation without cross-sectional `Huh 2021` crosses `1.0` (`DL 1.52 [0.89, 2.58]`).

## 4. Notices, Citations, and Access Limits ([citations_and_notices.csv](citations_and_notices.csv))

- As of `2026-12-28`, `PMC12133172` (`PMID:40460338`) has **no correction, expression of concern, or retraction** in PubMed, CrossRef (`update-to/updated-by: None`, `is-referenced-by-count = 2`), or OpenAlex (`is_retracted: False`, `cited_by_count = 4`); PubMed `citedin` returns `0`. The OpenAlex citing-works listing returned `HTTP 429` on `2026-12-28`.
- Across the 12 primary studies, **0** corrections/retractions appear in PubMed or CrossRef (`Kuo 2010` carries `CommentIn: PMID 20826851`).
- Closed full texts (`8/12` primary studies) were audited from PubMed XML and CrossRef metadata only; unprinted exact numbers in `Crump 2014`, `Bolton 2015`, `Christiansen 2012`, and the model selection for `Kuo 2010` remain unverified directly.

## 5. Reproducibility

Run the standalone stdlib script from a clean copy with no `scratch/` directory:

```bash
python3 -B research/replications/mental-health-review/recalc_pmc12133172.py
```
