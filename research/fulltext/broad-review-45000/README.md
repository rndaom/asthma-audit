# Broad Full-Text Numerical Audit Review (Rows `45001..50000`: `52` Articles, `272` Items)

**29 December 2026 update.** The [later comparison](../listed-broad/README.md) supersedes the interpretation of [BREV45000-177](adjudications.csv) in the original counts below. [LB-0031](../listed-broad/adjudications.csv#L32) treats it as a screening mismatch. In [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12309626/#Tab2), the next interaction has standardized beta 0.121 and limits centered at 0.3375, matching the raw coefficient 0.337 in the text. For the flagged row, converting beta 0.189 using Table 1 gives an approximate raw coefficient of 0.189 × 2.28 / 0.52 = 0.829, inside 0.272–1.409. The original ledger retains its 28 December classifications.

Check date: `2026-12-28`
Input: 1-based data rows `45001..50000` of [`../broad/files.csv`](../broad/files.csv) matched against [`../broad/candidates.csv`](../broad/candidates.csv), yielding **52** unique flagged documents and **272** exact candidates (**257** `flags` + **15** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**272** rows, `BREV45000-001`..`BREV45000-272`, exact **25** columns matching `review-2500`–`broad-review-40000`; `52/52` S3 OA `.1` XMLs `sha256_verified = true`, plus `PMC12309626.2.xml`; exact `272/272` closure; zero patient-identifying data).

## 1. Verdict Summary (`272` Items across `52` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `parser_false_positive_column_or_unit_mismatch` | **142** | `125` `incidental_mention`, `10` `non_asthma_broad`, `7` `adjacent_respiratory_or_allergy` |
| `confirmed_numerical_or_table_error` | **90** | `51` `adjacent_respiratory_or_allergy`, `36` `non_asthma_broad`, `3` `incidental_mention` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **40** | `26` `non_asthma_broad`, `14` `adjacent_respiratory_or_allergy` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **272** | Exact `272 / 272` closure (`257` `flags` + `15` `pairs`) |

**Triage tier breakdown ([`../triage_broad.py`](../triage_broad.py), `272 / 272` exact closure):**
- `tier1_title_abstract_keyword_table`: **`119`** (`43.8%`)
- `tier2_body_high_signal`: **`20`** (`7.4%`)
- `tier3_incidental_or_reference_only`: **`133`** (`48.9%`)

**Cumulative `broad` context (`1..50,000`):** Across all `50,000` screened broad records (`519` flagged articles, `2,070` items; `T1 = 958`, `T2 = 596`, `T3 = 516`; `discrepancy = 1,068`, `explanation = 315`, `parser = 680`, `unresolved = 7`; `402` articles with confirmed discrepancies), **`3 / 519` (`0.58%`)** flagged documents are `direct_asthma` (`0` in this batch; `2` with confirmed discrepancies cumulatively: `PMC13297123.1` and `PMC11937007.1`).

**Document relevance, version, and notice status (`52 / 52` articles):**
- Unique documents by relevance: **`0`** `direct_asthma` (`0/52` mention asthma in title or abstract), `29` `adjacent_respiratory_or_allergy`, `20` `non_asthma_broad`, `3` `incidental_mention`. **39 / 52** documents carry at least one `confirmed_numerical_or_table_error` (`23` `adjacent_respiratory_or_allergy`, `15` `non_asthma_broad`, `1` `incidental_mention`).
- `affects_conclusion`: **`yes = 4`** (`BREV45000-252..255`, `PMC13433200.1`), `no = 265`, `no_minor_table_rounding = 3` (`PMC11926419.1`).
- **PMC version inventory & notices (`52 / 52`):** **51 / 52** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** and are absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)* **1 / 52** (`PMC12309626`) has `versions = 1|2` (`current = 2`); the flagged mismatch persists unchanged in `PMC12309626.2.xml`. **1 / 52** carries a published erratum in PubMed (`PMC10630778.1`: `ErratumIn PMID:38317770`, `PMC10840094`).

## 2. Standout Findings (Reporting Conflicts vs Reevaluation-Supported Conclusions)

All interpretations report factual numerical conflicts without attributing intent and remain conditional where raw data or software output are absent:

- **`PMC13433200.1`** (`4` confirmed, **`affects_conclusion = yes`**, `adjacent_respiratory_or_allergy`, *Frontiers in Immunology* 2026): Table 11 (`Multivariate regression analysis`) prints `Age` (`B = 1.463, SE = 0.792, Wald = 4.156, P = 0.016, OR = 3.594 [1.836–8.354]`) and `Basal oxygenation status` (`B = 1.265, SE = 0.673, Wald = 3.269, P = 0.024, OR = 2.843 [1.433–5.192]`). Recomputed `exp(B)` disagrees with `OR` (`4.319 vs 3.594`, `3.543 vs 2.843`), and `(B/SE)^2` yields `p = 0.0647` (`3.412`) and `p = 0.0602` (`3.533`, matching printed `Wald = 3.269 → p = 0.0706`), crossing `0.05`. Both variables are cited in Results and Discussion as risk factors for lung function (wording tightened from `"Conclusion"` during verification). Unflagged `Combination therapy` in the same table (`B = –0.389, SE = 0.735, Wald = 0.435, P = 0.002, OR = 0.516`) likewise conflicts with `exp(B) = 0.678` and `p = 0.597`.
- **`PMC12536849.1`** (`5` confirmed + `4` benign, `adjacent_respiratory_or_allergy`, *Sarcoidosis Vasc Diffuse Lung Dis* 2025): Table 2 prints `OR = exp(-B)` beside CIs for `exp(+B)` on all five negative-coefficient rows (`Gender`: `B = -2.918, OR = 18.518 [0.012–0.236]`; `Dry Eye`: `B = -3.908, OR = 50 [0.005–0.074]`; `Smoking History`: `3.861`; `Anti-SSA`: `2.80`; `Dyspnea and/or Coughing`: `7.69`). The four `beta_wald_p` rows omit `<` on `P = 0.001` (`benign`).
- **`PMC10630778.1`** (`6` benign, `adjacent_respiratory_or_allergy`, *World Allergy Organization Journal* 2023): Table 6 consistently prints `(upper, lower)` CIs centered on `β`; `ErratumIn PMID:38317770` (`PMC10840094`) retains the same ordering.
- **`PMC12309626.1/.2`** (`1` confirmed, `non_asthma_broad`, *Journal of Behavioral Medicine* 2025): Table 2 `Superwoman schema` prints `0.189 [0.272, 1.409], p = .004`, verified unchanged in `PMC12309626.2.xml`.
- **`PMC11926419.1`** (`58` parser FPs + `3` minor confirmed, `incidental_mention`, *Acta Odontol Scand* 2025): Tables 1–2 invert numerator/denominator as `N/n` (`58/61` match `n/N`); `3` remain off by truncation (`41/12 [29.2%]`, `78/12 [15.3%]`, `16/3 [18.6%]`).
- **`PMC12566731.1`** (`61` parser FPs, `incidental_mention`, *Pharmaceutics* 2025): Table 5 prints `e/n (%)` where `% = 100*n/N` (`61/61` match).
- **`PMC11499180.1`** (`6` confirmed + `11` benign ceiling-rounded, `non_asthma_broad`, *Frontiers in Neurology* 2024): `6/57 (21.05%)` (`12/57 = 21.05%`), `9/59 (28.81%)` (`17/59 = 28.81%`), `23/116 (18.93%)`, and `1/14 (7.41%)` transposition of `7.14%`.
- **Additional standout confirmed findings:** `PMC13678416.1` (`5` `t_pairs`: `B/SE` vs `t` vs `p` across Tables 8–9), `PMC13332769.1` (`5` `t_pairs`: all `p` below two-sided normal bound, e.g., `t = 0.270, p = 0.537` vs `0.787`), `PMC13512677.1` (`5`: `189/891 [21.1%]`, `862/891 [96.4%]`, `463/891 [51.8%]`, `736/891 [82.4%]`), `PMC11986260.1` (`4`: `1.7 [0.2–1.4]`, `4.4 [1.3–3.4]`, `3.7 [1.2–2.7]`, `p = 1.2`), `PMC12305526.1` (`4`: `146/419 [29.7%]`, `147/270 [53.6%]`, `156/215 [56.9%]`, `19/274 [7.0%]`), `PMC10829809.1` (`4`: `3/15 [19%]`, `5/18 [31%]`, `4/14 [45%]`, `4/19 [20%]`), `PMC13387459.1` (`3`: Constant `B = -4.587, OR = 16.256`; `OR = 1.761 vs exp(0.540) = 1.716`), `PMC13116835.1` (`3`: reversed CIs excluding mean difference: `0.20 [-0.01; -0.41]`, `2.00 [-13.50; -18.00]`, `0.55 [-0.15; -1.05]`), `PMC11927482.1` (`3`: CIs strictly `<1.0` with `P = 0.99, 0.980, 0.639`), and `PMC13100486.1` (`3`).
- **Notable parser false positives (`23` outside `PMC11926419`/`PMC12566731`):** `PMC13873626.1` (`6`) and `PMC12115644.1` (`3`) where column/row label `"P"` denotes phosphorus, `PMC12679197.1` (`6`: standardized `Beta` vs unstandardized `B`), `PMC13335227.1` (`4`), `PMC10033600.1` (`2`), and `PMC12588812.1` (`2`).
- **Notable benign (`30` outside `PMC10630778`/`PMC12536849`):** `PMC11499180.1` (`11` 2-dp ceiling rounding), `PMC13893812.1` (`9` 2-dp ceiling rounding, `+0.005..+0.011 pp`), `PMC13460135.1` (`4`), `PMC11502449.1` (`2`), `PMC13409577.1` (`2`), `PMC13108341.1` (`1`), and `1` single-item row.
