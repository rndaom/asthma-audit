# Newly Listed Supplementary Table Batch (`batch8000`)

Access date: `2026-12-28`

This directory freezes and checks the `543` newly listed supplementary table keys in `../objects.csv` (`type == "table"`, `2,335` rows; snapshot SHA-256 `bc6e078a035686f6c4705a934f33e232c920cb5b42ff5360c877ad9699da7e74`) after excluding `../content/candidates.csv` (`100` rows), `../content-next/batch.csv` (`490` rows), `../batch4000/batch.csv` (`642` rows), and `../batch6000/batch.csv` (`560` rows). Public PMC Open Access S3 XML and positively allowlisted small aggregate summary files were retrieved sequentially at `<= 1` request/second (`>= 1.2s` delay for XML, `>= 1.25s` for files). All `.xls`/`.xlsx` files were parsed strictly as static literal constants via `../content/static_cells.py` (with `../remainder/continued.py` wired for BIFF8 continued-SST records if needed; no macro execution, no formula evaluation, strict size and XML entity guards).

All five CSV manifests match the `../batch6000/` header schemas column-for-column and reconcile cleanly under `../batch_coverage.py` (`Unique listed keys assigned 2335 remaining 0`).

## Stage 1 Coverage and Triage (`status.csv`)

- Frozen queue (`batch.csv`): `543` keys across `204` unique PMCIDs (`206` S3 prefixes); extensions: `.xlsx` 337, `.xls` 175, `.csv` 25, `.tsv` 6 (`0` `.xlsm`).
- Snapshot-safe `freeze.py`: validates the existing frozen `batch.csv` read-only as a subset of current `../objects.csv` (`type == "table"`) without altering it when later snapshots grow.
- Article XML metadata: HTTP `200` for `206/206` S3 prefixes (`543/543` rows; `0` HTTP `404` or unresolved errors; `5` transient connection resets resolved on a single bounded retry).
- Excluded (`505` keys, unopened):
  - `skip_experimental_omics_or_mr`: `251` (experimental, wet-lab, animal, cell-line, omics, DEG, genetic/GWAS, Mendelian randomization, primer, metabolite, proteomics, or microbiome studies).
  - `skip_oversized`: `120` (`> 150,000` bytes).
  - `skip_topic_unclear`: `56`.
  - `skip_no_aggregate_cue`: `48` (including non-quantitative code lists, criteria, checklists, and procedures).
  - `skip_vague_caption`: `21` (empty or table-number-only captions).
  - `skip_risky_or_individual_data_cue`: `9` (dataset or raw-data captions).
- Selected safe aggregate workbooks (`digests.csv`): `38` files (`16` unique PMCIDs, `1,170,613` bytes total), all `<= 113,948` bytes, all retrieved HTTP `200`, SHA-256 verified, and parsed statically (`0` parse limits; `0` files needed `continued.py`).

## Stage 2 Static Check Summary (`checks.csv`, `flags.csv`)

`verify.py` ran `55` rule groups totaling `9,898` comparisons across **`38/38` pinned files** (`0` parse limits, `0` files without comparisons), producing `7` flags (`2` major, `4` minor, `1` note). Note: asymptotic Woolf/Wald checks (`Z95 = 1.96`, and `Z90 = 1.645` where tables explicitly label `90% CI`s) are distinguished from exact (Cornfield/Fisher) or regression profile-likelihood intervals. No individual-level inference is drawn from marginal aggregate counts.

### 1. `PMC4055937` (2 major flags: item `273`)

Article: *Comparison of vilanterol, a novel long-acting beta2 agonist, with placebo and a salmeterol reference arm in asthma uncontrolled by inhaled corticosteroids*, *Journal of Negative Results in Biomedicine* (2014), <https://pmc.ncbi.nlm.nih.gov/articles/PMC4055937/>.

- **Country sample-size header mismatch:** item `273` (`1477-5751-13-9-S1.xlsx`) `R4` displays `Germany (N = 32)`, `Peru (N = 123)`, `Poland (N = 116)`, `Ukraine (N = 55)`, `United States (N = 71)`, and `Total (N = 347)`. The five displayed country `N`s sum to **`397`** (`+50` over `347`).
- **Percentage check supports an alternative Poland header:** `R6C4` reports female sex in Poland as `34 (52)` (`34/116 = 29.31%`, not `52%`). Using `N = 66` gives `34/66 = 51.52%` (`52%`), yields `32 + 123 + 66 + 55 + 71 = 347`, and keeps the female count sum exact (`21 + 77 + 34 + 34 + 38 = 204`, `204/347 = 58.79%`, matching `Total 204 [59%]`). Main-article XML `Table 2` lists `Poland (N = 59)` for the completer/change-from-baseline subset (`Peru N = 104 < 123`, `Ukraine N = 43 < 55`), compatible with 66 people in Poland at baseline. These cross-checks cannot establish the source of the header value. Sibling tables `274` (PEF) and `275` (GAC responders) showed no flags.

### 2. `PMC13441557` (4 minor flags: item `25`)

Article: *Trajectory Analysis of Pediatric Longitudinal Allergen Sensitization Patterns From Real World Data*, *Allergy, Asthma & Immunology Research* (2026), <https://pmc.ncbi.nlm.nih.gov/articles/PMC13441557/>.

- **Complementary percentage discrepancies (`0.21–0.47 pp`):** item `25` (`aair-18-535-s003.xls`) reports test-type counts summing exactly to header totals in both columns (`269 + 1,155 + 232 = 1,656` and `700 + 1,924 + 778 = 3,402`), and displayed percentages sum to `100.0%` in both columns, but four displayed percentages deviate from exact ratios: `R7C3` `MAST` `1,155 (70.0)` vs `69.75%`, `R8C3` `Specific IgE` `232 (13.8)` vs `14.01%`, `R6C4` `SPT` `700 (21.0)` vs `20.58%`, and `R8C4` `Specific IgE` `778 (22.4)` vs `22.87%`. Sibling tables `26–31` showed no flags (`30–31` fold-averaged F1 scores satisfy the harmonic-mean bound).

### 3. `PMC6221547` (1 note: item `484`)

Article: *Trajectories of childhood immune development and respiratory health relevant to asthma and allergy*, *eLife* (2018), <https://pmc.ncbi.nlm.nih.gov/articles/PMC6221547/>.

- **Possible separation in a regression estimate (`note`):** item `484` (`elife-35856-supp3.xlsx`) Sheet `3` `R273C2` (`ic10_cd`) reports `OR = 7.6e-47`, `lower = 0.0`, `upper = 0.0`, `p = 1.0`, typical of logistic regression complete separation. Across all other `1,474` split-column `OR / lower / upper / p_value` rows in Sheets `1–4`, `0` bounds or Wald P-value flags occurred. Sibling table `483` showed no bounds flags.

### 4. Clean Workbooks (`13` PMCIDs with zero flags + `9` unflagged sibling tables across `PMC4055937`, `PMC13441557`, `PMC6221547` = `35/38` unflagged files)

No flags occurred on: `PMC13441556` (`22`; Delphi Likert rows sum to `100.0%`), `PMC13441560` (`33, 34`), `PMC13536594` (`53`), `PMC13844285` (`156`), `PMC2311286` (`187`), `PMC2669065` (`188, 189`), `PMC3489538` (`239`), `PMC4055937` (`274, 275`), `PMC4797126` (`323, 324`; quilizumab COSTA RCT, `54/54` explicit `90% CI` checks vs reported P values passed within `0.05`), `PMC4973051` (`327, 328`), `PMC6182203` (`476–479`; all `5` sputum strata and total `2,645` sum exactly), `PMC6221547` (`483`), `PMC6340798` (`512–517`), `PMC6379931` (`526`; vitamin D3 pilot RCT adverse-event counts and percentages match arm `N = 23` / `24`), `PMC6439196` (`540, 541`), and `PMC13441557` (`26–31`).

## Competing Explanations and Limits

- `PMC4055937` `S1` Poland `N = 116` vs `66` is a discrepancy in the supplementary table. The `Female` count (`34`), percentage (`52%`), and `Total N = 347` are internally consistent with `N = 66`.
- `PMC13441557` `S3` test-type percentages differ from percentages calculated from the counts. Both columns total 100.0%. We cannot tell how the percentages were calculated.
- Only `38/543` keys passed the strict manual safety gate (explicit aggregate clinical/epidemiologic/trial/evidence-synthesis caption and `<= 150,000` bytes). The other 505 files have a screening reason only. Adjusted regression estimates cannot be re-estimated from summary tables alone. No inference about intent is made.

## Reproduction

```bash
python3 freeze.py
python3 context.py
python3 triage.py
python3 retrieve.py
python3 verify.py
python3 ../batch_coverage.py
```
