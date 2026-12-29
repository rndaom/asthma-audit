# Replication check: direct-asthma-multiflag-4

Independent verification of five sole-`v1` PMC Open Access `.1.xml` articles flagged with three confirmed numerical or table errors each in earlier screening passes. All five have zero overlap with `research/abstracts/` and are listed as sole `v1` records in `research/discovery/pmc/versions.csv`. Checks describe arithmetic, internal consistency, notices, and citing-article propagation without inferring intent.

## Targets and SHA-256 checksums

| Target | PMID | DOI | Journal (Year) | Bytes | SHA-256 | Prior batch |
|---|---|---|---|---:|---|---|
| `PMC11243052.1` | `38999820` | `10.3390/nu16132070` | *Nutrients* (2024) | 142,567 | `2739009ed69d922de418b4722788f355611e66b7816c63023f00fd7a127f7cf8` | `review-7500` |
| `PMC11252059.1` | `39021605` | `10.3389/fnut.2024.1402635` | *Front Nutr* (2024) | 146,847 | `ac6f2e848043702e79ce43b917f0766378cf62cdacef39175082ebfcdf42c1a7` | `review-7500` |
| `PMC12584834.1` | `41178590` | `10.1080/07853890.2025.2581812` | *Ann Med* (2025) | 142,721 | `c7e6a7dcd49c5cb1663217e1dd894fc1624817a253802d64b7cd9961085fa658` | `review-2500` |
| `PMC4807945.1` | `27051275` | `10.2147/PPA.S98637` | *Patient Prefer Adherence* (2016) | 67,439 | `8c51a01d6662aa879b55dee82fcf8bd42340a5f9e69dd219e88d2874a1f80e02` | `review-30000` |
| `PMC6875483.1` | `31743966` | `10.4168/aair.2020.12.1.86` | *Allergy Asthma Immunol Res* (2020) | 141,458 | `71bca00f4ddbd291f610479a2ed06beb468538318766c487b2fd56c0735668b6` | `review-25000` |

## Key findings

Row locators in [table_checks.csv](table_checks.csv) use zero-based XML `<tr>` indices (`tr0` is the first header row).

1. **`PMC11243052.1` (*Nutrients* 2024, systematic review):**
   - Table 3 `Shu et al., 2022 [18]` (`tr5`–`tr9`) prints `p = −0.062` (Total cholesterol), `p = 0.136` (Triglycerides), `p = −0.199` (HDL-C), `p = −0.018` (LDL-C), and `p = 0.154` (Total/HDL-C ratio). Three values are negative (outside `[0, 1]`), consistent with signed correlation or regression coefficients mislabeled with `p =`. The primary abstract (`PMID:38468625`, `PMC10900037`) reports standardized regression coefficients (e.g., HDL-C Model 3 `Sβ = −0.224`, `95% CI −0.448 to −0.001`, `P = 0.049`). Its full XML was not returned by PMC `efetch` (metadata/abstract only, 8,090 bytes) or PMC OA S3 (HTTP `404`).
   - Table 3 `Tang et al., 2022 [10]` (`tr20`–`tr23`) matches the primary open-access XML (`PMC8899503`, `PMID:35265637`) abstract verbatim (`TG β = −0.005`, `LDL β = −0.003`, `TC β = −0.002`, `HDL β = 0.004`, all `P < 0.001`).
   - Editorial notes: Table 2 uses European decimal-point thousands separators (`n = 502.505`, `n = 2.544`, `n = 24.853`), Barochia sex percentages sum to `99%` (`64% + 35%`), and four study years differ by 1 year between Tables 2 and 3.

2. **`PMC11252059.1` (*Front Nutr* 2024, NHANES 2017–2018, `n = 4,499`):**
   - Table 3 reports three impossible 95% CIs where the upper bound is below the lower bound and point estimate: WQS Chronic bronchitis `0.92 (0.86, 0.098), p = 0.04`, WQS Asthma `0.95 (0.92, 0.099), p = 0.01`, and qgcomp Chronic bronchitis `0.49 (0.33, 0.074), p = 0.00`. Removing an extra decimal zero (`0.98`, `0.99`, `0.74`) yields geometric means `0.918`, `0.954`, and `0.494` with log-Wald `P` values `0.0123`, `0.0061`, and `0.0005` (`P(geom) = 0.0103`, `0.0125`, `0.0006`). The other three Table 3 rows (`WQS Emphysema`, `qgcomp Emphysema`, `qgcomp Asthma`) are ordered normally.
   - Five weighted-percentage blocks in Table 1's Emphysema non-patients column (`n = 4,424`) fail to sum to `100%`: Family income `104.4%` (`+4.4 pp`), BMI `96.8%` (`−3.2 pp`), Physical activity `103.5%` (`+3.5 pp`), HEI Tertile `98.9%` (`−1.1 pp`), and HEI Quartile `98.8%` (`−1.2 pp`).
   - Table 2 omits `*` significance markers on two intervals excluding `1.0` (`Emphysema Q4` unweighted `0.27 (0.10, 0.65)` and `Asthma Q3` crude weighted `0.67 (0.48, 0.94)`).

3. **`PMC12584834.1` (*Ann Med* 2025, EGPA benralizumab, `n = 33`):**
   - Four table count/percentage mismatches: Table 2 baseline LAMA `27/33 (75.5%)` vs exact `81.82%` (`Table 1` and baseline prose report `25 [75.7%]`; follow-up prose reports `67.7%`, equal to 12-month LAMA `21/31`), Table 2 24-month local nasal medication `21/25 (87.5%)` vs exact `84.00%` (`21/24 = 87.50%`), Table 3 12-month asthma exacerbations `7/31 (21.9%)` vs exact `22.58%` (`7/32 = 21.88%`), and Table 4 primary failure `2/12 (15.4%)` vs exact `16.67%` (Results prose states `2 patients (16.7%)`; listed reasons sum `2 + 9 + 1 + 1 = 13` vs `n = 12`).
   - Additional internal inconsistencies: Table 1 age at EGPA diagnosis `52 (41–48)` places the median above the upper IQR; Table 3 baseline `FEF 25–75` prints `90 (81.5–102)`, a verbatim duplicate of baseline `FVC (%)` despite different sample counts (`n = 28` vs `n = 31`); Table 5 reports `90%` OCS discontinuation, which matches `(30 − 3)/30 = 90.0%` rather than the 36-month off-OCS proportion `17/20 = 85.0%` implied by Table 2 (`3/20 = 15.0%` on OCS); and Results prose reports `six (7.8%)` concomitant immunosuppressants (`6/33 = 18.18%`), `"no significant changes"` for nasal/LAMA despite Table 2 `p = 0.019` and `p = 0.036`, and `"25 months"` for the 24-month time point.

4. **`PMC4807945.1` (*Patient Prefer Adherence* 2016, `n = 126`):**
   - In Table 2, the first four rows (`tr1`–`tr4`) reproduce `exp(B)`, CI-implied `SE`, and log-Wald `P` closely. The final two rows diverge sharply:
     - `Phlegm grade ≤5` (`tr5`): `B = −1.13`, `SE = 8.50`, `OR = 0.32 (0.09–0.98)`, `P = 0.04` (`exp(B) = 0.323`, `geom = 0.297`, `SE_ci = 0.609`, `Wald P(B/SE) = 0.8942`, `Wald P(B/SE_ci) = 0.0636`, `Wald P(geom/SE_ci) = 0.0462`).
     - `Rhinitis/rhinosinusitis` (`tr6`): `B = −1.30`, `SE = 3.81`, `OR = 1.27 (0.07–0.97)`, `P = 0.04` (`exp(B) = 0.273` vs printed `1.27`, `geom = 0.261`, `SE_ci = 0.671`, `Wald P(B/SE) = 0.7329`, `Wald P(B/SE_ci) = 0.0526`, `Wald P(geom/SE_ci) = 0.0449`).
   - Testing whether printed `SE` values are Wald chi-square statistics gives `3.76` (near `3.81`) for Rhinitis but `3.44` (not `8.50`) for Phlegm.
   - In Table 1, Combination therapy Total prints `93 (73%)`, whereas `Success 61 + Failure 22 = 83` and `Salmeterol 57 + Formoterol 26 = 83`; Formoterol prints `39%` (`100% − 61%`) rather than `26/93 = 28.0%` or `26/83 = 31.3%`.

5. **`PMC6875483.1` (*Allergy Asthma Immunol Res* 2020, `n = 667`):**
   - Table 3 Family history of allergic diseases Total prints `466/652 (28.5%)`, the exact complement of `466/652 = 71.47%` (`100% − 71.47% = 28.53%`; subgroups are `69.1%`, `72.3%`, `73.9%`).
   - Table 3 Current FA prints Mild persistent `24/236 (9.2%)` (exact `10.17%`; `24/260 = 9.23%`), Mod/sev persistent `19/154 (11.9%)` (exact `12.34%`; duplicates Total `79/663 = 11.92%`), and subgroup denominators sum to `639` vs printed Total `663` (`+24`).
   - Table 4 Current cat ownership Total prints `29/350 (4.5%)` (exact `8.29%`; subgroup denominator sum `246 + 251 + 153 = 650` gives `29/650 = 4.46%`).
   - Cross-table mismatches between Table 3 and Table 2: Table 3 Age Total prints `9.47 ± 4.23` vs Table 2 `8.90 ± 2.59` (Table 3 subgroup weighted mean `8.962`, pooled SD `2.588`); Table 3 Male subgroup sum is `442/667 (66.27%)` vs Table 2 `445/667 (66.7%)`.
   - Two non-error checks: Table 5 `DFEV1 (L)` mild persistent `0.1827 (0.003–12.775)` is consistent with 3-decimal rounding (`0.1827² / 12.775 = 0.00261`); Table 6 `Dog ownership + sensitization` vs mild persistent prints `P = 0.012` vs Wald `P = 0.0214`, compatible with a likelihood-ratio test on a sparse cell (`2/244` vs `13/254`).

## Notices and citing-article check

PubMed `efetch` and CrossRef work metadata (access date `2026-12-28`, HTTP `200` for all 5 targets) show **zero** retractions, errata, corrigenda, or expressions of concern (`CommentsCorrections = []`, `updated-by = []`, `update-to = []`). OpenAlex single batch DOI lookup returned HTTP `429` (no retry loop).

Across PubMed `elink` (`pubmed_pubmed_citedin`), the five targets have `37` unique citing records (`12`, `10`, `6`, `0`, `9`); CrossRef `is-referenced-by-count` values are `22`, `13`, `8`, `3`, and `14`. Of the `37` PubMed citing records, `35` have PMCIDs and all `35` were downloaded from PMC OA S3 (`HTTP 200`, sequential `>= 1.3s` spacing); `2` lack PMCIDs and were checked by abstract only. None of the `37` citers carries a retraction/correction/EOC publication type.

Two citing full-text articles echo flagged or mismatched values:
- `PMC7546904` (`PMID:33102407`, *Front Pediatr* 2020, citing `PMC6875483`) repeats Table 3 Total's inconsistent `mean age 9.47 ± 4.23 years` (rather than Table 2 `8.90 ± 2.59` or subgroup-derived `8.96 ± 2.59`).
- `PMC13332705` (`PMID:42403856`, *Cureus* 2026, citing `PMC12584834`) writes `"corticosteroid dependence reducing from 90.9% to 15.4% in 33 patients with EGPA [20]"`, whereas `PMC12584834` Table 2 reports `3/20 (15.0%)` on OCS at 36 months (`15.4%` appears only in Table 4 for primary failure `2/12`).

In addition, `PMC12480151` (`PMID:41332449`, KAS cohort overview, `n = 674`) reports `Age 9.0 ± 2.6` and `Male 445/674 (66.0%)`, echoing `PMC6875483` Table 2 (`445` males) rather than Table 3's sum (`442`).

## Files and reproduction

- [check_direct_asthma_multiflag_4.py](check_direct_asthma_multiflag_4.py): standalone Python 3 stdlib script (`--out DIR`) generating all three CSVs with no external or cached-file runtime dependency.
- [table_checks.csv](table_checks.csv): 45 check rows covering flagged items, non-flagged comparators, bonus table checks, and cross-table comparisons.
- [alternative_explanations.csv](alternative_explanations.csv): 6 structured tests of alternative hypotheses.
- [notices_and_citations.csv](notices_and_citations.csv): 5 target summaries + 37 PubMed citing records (`42` rows).

Reproduce from a clean directory:

```bash
python3 -B check_direct_asthma_multiflag_4.py --out /tmp/multiflag4-check
```

## Limitations

- Primary raw datasets and statistical software outputs (R WQS/qgcomp, logistic regression outputs, cohort spreadsheets) are unavailable, so intended values for typos remain unconfirmed.
- `PMC10900037.1` (Shu & Wang 2022) was not accessible via PMC OA S3 (`HTTP 404`); `HTTP 404` does not distinguish access status from bucket absence.
- Sole-`v1` status in `versions.csv` and absence of PubMed/CrossRef notices do not exclude unindexed publisher updates.
- OpenAlex returned `HTTP 429` on the single batch check, and `2/37` PubMed citing records lacked PMCIDs (checked by abstract only).
