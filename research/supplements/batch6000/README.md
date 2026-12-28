# Newly Listed Supplementary Table Batch (`batch6000`)

Access date: `2026-12-28`

This directory freezes and checks the `560` newly listed supplementary table keys in `../objects.csv` (`type == "table"`, `1,792` rows; snapshot SHA-256 `093f396a6f81527a6ade6d43afbe0dacd0deec3363089b0ae0447d8823f38e2a`) after excluding `../content/candidates.csv` (`100` rows), `../content-next/batch.csv` (`490` rows), and `../batch4000/batch.csv` (`642` rows). Public PMC Open Access S3 XML and positively allowlisted small aggregate summary files were retrieved sequentially at `<= 1` request/second (`>= 1.15s` delay for XML, `>= 1.25s` for files). All `.xls`/`.xlsx` files were parsed strictly as static literal constants via `../content/static_cells.py` (no macro execution, no formula evaluation, strict size and XML entity guards).

## Stage 1 Coverage and Triage (`status.csv`)

- Frozen queue (`batch.csv`): `560` keys across `193` unique PMCIDs (`194` S3 prefixes); extensions: `.xlsx` 394, `.xls` 147, `.csv` 19 (`0` `.xlsm`).
- Snapshot-safe `freeze.py`: validates the existing frozen `batch.csv` read-only as a subset of current `../objects.csv` (`type == "table"`) without altering it when later snapshots grow.
- Article XML metadata: HTTP `200` for `194/194` S3 prefixes (`560/560` rows; `0` HTTP `404` or unresolved errors; `PMC8991606.1` succeeded on one bounded retry and was classified as Mendelian randomization / SNP genetic instruments, excluded under `skip_experimental_omics_or_mr`).
- Excluded (`502` keys, unopened):
  - `skip_experimental_omics_or_mr`: `234` (experimental, wet-lab, animal, cell-line, omics, DEG, GWAS, Mendelian randomization, primer, metabolite, proteomics, microbiome, or toxicological in-vivo studies, including `PMC8991606`).
  - `skip_oversized`: `136` (`> 150,000` bytes).
  - `skip_topic_unclear`: `51`.
  - `skip_no_aggregate_cue`: `48` (including non-quantitative checklists, criteria, code lists, and medication lists).
  - `skip_vague_caption`: `30` (including `26` `PMC9537443` `sj-xlsx-*` files).
  - `skip_risky_or_individual_data_cue`: `3` (including `PMC7398222` item `153`, 12-patient individual characteristics list).
- Selected safe aggregate workbooks (`digests.csv`): `58` files (`18` unique PMCIDs, `2,174,475` bytes total), all `<= 77,312` bytes, retrieved and SHA-256 verified (including local cache hits) (`57` parsed statically; `1` BIFF8 continued-SST parse limit on item `229`).

## Stage 2 Static Check Summary (`checks.csv`, `flags.csv`)

The first pass recorded 961 checks in 34 files from 13 articles. The checks file also counts one reader limitation (item 229). Together these make 61 rule groups, producing `12` flags (`10` major, `1` minor, `1` parse limit). Note: crude 2x2 comparisons below report calculated **Woolf/Wald 95% CIs** (`exp(ln(OR) ± 1.96 * SE)`), distinguished from exact (Cornfield/Fisher) or regression profile-likelihood CIs. Repeated 4-digit P values (excluding `< 0.0001` floor values) are classified strictly as `note` (weak indicator).

### 1. `PMC8569023` (5 flags: items `355`, `356`)

Article: *Long-Term Prognosis of Asthma-Bronchiectasis Overlapped Patients: A Nationwide Population-Based Cohort Study*, *Allergy, Asthma & Immunology Research* (2021), <https://pmc.ncbi.nlm.nih.gov/articles/PMC8569023/>.

- **Point estimate outside its own 95% CI, propagated into main-text prose:** item `356` (`aair-13-908-s005.xls`) `R11C5` (Previous CVD, all-cause mortality) reports `aHR = 0.35 (95% CI 1.03–1.76), P = 0.027`. The point estimate `0.35` lies below `1.0` and outside the reported interval `[1.03, 1.76]`. The geometric midpoint of `(1.03, 1.76)` is `1.346`; an asymptotic Wald test gives `P = 1.58e-14` for `0.35` versus `P = 0.0281` for `1.35` (matching reported `P = 0.027`). The main-article XML Results prose repeats the inverted estimate verbatim: *"In contrast, patients with previous cerebrovascular disease had a lower risk for all-cause mortality (aHR, 0.35; 95% CI, 1.03–1.76) (Supplementary Table S5)."*
- **Wide CI spanning `1.0` paired with `P < 0.001`:** item `356` (`aair-13-908-s005.xls`) `R19C3` (Underweight, respiratory mortality) reports `aHR = 1.89 (95% CI 0.57–6.21), P < 0.001`. An asymptotic Wald test from the displayed interval gives `P = 0.2961`.
- **Header vs subgroup sum mismatch:** item `355` (`aair-13-908-s004.xls`) `R3C5` (Period 1, asthmatics with bronchiectasis) displays header `n = 141`, while both asthma severity (`112 + 29 + 1 = 142`) and MPR (`85 + 28 + 29 = 142`) sum to `142`, matching `total = 8,034 = 142 + 7,892` (not `141 + 7,892 = 8,033`). Percentages in `s004.xls` are truncated rather than rounded (e.g., `29/141 = 20.57%` shown as `20.5%`, `23/8,034 = 0.286%` shown as `0.2%`).

### 2. `PMC9523419` (6 flags: items `516`, `520`)

Article: *Atopic Dermatitis With Coexisting Food Allergy in Early Life Is Associated With Childhood Asthma*, *Allergy, Asthma & Immunology Research* (2022), <https://pmc.ncbi.nlm.nih.gov/articles/PMC9523419/>.

- **Count/percentage discrepancy resolved by crude 2x2 Woolf ORs and main-article table:** item `516` (`aair-14-565-s002.xls`) `R14C3` (Current AR, No AD) reports `338/906 (36.2)`, whereas `338/906 = 37.31%`. The main-article XML table displays `328/906 (36.2)` (`328/906 = 36.20%`). All three crude 2x2 Woolf ORs in `s002.xls` rows `15–17` match `328/906` (`2.524`, `1.713`, `1.882` vs reported `2.52`, `1.71`, `1.88`) rather than `338/906` (`2.407`, `1.634`, `1.795`). Meanwhile `R13C3` totals `508/1,229` (`338 + 53 + 70 + 47 = 508` vs `328 + 53 + 70 + 47 = 498`).
- **Small percentage discrepancy (`0.15 pp`):** item `520` (`aair-14-565-s006.xls`) `R14C3` (Mold allergens, No AD) reports `9/419 (2.3)`, whereas `9/419 = 2.15%`. Crude 2x2 Woolf ORs in rows `15–17` match `9/419` (`0.911`, `0.599`, `2.025` vs reported `0.91`, `0.60`, `2.03`), confirming the displayed count.
- **Formatting typo:** item `516` (`aair-14-565-s002.xls`) `R7C4` displays a double hyphen: `1.29 (0.81–-2.06)`.

### 3. Reading limits and test coverage

- **`PMC7984952`** (*Allergy, Asthma & Immunology Research*, 2021), item `229` (`aair-13-450-s005.xls`): `../content/static_cells.py` raised `ValueError: Unsupported continued strings` (BIFF8 continued-SST parsing limit). Items `228`, `230`, `231`, and `232` present `median (Q1, Q3)` summaries (excluded from CI log-symmetry and Wald checks); items `233–235` had no eligible checks.
- The reader also parsed 23 files with no applicable comparison recorded in this pass (items 14, 130, 131, 148, 159, 163, 204–206, 233–235, 351, 398–401, 426–430, 493, 519). The [coverage check](../batch_coverage.py) distinguishes these files from tested files without flags. A successful read alone gives no assurance about the contents.

## Competing Explanations and Limits

- `PMC8569023` `R11C5` (`0.35` vs `1.35`) is consistent with a leading-digit typographical error that entered both Supplementary Table S5 and the main-text summary sentence. `R19C3` (`P < 0.001` vs Wald `P = 0.296`) could reflect a copied P value from an adjacent row or a misreported interval/estimate. `s004.xls` `141` vs `142` reflects a 1-patient discrepancy between the header denominator and summed strata (with truncation of percentages).
- `PMC9523419` `338/906` vs `328/906` is consistent with a single-digit (`2` to `3`) typo propagated into the `R13C3` row total while crude ORs and the main-article table retain `328/906`.
- Only `58/560` keys passed the strict manual safety gate (explicit aggregate clinical/epidemiologic/trial/evidence-synthesis caption and `<= 150,000` bytes). Unopened files (`502`) and item `229` (parser limit) are not evaluated. Adjusted regression estimates cannot be re-estimated from summary tables alone. Asymptotic Woolf/Wald checks can differ slightly from exact (Cornfield/Fisher) or profile-likelihood intervals for sparse cells. No inference about intent is made.

## Reproduction

```bash
python3 freeze.py
python3 context.py
python3 triage.py
python3 retrieve.py
python3 verify.py
```
