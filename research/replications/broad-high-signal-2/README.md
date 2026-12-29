# Broad High-Signal Replication Audit — Set 2

Access date: `2026-12-28`

This directory holds a standalone replication of five `broad` PMC Open Access XML (`v1`) articles with multiple confirmed table-consistency flags from earlier screening batches (`broad-review-15000`, `broad-review-20000`, and `broad-review-25000`). All checks recalculate statistics from the published summary tables and metadata only, without patient-level data or inference of intent.

## Files

- [check_broad_high_signal_2.py](./check_broad_high_signal_2.py) — standalone Python 3 standard-library script (`--out DIR`) using exact regularized incomplete beta distributions for Student *t*, Welch *t*, and *F* tests, plus exact Pearson chi-square (*df* = 1, 2) and Wald *z* tests.
- [table_checks.csv](./table_checks.csv) — `34` rows (`19` baseline flags: `17` confirmed discrepancies and `2` benign omitted `<` symbols; plus `15` additional checks discovered in the same tables).
- [alternative_explanations.csv](./alternative_explanations.csv) — `9` structured hypothesis checks testing ordinary arithmetic or coding explanations.
- [notices_and_citations.csv](./notices_and_citations.csv) — `10` rows (`5` target status/notice rows and `5` unique PubMed `citedin` records).

## Verified Input Snapshot

All five targets are sole `v1` records in `research/discovery/pmc/versions.csv` (absent from `current.csv`), have `0` supplements in `objects.csv` and in their XML bodies, and have `0` overlaps in `research/abstracts/` or `research/datasets/`. Local `.1.xml` copies match the SHA-256 checksums recorded in `research/fulltext/broad/files.csv`:

| Study | PMCID | PMID | DOI | Journal (Year) | Topic | Batch | Bytes | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC12276770.1` | `40688846` | `10.7759/cureus.86444` | *Cureus* (2025) | Stress and fatigue in chronic illness | `broad-review-20000` | `104,021` | `2c4ee8b2a5c550fe0bf64fdc10980e438b78927e0c1acb68fb110384588c0fce` |
| S2 | `PMC12331818.1` | `40772984` | `10.1007/s10653-025-02677-5` | *Environ Geochem Health* (2025) | Indoor radon and health risks near mine tailings | `broad-review-25000` | `213,662` | `541d202200f6d4dca0e7a3b9afb4fe6ac1888c1448c4dbcefe66b8bbd0f79178` |
| S3 | `PMC13483684.1` | `42265665` | `10.1186/s12890-026-04394-w` | *BMC Pulm Med* (2026) | Sublingual immunotherapy efficacy predictors | `broad-review-20000` | `90,296` | `404633908a93494911a6aa4608c57523d22836644a49833ef5bb197b9afd86fe` |
| S4 | `PMC12640629.1` | `41287684` | `10.7759/cureus.95319` | *Cureus* (2025) | Single vs multiple respiratory viruses in children | `broad-review-15000` | `52,701` | `1e2fcaada8175118d2b084842fbcb7d0b098be04216219200613d010fbe1955b` |
| S5 | `PMC11881604.1` | `40046826` | `10.2147/COPD.S494323` | *Int J Chron Obstruct Pulmon Dis* (2025) | Nutritional management in COPD | `broad-review-15000` | `80,350` | `808b5b0a51cc045a47ae2709ac94e558e3f38344b5c60f22d8b1d27d0d582c0b` |

*Note on Cureus metadata:* In both *Cureus* XML records (`PMC12276770.1`, `PMC12640629.1`), the first `<contrib>` entries correspond to editorial staff rather than article authors; this audit identifies both articles strictly by PMCID, PMID, DOI, and topic.

## Summary of Table Findings

- **S1 `PMC12276770.1` (`PMID:40688846`, `3` baseline flags + `3` additional):**
  - `Table 5` Smoking Perceived Stress Scale (`BREV20000-237`): printed `t=-0.177, P=0.006, CI[-0.895, 0.747]`; exact `p_from_t=0.860` (`df=384`) and M/SD pooled `t=-0.483, p=0.630`.
  - `Table 5` Smoking Fatigue Severity Scale (`BREV20000-238`): printed `t=1.590, P=0.001, CI[-0.209, 1.985]`; exact `p_from_t=0.113` and M/SD pooled `t=1.617, p=0.107`. Both `Table 5` claims of significance are unsupported by either the printed *t*-statistics or the printed means/SDs.
  - `Table 6` Alcohol PSS (`BREV20000-239`): printed `t=-0.044, P=0.964`; exact `p_from_t=0.9649` (minor `0.0009` rounding/truncation difference, no change to conclusion).
  - Additional checks: `Table 7` FSS ANOVA `F(5,380)=1.404` gives `p=0.222` (printed `0.02`); `Table 8` PSS ANOVA `F(3,382)=1.284` gives `p=0.280` (printed `0.028`); `Table 9` linear regression PSS→FSS reports `B=0.064, SE=0.068, CI[-0.070, 0.199], beta=0.481, P=0.003`, whereas `B/SE=0.941` gives `p=0.347` and `beta=0.481` matches `Table 4` Pearson `r=0.481**`.

- **S2 `PMC12331818.1` (`PMID:40772984`, `8` baseline flags + `3` additional):**
  - All `8/8` baseline `OR (95% CI)` rows across `Tables 5, 6, 7` (`BREV25000-040` to `BREV25000-047`) place the point estimate outside the printed 95% CI; `Table 6 r6 c2` also reverses the CI bounds (`0.781-0.645`).
  - Reciprocal testing (`H2_RECIPROCAL_TEST`): taking `1/OR` places the value inside the sorted CI bounds in `4/8` rows (`T6 r6`, `T7 r3`, `T7 r5` crude, `T7 r5` adjusted), while `4/8` remain outside (`T5 r6` adj `0.133` vs `[1.799, 2.013]`; `T7 r2` `0.410` vs `[0.133, 0.396]`; `T7 r6` crude `0.805` vs `[0.146, 0.788]`; `T7 r6` adj `1000.000` vs `[2.201, 2.662]`), and `T6 r6`'s CI-implied `p<0.0001` contradicts its printed `P=0.243`.
  - Additional checks: `Table 4 r12` reports only `1` COPD case total (`1/166` Riverlea, `0/165` Orlando East), leaving the 5-predictor logistic regression in `Table 7` (`Dwelling crude OR=2.440 (0.133-0.396), P<=0.001*`) affected by severe sparse-data separation; `Table 4 r3 c2` prints `57 (26.6%)` while `57/166=34.34%` and `57/165=34.55%` (printed percentages sum to `92.0%`); `Table 6 r4 c2` leukemia passive-smoking CI `(.746-3.447)` duplicates `Table 5 r4 c2` lung-cancer CI `(0.746-3.447)` verbatim (`geom=1.604`).

- **S3 `PMC13483684.1` (`PMID:42265665`, `3` baseline flags + `2` additional):**
  - `2/3` baseline flags are benign omitted `<` symbols: `Table 3 r2` Disease duration (`W=22.073`, exact `P=2.62e-06` vs printed `0.001`) and `Table 3 r6` sIgE/tIgE ratio (`W=15.558`, exact `P=8.00e-05` vs printed `0.001`).
  - `Table 3 r3` Baseline symptom score (`BREV20000-085`): printed `B=0.242, SE=0.147, W=2.705, P=0.020, OR=1.274 (1.031-1.572)`. `W=2.705=(0.242/0.147)^2` yields `P=0.100` and `exp(B±1.96*SE)=[0.955-1.699]`, crossing `1.0`. The printed CI corresponds to `SE=0.108` (`z=2.25, p=0.025`), matching neither printed `SE=0.147` nor `W=2.705`.
  - Additional checks: `Table 1 r18` sIgE/tIgE (`0.06±0.03` vs `0.06±0.04`) yields `t=0.000, p=1.000`, whereas printed `t=1.295, P=0.196` duplicates `Table 1` Age (`r1`); `Table 1 r20` IL-4 (`15.12±6.78` vs `17.11±7.34`, `n=242` vs `104`) gives `t=2.441, p=0.015` vs printed `t=1.215, P=0.225`.

- **S4 `PMC12640629.1` (`PMID:41287684`, `1` baseline flag + `3` additional):**
  - `Table 1` Length of stay (`BREV15000-031`): `2.86±1.698 (n=240)` vs `3.36±1.376 (n=57)`, printed `t=-1.736, p=0.077`. Exact `p(|t|=1.736, df=295)=0.084`; Student `t=-2.067 (p=0.040)` and Welch `t=-2.351 (df=100.74, p=0.021)` both cross `0.05`.
  - Additional checks on `2×3` contingency tables: `Table 3` respiratory support yields `chi2(2)=55.951, p=7.09e-13` (printed `27.458, p<0.001`); `Table 4` ICU transfer (`52/57 = 91.2%` vs `39/240 = 16.3%` and `14/349 = 4.0%`) yields `chi2(2)=273.811, p=3.49e-60` (printed `7.360, p=0.025`); `Table 6` escalation within 24 h (`12/41 = 29.3%` vs `13/197 = 6.6%` and `9/340 = 2.6%`) yields `chi2(2)=47.112, p=5.88e-11` (printed non-significant `3.693, p=0.158`).

- **S5 `PMC11881604.1` (`PMID:40046826`, `4` baseline flags + `4` additional):**
  - All `4/4` baseline flags (`BREV15000-122` to `BREV15000-125`) show disagreement among printed *t*, printed *P*, and M/SD-recomputed *t* (`n=43` vs `57`, `df=98`): HAMA pre (`p_from_t=0.602`, M/SD `t=0.435, p=0.665` vs `P=0.096`), HAMD pre (`0.587`, `t=0.805, p=0.423` vs `0.272`), FEV1/FVC pre (`0.850`, `t=-1.267, p=0.208` vs `0.845`), and Social function pre (`0.294`, `t=-5.052, p=2.03e-06` vs `0.098`).
  - Additional checks: `Table 1` Sex (`32/11` vs `30/27`) gives `chi2(1)=4.938, p=0.026` (printed `3.281, P=0.421`), while Age `t=3.251` implies `p=0.002` (M/SD `t=0.462, p=0.645` vs printed `P=0.342`) and Asthma (`15/28` vs `20/37`) gives `chi2(1)=0.0004, p=0.983` (printed `5.722, P=0.412`). In `Table 2`, all four categorical efficacy columns are printed with row label `t` and `P<=0.031`, whereas Pearson `chi2(1)` gives `0/4` significant results (Total effective `38/43=88.37%` vs `49/57=85.96%`: `chi2=0.126, p=0.723`; Marked: `1.845, p=0.174`; Effective: `1.316, p=0.251`; Ineffective: `0.126, p=0.723`). In `Table 5`, all four baseline QoL domains show strong group differences (`Phys t=+9.06, p=1.4e-14`; `Psyc t=-5.25, p=8.8e-07`; `Soc t=-5.05, p=2.0e-06`; `Mat t=-4.77, p=6.5e-06`) against printed `P=0.076-0.098`.

## Notices and Citations

Queried `2026-12-28` across PubMed (`CommentsCorrections`, `citedin`), CrossRef (`update-to`, `is-referenced-by-count`), and OpenAlex (`is_retracted`, `cited_by_count`):

- `0/5` targets have retractions, errata, or expressions of concern (`is_retracted=False` on all `5/5`).
- Citation counts (`PubMed citedin / CrossRef / OpenAlex`): `PMC12276770.1` `0 / 0 / 2`; `PMC12331818.1` `1 / 2 / 4`; `PMC13483684.1` `0 / 1 / 1`; `PMC12640629.1` `2 / 1 / 2`; `PMC11881604.1` `2 / 3 / 6`.
- All `5/5` unique PubMed `citedin` records were inspected (`3/3` PMC OA XML full texts: `PMC13517712.1`, `PMC12947030.1`, `PMC12428546.1`; plus `2` PubMed-only abstracts lacking PMCIDs: `PMID:43123453`, `PMID:41247577`). None of the inspected full texts or abstracts reuse any flagged numerical value from the five target articles; all three full-text citations are narrative.

## Limits

- Summary-level recalculations only; raw datasets were not available, so unprinted subgroup exclusions, data transformations, or alternative software defaults outside standard Student/Welch *t*, ANOVA *F*, Wald, and Pearson chi-square tests cannot be ruled out.
- Citation scanning covers PubMed `citedin` records only: `2` OpenAlex citations for `PMC12276770.1`, `1` CrossRef / `3` OpenAlex citations for `PMC12331818.1`, `1` CrossRef/OpenAlex citation for `PMC13483684.1`, and `1` CrossRef / `4` OpenAlex citations for `PMC11881604.1` are not indexed in PubMed `citedin` and were not fetched.
- `2/5` PubMed citing articles (`PMID:43123453`, `PMID:41247577`) have no PMCID assigned in PubMed, so only their PubMed abstracts were checked.
- Findings describe internal numerical inconsistencies between printed values only and do not establish how the discrepancies arose.

## Reproduction

```bash
python3 -B check_broad_high_signal_2.py --out /tmp/bhs2_check
```
