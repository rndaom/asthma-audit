# Emergency visits and hospitalizations in a Korean asthma cohort

Access date: **2026-12-28**. Target article: *Real-world Treatment Patterns, Outcomes, and Healthcare Resource Utilization in Newly Treated Korean Patients With Asthma: A Retrospective Cohort Study* (*Allergy, Asthma & Immunology Research*, 2022; `PMID:35255539`, `PMC8914610`, `DOI:10.4168/aair.2022.14.2.220`). Raw downloaded XML/JSON metadata are cached exclusively in `scratch/` (ignored via `.gitignore`). Sibling Excel workbooks (`s003.xls`–`s006.xls`) were read statically from `research/supplements/batch6000/scratch/files/` via `research/supplements/content/static_cells.py` with zero edits, macros, or formula evaluation.

## Notice and Correction Status (`2026-12-28`)

- **PubMed (`PMID:35255539`):** `0` `CommentsCorrections` entries.
- **CrossRef (`10.4168/aair.2022.14.2.220`, HTTP `200`):** `update-to = None`, `updated-by = None`, `is-referenced-by-count = 6`.
- **OpenAlex (`W4214837398`, HTTP `200`):** `is_retracted = False`, `cited_by_count = 7`.

## Why Rows `21` and `24` Appeared to Violate the Convex Hull

Static screening of `aair-14-220-s003.xls` (*Supplementary Table S2: Descriptive statistics of HRU, inhaled versus oral asthma maintenance medication users\**) flagged three `Total` means lying strictly below both stratified subgroups (`≥ 3` and `< 3` secondary/tertiary care visits per year):

| Cell(s) | Outcome (`per person-year, mean ± SE`) | Arm | Total | `≥ 3` visits | `< 3` visits | `n`-weighted mean (`Δ`) | `PY`-weighted mean (`Δ`) | `SE(Total)` lower bound from `≥3`/`<3` vs printed |
|---|---|---|---:|---:|---:|---:|---:|---|
| `R21C4,6,8` | Asthma-related ER visits | Inhaled | `0.04 ± 0.00` | `0.11 ± 0.02` | `0.09 ± 0.27` | `0.092` (`+0.052`) | `0.094` (`+0.054`) | `≥ 0.238` vs **`0.00`** |
| `R21C5,7,9` | Asthma-related ER visits | Oral | `0.06 ± 0.02` | `0.12 ± 0.04` | `0.22 ± 0.50` | `0.208` (`+0.148`) | `0.205` (`+0.145`) | `≥ 0.439` vs **`0.02`** |
| `R24C5,7,9` | Asthma-related hospitalizations | Oral | `0.21 ± 0.05` | `0.47 ± 0.10` | `0.31 ± 0.16` | `0.329` (`+0.119`) | `0.334` (`+0.124`) | `≥ 0.141` vs **`0.05`** |

Note that `R24` Inhaled (`0.06 ± 0.00` vs `0.19 ± 0.02` and `0.03 ± 0.00`) is within the convex hull and matches `PY`-weighting (`0.059` vs `0.06`, `Δ = −0.001`).

## Hypotheses Tested (`hypotheses_audit.csv`, `s003_audit.csv`)

1. **`H1` — Excluded non-user stratum or `≥ 1` event subset (`refuted`):**
   - `s003.xls` `R02:R03` and main `Table 4` partition all `37,868` patients with zero missing strata (`1,198 + 8,785 = 9,983` Inhaled; `3,386 + 24,499 = 27,885` Oral; `4,584 + 33,284 = 37,868`).
   - `Table 4` person-years sum identically (`748.35 + 3,356.47 = 4,104.82`; `2,158.41 + 12,333.34 = 14,491.75`).
   - All `6` `Had ≥ 1` event rows (`R06`, `R09`, `R12`, `R17`, `R20`, `R23`) sum identically across `≥ 3` + `< 3` = `Total` (e.g., `R20`: `59 + 74 = 133`, `174 + 128 = 302`; `R23`: `112 + 111 = 223`, `563 + 473 = 1,036`), and all percentages match within `±0.005 pp`. Printed rates (`0.03`–`0.47`) are well below `1.0`.
2. **`H2` — Variable denominator weighting (`refuted_as_sole_explanation`):**
   - Main `Table 4` raw Poisson rates match `events / Sum_PY × 1,000` within rounding across `6/6` rows (`max |Δ| = 0.0039`).
   - In `s003.xls`, weighting by `n`, `Sum_PY`, or `Had ≥ 1` counts reconciles `R07`, `R10`, `R13`, `R18`, and `R24` Inhaled (`PY`), and event-count weighting reconciles duration rows `R14`/`R25` within `0.17` days — but **none** reconcile `R21` Inhaled, `R21` Oral, or `R24` Oral.
   - Implied `< 3` means required to preserve `Total` yield `Inh/Orl` ratios (`R21: 0.493` by `PY`, `R24: 0.189` by `PY`) that diverge from main `Table 5` unadjusted IRRs (`0.44` and `0.11`).
3. **Model estimation is a plausible explanation.** The statistical methods describe negative binomial regression and a zero-inflated variant for emergency visits and admissions. Separate models for the full cohort and each subgroup need not give totals between the two subgroup estimates. The workbook calls these estimates means with standard errors, without specifying the calculation.
4. **Short follow-up alone cannot explain the simple-average discrepancy.** If the rows were unweighted means of individual rates with conventional sample standard errors and the indicated complete groups, the reported subgroup variation would require larger standard errors for the overall groups, even before accounting for between-group variation.
5. **Rounding alone is insufficient for an arithmetic mean.** Each of the three reported totals lies below both subgroup means even allowing half of the last printed digit. Interpreting a standard error as a standard deviation would leave the means unchanged.
6. **The source of the estimates remains open.** The data provided do not identify the parameters used in the workbook, their covariance, or which rates are marginal predictions. The workbook could reflect fitted rates. Reporting problems remain possible.

## Can all the displayed numbers agree?

The [18 unadjusted ratios in Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8914610/#T5) are consistent with dividing the corresponding rates in the supplement after rounding. The rougher check using the printed confidence limits as exact inputs placed 12 of 18 derived standard errors within the bands from the supplement. It ignored rounding of the confidence limits themselves.

A [joint calculation](joint_check.py) tests each row with all the printed values allowed to vary inside their rounding ranges. It assumes a two-sided normal test on the log ratio with a symmetric 95% interval on that scale. With x equal to minus the log of the rate ratio and y its standard error, the log limits are −x ± 1.96y. The probability fixes a range for x/y. The script intersects those constraints, then checks both rates and both standard errors. It recomputes the displayed numbers from [one constructed example per comparison](joint_examples.csv).

- For 17 of 18 comparisons, an example works with zero correlation between the log-rate estimates.
- The remaining comparison concerns emergency visits in the subgroup labeled <3. With independent estimates the supplement implies a log-ratio standard error of at least 3.55. The confidence limits in Table 5 imply about 0.92, even allowing for rounding. One possible reconciliation uses rates of 0.09489 and 0.21525 and a correlation of about 0.959. This yields a ratio of 0.441, limits of 0.0747 and 2.6015, and p = 0.3658, all compatible with the table. Both groups had zero events for over 99% of patients. The separately adjusted ratio was listed as not estimable.
- These are examples of mathematical compatibility. The correlation is hypothetical. The calculations neither reproduce the study’s fitted models nor establish that a single shared model produced all rows. The three raw-mean flags should remain conditional. No change to a treatment conclusion follows from this check.

## Reproduction

Standalone (zero `scratch/` dependency; runs cleanly in an isolated copy of this directory):

```bash
python3 -B check_emergency_rates.py --out "$(mktemp -d)"
```

When run inside the repository with `research/supplements/batch6000/scratch/files/398_PMC8914610_aair-14-220-s003.xls` and `scratch/PMC8914610.1.xml` present, the script additionally cross-checks its embedded literal inputs against both cached files read-only.

Run `python -B joint_check.py` after the first calculation to regenerate the rounding examples.
