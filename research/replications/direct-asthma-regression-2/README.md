# Replication check: direct-asthma-regression-2

Independent verification of five sole-`v1` PMC Open Access `.1.xml` asthma studies from `research/fulltext/direct/files.csv` that carried regression-interval (`ci_outside` or `ci_reversed`) flags in earlier screening passes. All five have zero overlap with `research/abstracts/` or `research/datasets/`, and are listed as sole `v1` records in `research/discovery/pmc/versions.csv` (absent from `research/discovery/pmc/current.csv`). Checks report arithmetic, internal consistency, notices, and citing-article text without inferring intent.

## Targets and SHA-256 checksums

| Target | PMID | DOI | Journal (Year) | Bytes | SHA-256 (`direct/files.csv`) | Prior batch |
|---|---|---|---|---:|---|---|
| `PMC11396512.1` | `39274313` | `10.3390/jcm13175100` | *J Clin Med* (2024) | 116,128 | `7361ab5f9b54cb8ca4c709f0ea4ba7105e1e87af683a9fb4226034ef3acce7f5` | `review-7500` |
| `PMC4324031.1` | `25637259` | `10.1186/s12889-015-1382-5` | *BMC Public Health* (2015) | 149,636 | `2e3a6d6ebc602c71820fa9a703438aac19b2791f275150cf04a1235515afb1d4` | `review-32500` |
| `PMC6784440.1` | `31620212` | `10.4103/atm.ATM_67_19` | *Ann Thorac Med* (2019) | 86,654 | `13a17cc97456a7fd2bf8d5e333feaed7f4f7ad55358db77cc437cc1811b729ae` | `review-25000` |
| `PMC7517263.1` | `32914848` | `10.1042/BSR20200634` | *Biosci Rep* (2020) | 89,713 | `c3eb05d067bdda679bf3da4be505a32b322df3866114c93340cc8943cc7f9f41` | `review-22500` |
| `PMC9381014.1` | `35983570` | `10.2147/JAA.S373479` | *J Asthma Allergy* (2022) | 72,581 | `e899aa3e738df0504859aac572b0d1fba1caffdae219d134e858aa43217b0731` | `review-15000` |

## Key findings

Row locators in [table_checks.csv](table_checks.csv) use zero-based XML `<tr>` indices (`tr0` is the first header row).

1. **`PMC11396512.1` (*J Clin Med* 2024, `2` confirmed in `review-7500`):**
   - **Tables 4 & 5 (`8/8` rows):** Every row in both logistic regression tables pairs an exponentiated `OR = exp(B)` with the un-exponentiated **log-odds 95% CI** (`(LL + UL) / 2 == B` to 3 decimals; e.g., Table 4 `Mothers' ASA_TOT` prints `OR = 1.169 (0.001; 0.311)` where `exp(CI) = (1.001; 1.365)`, and Table 5 `Intercept` prints `OR = 1901.340 (0.200; 14.901)`).
   - **Additional checks:** Table 4 `Children's age` prints Wald `χ² = 6.902` (`P = 0.0086`, `(B/SE_ci)² = 6.908`) in the `t` column while the other 7 rows print `z`. Table 3 duplicates `Fathers' ASA_TOT` average ranks (`37.27` vs `32.05`) verbatim into `Mothers' ASA_TOT` despite different `U` statistics (`749.500` vs `496.500`). Table 1 working-status counts sum to `39/40` (Clinical Mothers and Fathers) and `30/40` (Control Fathers).

2. **`PMC4324031.1` (*BMC Public Health* 2015, `2` confirmed + `2` benign in `review-32500`):**
   - Confirmed Table 4 `tr13` (`Outdoor NO2`, `Atopy`): `β = 7.52 (−0.39; 2.56)` copies Table 3 `tr13` `Outdoor NO2` (`7.52 [1.42; 13.61]`) instead of the sibling value `1.09` (`CI_mid = 1.085`). Confirmed Table 6 `tr7` (`Non-asthmatic O3`): `β = −0.14 (−0.76; −0.48)` prints `−0.48` instead of `+0.48` (`mid = −0.14`). Both Table 6 `PM10` rows (`tr7–8`) are benign reversed intervals centered on `−1.13` and `−1.28`.
   - **Additional verbatim block duplication:** Table 5 (`PEF`, `n = 425`) and Table 6 (`ΔPEF`, `n = 355`) share **identical values across all `63/63` cells** of short-term `Model 3` (`D0`–`D5` and `Cumulative effect`).
   - **Abstract vs Table 1:** Abstract prints `1,463 children, 277 (16%)` asthma (`277/1,463 = 18.93%`); Table 1 prints `1,436 children, 15.5%` (`223/1,436 = 15.53%`).

3. **`PMC6784440.1` (*Ann Thorac Med* 2019, `2` confirmed in `review-25000`):**
   - Four Table 2 cells show 3-character digit rotation (consistent with BiDi/RTL rendering): `BMI` prints `94.0 (0.64–1.38)` (`0.94`, `geom = 0.940`); `Wood for cooking` prints `26.1 (0.43–3.70)` (`1.26`, `geom = 1.261`); and two previously unflagged rows — `Trucks outside` prints `1.67 (1.13–46.2)` (Abstract and Results print `1.67 [1.13–2.46]`, `geom = 1.667`) and `Wood for heating` prints `77.0 (0.20–95.2)` (`0.77 [0.20–2.95]`, `geom = 0.768`).
   - `Cats in house`: Table 2 prints `aOR = 2.77 (1.30–5.94)` (`geom = 2.779`), while Abstract and Results print `2.27`.

4. **`PMC7517263.1` (*Biosci Rep* 2020, `2` confirmed in `review-22500`):**
   - Table 4 `D. pteronyssinus` (`tr7`): `OR = 3.44 (1.60–0.73)` (reversed/truncated upper bound; symmetric `3.44² / 1.60 = 7.396`). Table 4 `Rainy climate` (`tr13`): `OR = 0.10 (0.42–0.26)` matches the reciprocal of `Dry climate` (`9.46 [3.78–23.6]` → `0.1057 [0.0424–0.2646]`) with a dropped zero and reversed order.
   - **Additional checks:** Table 1 `Mother's education Fundamental` (Asthmatic) prints `33 (25.5%)` vs exact `35.48%` (`25.5% + 64.5% = 90.0%`), and `Domestic animal` sums to `92` (`n = 93`). Results prose states `"66.7% of RSV-infected children were non-asthmatic"`, inverting Table 3 (`18/27 = 66.7%` asthmatic, `9/27 = 33.3%` non-asthmatic). Supplementary PDF `BSR-2020-0634_supp.pdf` (`134,361` B, HTTP `200`) is a single bar plot with no numeric tables.

5. **`PMC9381014.1` (*J Asthma Allergy* 2022, `2` confirmed in `review-15000`):**
   - Confirmed Table 5 `AOR`s above upper CI bounds on non-significant rows: `Female` `1.73 (0.76–1.26)` (`geom = 0.979`) and `One trigger` `2.05 (0.98–1.75)` (`geom = 1.310`).
   - **Additional COR column defect:** `10/11` non-reference `COR` 95% CIs are linearly symmetric (`OR − LL == UL − OR`) instead of log-ratio intervals. `Comorbidity` prints `0.80 (0.63–0.94)` (excluding `1.0`) vs exact 2×2 `0.80 (0.47–1.38)`. Two medication `COR`s also disagree with their 2×2 counts: `Sal+Pred` prints `1.25 (0.24–2.26)` vs exact `1.43 (0.48–4.26)`, and `Sal+Beclo+Pred` prints `6.40 (5.54–7.26)` vs exact `8.37 (3.54–19.76)`. Table 1 `Addis Ababa` prints `193 (83.6%)` vs `83.91%`.

## Notices and citing-article check

PubMed `efetch` and CrossRef work metadata (access date `2026-12-28`, HTTP `200` for all 5 targets) report **zero** retractions, errata, corrigenda, or expressions of concern (`CommentsCorrections = []`, `updated-by = []`, `update-to = []`). OpenAlex single batch lookup returned HTTP `429` (no retry loop).

Across PubMed `elink`, the five targets have `44` unique citing records (`0`, `11`, `10`, `17`, `6`); CrossRef counts are `6`, `18`, `13`, `20`, and `7`. Of the `44` PubMed citing records, `43` have PMCIDs and `42/43` were downloaded from PMC OA S3 (`HTTP 200`, sequential `>= 1.3s` spacing); `PMC8794232.1` returned HTTP `404` and `1` lacks a PMCID (both checked by abstract only). **Zero** citing articles repeat any flagged erroneous value (`PMC11245504`'s `"77.0%"` refers to an unrelated female uncontrolled-asthma prevalence figure; `6` citers of `PMC6784440` cite only the `19.2%` prevalence).

## Files and reproduction

- [check_direct_asthma_regression_2.py](check_direct_asthma_regression_2.py): standalone Python 3 stdlib script (`--out DIR`) with no external or cached-file runtime dependency.
- [table_checks.csv](table_checks.csv): 26 check rows covering flagged items, cross-table checks, and additional main-table defects.
- [alternative_explanations.csv](alternative_explanations.csv): 5 structured checks of alternative explanations.
- [notices_and_citations.csv](notices_and_citations.csv): 5 target summaries + 44 PubMed citing articles (`49` rows).

Reproduce from a clean directory:

```bash
python3 -B check_direct_asthma_regression_2.py --out /tmp/direct-asthma-regression-2-check
```

## Limitations

- Primary datasets and statistical software outputs are unavailable; intended values behind transposed or mismatched estimates cannot be confirmed beyond internal arithmetic.
- Sole-`v1` status in `versions.csv` and absence of PubMed/CrossRef notices do not exclude unindexed publisher updates.
- OpenAlex returned HTTP `429` on the single batch check; `PMC8794232.1` returned HTTP `404` on PMC OA S3 (does not establish access status); `1` citer of `PMC4324031` lacks a PMCID (checked by abstract only).
