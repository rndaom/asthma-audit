# Independent Replication: `direct-asthma-multiflag-2` (`5` PMC `.1.xml` Targets)

Access date: `2026-12-28`

All five `.1.xml` files were reused from local verified caches with **5/5 exact SHA-256 matches** against `research/fulltext/direct/files.csv` and are sole `v1` records in `research/discovery/pmc/versions.csv`. `PMC9242478` lists `4` `other` supplementary objects and `PMC9715628` lists `4` `other` + `2` `table` supplementary objects in `research/supplements/objects.csv`; the other three list none.

| PMCID | PMID | DOI | Journal (Year) | Bytes | `.1.xml` SHA-256 (prefix) |
| --- | --- | --- | --- | ---: | --- |
| `PMC11589639.1` | `39606605` | `10.5114/ada.2024.143542` | *Adv Dermatol Allergol* (2024) | `53,658` | `149fa8968808` |
| `PMC12163962.1` | `40521067` | `10.5114/ada.2024.145208` | *Adv Dermatol Allergol* (2024) | `64,736` | `ba2b1e9b85f8` |
| `PMC9242478.1` | `35767577` | `10.1371/journal.pone.0270680` | *PLoS One* (2022) | `147,806` | `c165fb67b15d` |
| `PMC9715628.1` | `36456559` | `10.1038/s41467-022-35088-6` | *Nat Commun* (2022) | `129,965` | `08e56ca99d80` |
| `PMC11304893.1` | `39110093` | `10.1002/iid3.1357` | *Immun Inflamm Dis* (2024) | `117,288` | `0380f990fc5a` |

## 1. Deliverables

- [check_direct_asthma_multiflag_2.py](check_direct_asthma_multiflag_2.py): standalone Python 3 stdlib script embedding verbatim aggregate inputs extracted on `2026-12-28`; reproduces all three CSVs byte-identically in an isolated temporary directory without external files.
- [table_checks.csv](table_checks.csv): `35` rows (`11` columns) covering all flagged cells across the five studies plus additional `Table 1`, `Tables 2–3`, and prose checks.
- [alternative_explanations.csv](alternative_explanations.csv): `5` rows (`8` columns) testing `χ²`/`F`/`t` mappings, `Exp(B)` and `B`-in-`SE` hypotheses, log-Wald vs printed CIs, implied denominators, and R naive vs robust `coxph` standard errors.
- [notices_and_citations.csv](notices_and_citations.csv): `42` rows (`17` columns): `5` target notice summaries and `37` PubMed-linked citing records checked via PubMed abstracts and `16` PMC OA S3 XMLs.

## 2. Study-by-Study Findings

1. **`PMC11589639.1` (`PMID:39606605`, *Adv Dermatol Allergol* 2024):**
   - **Overlap with `research/abstracts/`:** Listed in `research/abstracts/crosswalk.csv:287` (`probabilities`, `PRB-002`, `confirmed_material_in_primary`), `research/abstracts/probabilities/README.md:7`, and `research/abstracts/probabilities/followup.csv:18–19` (`r_outside`, `unresolved`, `six_correlations`). None of the other four targets appear in `research/abstracts/`.
   - All six pairwise correlations in `Tables 1–3` (and repeated in Abstract/Results prose) exceed `1.0`: `IL-4 vs INF-γ` `r = 15.621 (P = 0.002)`, `IL-4 vs IL-15` `r = 9.581 (P = 0.008)`, `IL-4 vs IL-33` `r = 4.027 (P = 0.074)`, `INF-γ vs IL-15` `r = 17.316 (P = 0.000)`, `INF-γ vs IL-33` `r = 2.811 (P = 0.083)`, and `IL-15 vs IL-33` `r = 4.137 (P = 0.067)`. Although `P` decreases monotonically with the printed value, none of `χ²(df = 1–4)`, `F(1, 48)`, `F(1, 148)`, or `t(48)` reproduce all six `P`-values. Results prose also writes `"IL-33 level was not significantly correlated with the IL-33 level (r = 4.027, p = 0.074)"`.

2. **`PMC12163962.1` (`PMID:40521067`, *Adv Dermatol Allergol* 2024):**
   - **`Table 3` column mislabeling + `B` pasted in `SE`:** All `5/5` rows print the exponentiated odds ratio **`Exp(B)`** under the column heading **`b`** (`Smoking 3.091`, `Diabetes 4.874`, `BSAs ≥2w 56.021`, `Corticosteroids ≥3w 31.518`, `Serum albumin 267.473`), matching `√(LL × UL)` to `0.000–0.002`. Using `SE_ci = ln(UL / LL) / (2 × 1.96)`, **`Wald = (ln[b] / SE_ci)²` and `P` match all `5/5` printed rows to `0.000–0.001`**. Additionally, rows `R2` (`1.177`) and `R6` (`1.926`) print the exact `SE(B)`, whereas rows **`R3` (`1.584`), `R4` (`4.026`), and `R5` (`3.451`) print `B = ln(OR)`** (`1.584`, `4.026`, `3.451`) in the `SE` column. The underlying logistic regression results are internally consistent.

3. **`PMC9242478.1` (`PMID:35767577`, *PLoS One* 2022):**
   - **`Table 4` (all `12` rows):** `exp(B)` matches printed `OR` closely (`±0.03`). However, **`Wald P` computed from `(B / SE)²` disagrees with printed `P` on `11/12` rows** (only `Age` matches: `0.6602` vs `0.661`), e.g., `Hospitalization` `P = 0.0380` vs printed `0.010` and `Asthma severity` `P = 0.0435` vs `0.011`. Every printed `95% CI` also fails `exp(B ± 1.96 × SE)` — far narrower on high-SE rows (`Hospitalization`: `2.77–3.94` vs `1.07–10.72`; `Asthma severity`: `2.41–3.61` vs `1.03–8.57`) and wider on `Duration of Asthma` (`0.44–1.68` vs `0.89–1.33`).
   - **`Table 1` additional catches:** `Father's education` sums to `67` (vs `47` Controlled) and `65` (vs `85` Uncontrolled), reflecting `20` shifted observations; `Age` Controlled sums to `48` (vs `47`); `Systemic steroids` prints `45 (26.51%)` (`45/132 = 34.09%`; `35/132 = 26.52%`); `ICS` sums `30 + 55 = 85` (vs printed `88`).

4. **`PMC9715628.1` (`PMID:36456559`, *Nat Commun* 2022):**
   - **`Table 1` percentage mismatches (descriptive only; AUC models unaffected):** `EVA-PR Asthma` `236/481 (48.9%)` vs `49.06%` (`−0.16` pp, implied `n = 482.6`); `COPSAC2010 Eczema` `55/503 (10.8%)` vs `10.93%` (`−0.13` pp, implied `n = 509.3`); `COPSAC2010 IgE` `85/503 (18.7%)` vs `16.90%` (`+1.80` pp, implied `n = 454.5`); `COPSAC2010 Allergy` `37/503 (8.9%)` vs `7.36%` (`+1.54` pp, implied `n = 415.7`); and **`COPSAC2010 Rhinitis` `60/503 (53.3%)` vs `11.93%`** (`+41.37` pp, implied `n = 112.6`, cannot be reconciled by minor missingness).

5. **`PMC11304893.1` (`PMID:39110093`, *Immun Inflamm Dis* 2024):**
   - **`Table 5` (`Cox IPW`) explained by naive vs robust SE:** All `3/3` rows print `HR`, `95% CI`, `z Value`, and `p Value` that are mutually consistent to 3 decimal places using `SE_ci = ln(UL / LL) / (2 × 1.96)` (`R2`: `0.627 → z = 2.229, P = 0.0258` vs `2.228, .026`; `R3`: `0.745 → z = −0.213, P = 0.8310` vs `−0.213, .831`; `R4`: `0.619 → z = −2.144, P = 0.0320` vs `−2.140, .032`). This pattern matches standard **R `survival::coxph(..., weights = ipw, robust = TRUE)`** output where the naive `se(coef)` column (`0.686`, `0.692`, `0.784`) was printed instead of `robust se`.
   - `Tables 2–3` (`24` logistic regression rows): all `24/24` match within 3-decimal rounding of `β` and `SE`. `Table 1` `ICS+LTRA` gender sums to `185` of `186` (`1` missing sex; percentages `33.5%` / `66.5%` divide by `185`).

## 3. Notices and Downstream Citations (`2026-12-28`)

- **`0` retractions, errata, or expressions of concern** in PubMed `CommentsCorrectionsList` (`5/5` PMIDs HTTP `200`) or CrossRef `update-to`/`updated-by` (`5/5` DOIs HTTP `200`). OpenAlex batch DOI lookup returned HTTP `429` (rate-limited; not retried).
- Citation counts (PubMed / CrossRef): `PMC11589639` (`0 / 2`), `PMC12163962` (`4 / 4`), `PMC9242478` (`6 / 14`), `PMC9715628` (`27 / 46`), `PMC11304893` (`0 / 6`).
- All `37/37` PubMed-linked citing abstracts were scanned and **`16/16` selected PMC OA S3 XMLs** were fetched HTTP `200` (all `4/4` for `PMC12163962`, all `6/6` for `PMC9242478`, and `6` prioritized/capped XMLs for `PMC9715628`). **`0/37` abstracts and `0/16` checked XMLs repeat any flagged erroneous statistic.**

## 4. Limits

- Raw participant-level datasets and original SPSS/R outputs are unavailable; OpenAlex returned HTTP `429` on `2026-12-28`, so notice status rests on PubMed and CrossRef (`5/5` each).
- For `PMC9715628`, `21` of `27` PubMed-linked citing articles were screened by abstract only beyond the sequential cap of `6` PMC OA S3 XMLs.
- No inference regarding intent is made.

## Reproduction

```bash
python3 -B check_direct_asthma_multiflag_2.py --out .
```
