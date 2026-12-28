# Full-Text Numerical Audit Review (Rows `37501..40000`: `14` Articles, `17` Items)

Check date: `2026-12-28`
Input: 1-based data rows `37501..40000` of [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv), yielding **14** unique flagged documents and **17** exact candidates (**17** `flags` + **0** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**17** rows, `REV37500-001`..`REV37500-017`, exact **25** columns matching `review-2500`–`review-35000`; `14/14` S3 OA `.1` XMLs `sha256_verified = true`; exact `17/17` closure; zero patient-identifying data).

## 1. Verdict Summary (`17` Items across `14` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **13** | `8` `direct_asthma`, `3` `adjacent_respiratory_or_allergy`, `2` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **4** | `4` `direct_asthma` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **0** | `0` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **17** | Exact `17 / 17` closure (`17` `flags`) |

**Document, version, notice, and overlap status (`14 / 14` articles):**
- Unique documents by relevance: `10` `direct_asthma`, `3` `adjacent_respiratory_or_allergy`, `1` `non_asthma_broad`. **11 / 14** documents carry at least one `confirmed_numerical_or_table_error` (`7` `direct_asthma`, `3` `adjacent_respiratory_or_allergy`, `1` `non_asthma_broad`). All **17 / 17** rows are rated `affects_conclusion = no` (including qualified `no_*` labels).
- **PMC version inventory (`14 / 14`):**
  - **`PMC3138433`** (`REV37500-003`): appears in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`1|2`** and in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv) (`current = 1`, `listed_current = 1`). Comparing `PMC3138433.1.xml` (`110,673` B, `SHA-256: 32c8b94a36760365ccb9dfc88625053002f697b64f45ad90929cd0c5ec31de1b`) against `PMC3138433.2.xml` (`113,201` B, `SHA-256: c07a40de613d8fd819ed13a218d4aba8ef4780f38b179c059f5c82e077a8e562`): Table 1 removes `52` blank spacer rows (`92 -> 40`, all `40` non-empty rows identical) and Table 2 is identical (`18` non-empty rows). **`Hypoxemia: 1/44 (21.2%)`** remains unchanged in version 2.
  - All other **13 / 14** appear in `versions.csv` as **`versions = 1`** and are absent from `current.csv`. *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **Cross-track notice overlap (`1 / 14`):** **`PMC3219397.1`** (`REV37500-005..006`, both parser FPs where `176/(176+87) = 66.9%` and `1158/(1158+421) = 73.3%` match printed `M/F` shares) overlaps [`../../notices/extension/extension_dispositions.csv`](../../notices/extension/extension_dispositions.csv) (**`EXTD-069`**, linked `ErratumIn` [`PMC3388664`](https://pmc.ncbi.nlm.nih.gov/articles/PMC3388664/), `10.1186/cc10511`, *Crit Care* 2011 `substantive_erratum` covering Table 2 data values).

## 2. Reporting Conflicts vs Reevaluation-Supported Conclusions

Where adjacent cells conflict, reevaluation flags the discordant entry without attributing intent; absent raw data or software output, specific error mechanisms remain conditional hypotheses:

- **`PMC3150333.1`** (`REV37500-002`, `direct_asthma`, Table 3): `X904 - score 1` prints `Wald = 5.984`, `df = 1`, `p = 0.003` (same `p = 0.003` as `X903 - score 3`, `Wald = 8.793`, directly above), whereas `chi2(1) = 5.984` yields `p = 0.0144` (still `< 0.05`).
- **`PMC1936296.1`** (`REV37500-017`, `direct_asthma`, Table 6): `CONSTANT` prints `B = -0.5264`, `SE = 0.03134`, `z = -1.68`, `p = 0.093`, matching `SE = 0.3134` (`-0.5264 / 0.3134 = -1.680`).
- **`PMC2440309.1`** (`REV37500-016`, `direct_asthma`, Table 5): `Asthma step` prints `OR = 3.51 (1.63–0.752), p = 0.001` — decimal shift on `7.52` (`sqrt(1.63 × 7.52) = 3.501`).
- **`PMC3235498.1`** (`REV37500-001`, `direct_asthma`, Table 3): Preterm `<34 wk` prints `OR = 4.31 (0.81, 2.88)` (upper bound `22.88` satisfies `sqrt(0.81 × 22.88) = 4.305`).
- **`PMC3098375.1`** (`REV37500-007..008`, `non_asthma_broad`, Table 2): Prints `4/23 (19%)` and `17/23 (81%)` vs exact `17.4%` and `73.9%` (`4/21 = 19.0%` and `17/21 = 81.0%` match the `n = 21` group rows above).

## 3. Additional Confirmed Errors (`7`) and Parser False Positives (`4`)

- **Other confirmed errors (`7`):** `PMC3138433.1` (`1/44 [21.2%]` vs `2.3%`, unchanged in v2), `PMC3102632.1` (`P = 76` for `.76`), `PMC2861010.1` (`2/33 [9%]` vs `6.1%`), `PMC2679729.1` (`2.94** [1.48–2.80]`), `PMC2726292.1` (`2`: `14/293 [4.9%]` vs `4.8%`, `20/287 [6.8%]` vs `7.0%`), and `PMC2689460.1` (`60/64 [95%]` vs `93.8%`).
- **Parser false positives (`4`, all `direct_asthma`):** `PMC3219397.1` (`2` `M/F` `a/(a+b)` percentages noted above), `PMC2720948.1` (`chi2 = 9.367` misread as `P`; printed `Global P = 0.009` matches `df = 2`), and `PMC2717146.1` (`OR = 1.01` on phosphorus `'P'` row misread as a `p`-value; actual `p = 0.61`).
