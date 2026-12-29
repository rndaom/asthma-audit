# Broad full-text review, records 145,001–150,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice. The [candidate list](../broad/candidates.csv) contains 202 flags from 79 articles, including 12 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV145000-001 through BREV145000-202.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 79 | 37 | 21 | 137 |
| Column or scale mismatch in screening | 0 | 9 | 28 | 2 | 39 |
| Plausible denominator or rounding explanation | 0 | 16 | 9 | 1 | 26 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 104 | 74 | 24 | 202 |

Of the 79 articles, none is primarily a direct human asthma study, 33 concern respiratory or allergy topics, 27 mention asthma incidentally in the XML text and 19 are other broad matches with no asthma mention. Sixty-nine articles have at least one discrepancy among the selected entries. No flagged row concerns an asthma variable (BREV145000-119, [PMC8819469](https://pmc.ncbi.nlm.nih.gov/articles/PMC8819469/) Table 1 row 21, is explicitly `"Chronic pulmonary disease (not asthma)"`, `1/33 = 3.03%` vs printed `9`, adjacent to row 20 `Asthma 3/33 (9)`). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (5 flags):**
  - [PMC8169015, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8169015/) (BREV145000-001, `LDL`): prints `OR = 1.115` outside its 95% CI `0.986–1.044` (`GM = 1.015`, `p = 0.003`). The abstract Results repeat the estimate and the conclusion names LDL as a predictor.
  - [PMC7519509, Table 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC7519509/) (BREV145000-014, `>=2 Exacerbations`): prints `OR = 4.68` outside its 95% CI `1.51–4.44` (`p = 0.007`), repeated verbatim in the abstract (which also prints `0.17 (0.6–0.45)`).
  - [PMC10289391, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10289391/) (BREV145000-027 `CHOP`, BREV145000-028 `p-JNK`): prints `AOR = 5.382` vs `exp(B = 5.061) = 157.748` and `AOR = 17.025` vs `exp(B = 5.795) = 328.652`, both quoted verbatim in the abstract.
  - [PMC9126272, Table 2 row 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC9126272/) (BREV145000-089, `Parental education`): prints `B = −1.81, SE = 0.64, t = 3.01, P = 0.002` (`P ≈ 0.003` at illustrative `df = 170`) alongside `95% CI [0.65, 3.10]` (opposite sign to `B`, midpoint `+1.875`). The abstract reports `β = 1.86; P < 0.002` (positive), conflicting with Results `B = −1.81; P = 0.002` (negative).
- **Secondary claims (3 flags)**
  - [PMC9126272, Table 2 row 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9126272/) (BREV145000-087, `Parent anxiety`): prints `B = 0.67, SE = 0.73, t = 9.12, P < 0.001, 95% CI [0.052, .081]`; `0.67/0.073 = 9.18` and `0.067 ± 1.96 × 0.0073 = [0.0527, 0.0813]`, consistent with ~10× decimal shifts while the abstract retains `β = 0.67; P < 0.001`.
  - [PMC9313111, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9313111/) (BREV145000-109). The Results section identifies change in left atrial volume index as predictive in HFpEF. The reported t of −1.26 cannot support P = .024 even with a one-sided test.
  - [PMC10105348, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10105348/) (BREV145000-112). The positive follow-up coefficient of .073 conflicts with the negative interval (−.153 to −.005) and the discussion of higher risk earlier in follow-up.

## Alternative explanations, notices and versions

- **Column or scale mismatches (39 flags):**
  - [PMC8435390, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8435390/) (BREV145000-058 through 063; Methods cite Stata 15.1). The standard errors could be on the odds ratio scale, beside log-odds coefficients. Under `|z| = |B| × exp(B) / SE_OR`, all 8/8 finite rows plus the `Constant (<0.001)` row match printed P values within 2-decimal rounding boxes of `(B, SE_OR, OR)`.
  - [PMC8289381](https://pmc.ncbi.nlm.nih.gov/articles/PMC8289381/) (26 flags): NLP Precision `%` column labeled `P`.
  - [PMC10071953](https://pmc.ncbi.nlm.nih.gov/articles/PMC10071953/) (3 flags): `CT/HRCT` count splits where `(CT + HRCT)/N` matches `93%, 100%, 81%`.
  - [PMC10111861](https://pmc.ncbi.nlm.nih.gov/articles/PMC10111861/) (2 flags): air-pressure `p` correlation column.
  - [PMC8583429, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8583429/) (BREV145000-034, 035): embedded subtables (`r14` correlation `−0.15`, `r19` log-likelihood `−1034.9`) sit under a top-level `p` column header.
- **Rounding, truncation and zero-padding explanations (26 flags):**
  - [PMC9135512, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9135512/) (BREV145000-038, 039; retracted): all 8/8 columns reproduce printed `t` and `P` from printed means and SDs (`n = 30` per group, pooled `df = 58`) via simultaneous 3-decimal truncation of both `t` and `P` (`0.098486 → 0.098, 0.921886 → 0.921`; `0.020627 → 0.020, 0.983614 → 0.983`).
  - [PMC8641717, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8641717/) (BREV145000-193 through 196; `N = 317`, illustrative `df = 315`): 11/12 uncensored `(t, P)` pairs across `t` rows fit simultaneous 2-decimal truncation (only unflagged `r32c3 PA`, `t = 1.48, P = 0.14`, misses by `0.00013`).
  - [PMC11172087, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11172087/) (BREV145000-068 through 074): `JCPyV` (`r38`) and `BKPyV` (`r39`) match 1-decimal rounded percentages zero-padded with a trailing `0` (`51.90%–72.70%`, `21.90%–45.50%`), distinct from `TTV` (`r40`, `21/33 = 63.64%` vs `63.3%`, `24/48 = 50.00%` vs `50.06%`).
  - Two-step or zero-padded rounding also accounts for flags in [PMC7992373](https://pmc.ncbi.nlm.nih.gov/articles/PMC7992373/) (5), [PMC8818823](https://pmc.ncbi.nlm.nih.gov/articles/PMC8818823/) (1), [PMC9562287](https://pmc.ncbi.nlm.nih.gov/articles/PMC9562287/) (1), [PMC10914919](https://pmc.ncbi.nlm.nih.gov/articles/PMC10914919/) (1), [PMC8228116](https://pmc.ncbi.nlm.nih.gov/articles/PMC8228116/) (1), [PMC8819469](https://pmc.ncbi.nlm.nih.gov/articles/PMC8819469/) (1, `116`), [PMC10476482](https://pmc.ncbi.nlm.nih.gov/articles/PMC10476482/) (1), [PMC7602367](https://pmc.ncbi.nlm.nih.gov/articles/PMC7602367/) (1, `163`) and [PMC7731567](https://pmc.ncbi.nlm.nih.gov/articles/PMC7731567/) (1, `172`).
- **Pairs of test statistics and P values (12 flags):** 2 rows consistent with truncation of both entries in [PMC9135512](https://pmc.ncbi.nlm.nih.gov/articles/PMC9135512/) (`038, 039`, benign), 4 rows consistent with truncation of both entries in [PMC8641717](https://pmc.ncbi.nlm.nih.gov/articles/PMC8641717/) (`193–196`, benign), [PMC8905107](https://pmc.ncbi.nlm.nih.gov/articles/PMC8905107/) (`085`, `t = 2.687, P = 0.002` below attainable two-sided limit for any `df >= 1`), [PMC9126272](https://pmc.ncbi.nlm.nih.gov/articles/PMC9126272/) (`089`, described above) and 4 rows in [PMC9313111](https://pmc.ncbi.nlm.nih.gov/articles/PMC9313111/) (`107–110`, impossible under any `t(df)`, e.g., `T = 0.51, p = 0.066` vs normal two-sided `0.610`).
- **Other notable discrepancies:** [PMC9377942, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9377942/) (possible exchange of 95% CIs between `AdV load` and `Heat range/d`), [PMC8401456, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8401456/) (15 reversed intervals. Adding one to the upper limit would contain the estimate in 14 cases. For CO in row 6, flag 047, even 1.46 is below the reported 1.48), [PMC8128307, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8128307/) (10 flags involving coefficients, odds ratios and test statistics including sign reversals), [PMC9657555](https://pmc.ncbi.nlm.nih.gov/articles/PMC9657555/) (5/5 printed `n/25`, exact percentages match `n/23`), [PMC10715084](https://pmc.ncbi.nlm.nih.gov/articles/PMC10715084/) (4/4 printed `n/114` and `n/101`, percentages match `104` and `84`), [PMC10293708](https://pmc.ncbi.nlm.nih.gov/articles/PMC10293708/) (`086`, Pearson `χ² = 2.263` printed in `P` column), [PMC11170424](https://pmc.ncbi.nlm.nih.gov/articles/PMC11170424/) (`081–083`) and [PMC10998347, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10998347/) (additional unflagged `r2, r7, r8` sign/`exp(β)` discrepancies).
- **Retractions, expression of concern, erratum and comments (8 articles via PubMed):**
  - **Retracted (3 articles, all *Comput Math Methods Med* 2023, citing systematic manipulation indicators):** [PMC8813220](https://pmc.ncbi.nlm.nih.gov/articles/PMC8813220/) (`100`, [PMC10412396](https://pmc.ncbi.nlm.nih.gov/articles/PMC10412396/), PMID 37564769), [PMC9060996](https://pmc.ncbi.nlm.nih.gov/articles/PMC9060996/) (`113–114`, [PMC10322472](https://pmc.ncbi.nlm.nih.gov/articles/PMC10322472/), PMID 37416178) and [PMC9135512](https://pmc.ncbi.nlm.nih.gov/articles/PMC9135512/) (`038–039`, [PMC10551211](https://pmc.ncbi.nlm.nih.gov/articles/PMC10551211/), PMID 37811246).
  - **Expression of concern (1 article):** [PMC8113367](https://pmc.ncbi.nlm.nih.gov/articles/PMC8113367/) (`161`, [PMC10233583](https://pmc.ncbi.nlm.nih.gov/articles/PMC10233583/), PMID 37275391, Sage 2023-05-29, regarding possible image duplication in Figure 2).
  - **Erratum (1 article):** [PMC8381155](https://pmc.ncbi.nlm.nih.gov/articles/PMC8381155/) (`130`, [PMC8435807](https://pmc.ncbi.nlm.nih.gov/articles/PMC8435807/), PMID 34527728, correcting Table 2 `DLNO` upper 95% CI from `15.1%` to `−15.1%`, already applied in the version 1 XML and separate from flagged Table 3 `r15` `NO expired/inspired ratio −0.017 [−0.012 to −0.014]`).
  - **Comments only (3 articles):** [PMC8819469](https://pmc.ncbi.nlm.nih.gov/articles/PMC8819469/) (PMID 35896204, 35896213), [PMC9641328](https://pmc.ncbi.nlm.nih.gov/articles/PMC9641328/) (PMID 37065596) and [PMC10105348](https://pmc.ncbi.nlm.nih.gov/articles/PMC10105348/) (PMID 37634219).
- **Second versions (3 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC12433797](https://pmc.ncbi.nlm.nih.gov/articles/PMC12433797/) (`175`, `HFpEF` `1.22 (1.33, 1.64)` persists unchanged, shifting from Table 3 `r20` in version 1 to `r21` in version 2 due to an extra blank header row). [PMC7797739](https://pmc.ncbi.nlm.nih.gov/articles/PMC7797739/) and [PMC9126272](https://pmc.ncbi.nlm.nih.gov/articles/PMC9126272/) are table-identical between versions 1 and 2.

## Verification

Checked 29 December 2026 Eastern time against export `fe485e520ce947bde79212982afd1416d37845b8`. All 79 archived version 1 XML digests match the inventory. PubMed returned records for all 79 articles. Europe PMC was unavailable and Crossref was not queried during this run because of an active rate-limit window; additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 145000 150000 broad-review-145000
```
