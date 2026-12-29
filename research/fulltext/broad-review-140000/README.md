# Broad full-text review, records 140,001–145,000

The [screening inventory](../broad/files.csv) adds 5,000 retrievals in this slice (`4,821` parsed, `163` case reports skipped, `16` HTTP 404). The [candidate list](../broad/candidates.csv) contains 253 flags from 74 articles, including 8 pairs of test statistics and P values. The [review table](adjudications.csv) records each source, location, calculation, alternative explanation and limit under BREV140000-001 through BREV140000-253.

| Outcome | Direct asthma | Respiratory or allergy | Incidental mention | Other broad match | Total |
|---|---:|---:|---:|---:|---:|
| Numerical or table discrepancy | 0 | 54 | 49 | 16 | 119 |
| Column or scale mismatch in screening | 0 | 6 | 90 | 9 | 105 |
| Plausible denominator or rounding explanation | 0 | 11 | 8 | 10 | 29 |
| Unresolved | 0 | 0 | 0 | 0 | 0 |
| Total | 0 | 71 | 147 | 35 | 253 |

Of the 74 articles, none is primarily a direct human asthma study, 31 concern respiratory or allergy topics, 33 mention asthma incidentally in the XML text and 10 are other broad matches with no asthma mention. Sixty-four articles have at least one discrepancy among the selected entries. One flagged row concerns an asthma variable ([PMC10712312](https://pmc.ncbi.nlm.nih.gov/articles/PMC10712312/) Table 1 row 15, summarized below). These counts describe the flagged sample and cannot estimate prevalence across the literature.

## Findings that affect reported claims

- **Primary claims (3 flags):**
  - [PMC9349799, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9349799/) (BREV140000-056, `Admission to hospital`): prints `aOR = .14` outside its 95% CI `.22–.47`, repeated verbatim in the abstract Results.
  - [PMC10361286, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10361286/) (BREV140000-154, `WTOST`): both Table 3 and the abstract report `HR = 0.56, 95% CI 0.21–1.46, P < 0.001` despite the CI spanning `1.0` (assuming a log-Wald interval, `z = -1.17, p ≈ 0.241`).
  - [PMC11339618, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339618/) (BREV140000-238, `ApoH low`): both Table 4 and the abstract repeat `OR = 5.12 (2.02–1.94)`, a reversed and invalid interval (compatible with a dropped digit in `12.94`, `sqrt(2.02 * 12.94) = 5.113`).
- **Secondary claims (4 flags):**
  - [PMC8175305, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8175305/) (BREV140000-044, `LDL 5-year remission`): prints `11/14 (71.4%)` (exact `78.57%`; `10/14 = 71.43%`), repeated verbatim in the abstract.
  - [PMC11223334, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11223334/) (BREV140000-063, `Surgical route`): prints `OR = 2.36 (1.202–0.891)` vs abstract inverse `OR = 0.425 (0.202–0.891)` (`1/0.891 = 1.122`).
  - [PMC10926025, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10926025/) (BREV140000-156, `FOUR Respiration`): prints impossible `p = 1.55` (possible missing exponent) for `3.05 ± 0.97` vs `1.91 ± 1.42`. Methods specify independent t-tests (`211` enrolled, `204` analyzed at 3 months; exact per-timepoint `n` unprinted); at `n = 204` per group, pooled `t(406) = 9.46831, p = 2.37e-19`. Even under worst-case paired rounding bounds on the same `n >= 20` patients, `t >= 1.13 * sqrt(n) / 2.40` gives `p <= 0.04877`. Results assert only the GCS verbal component changed significantly.
  - [PMC11339618, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339618/) (BREV140000-237, `ApoH low`): prints `5.43 (2.21–3.4)` vs abstract `2.21–13.4` (`sqrt(2.21 * 13.4) = 5.442`), dropping a leading `"1"`. Two further rows in the same article (`BREV140000-235` and `236`) may also have missing leading digits, though the intended limits remain unverified.

## Asthma-variable flag in a non-asthma paper

- [PMC10712312, Table 1 row 15](https://pmc.ncbi.nlm.nih.gov/articles/PMC10712312/) (BREV140000-130, `Asthma (yes/no)`): prints `12/37 (24.5%)`. This is a `yes/no` count split (`12 / (12 + 37) = 12/49 = 24.49%`), classified as a screening mismatch along with 18 other `yes/no` rows in the same table. One row in the same table (`BREV140000-124`, `HAS`, `15/34 [30.0%]`) gives `15/49 = 30.61%` (`31%` nearest, `30%` only under integer truncation) and remains marked as a discrepancy.

## Alternative explanations, notices and versions

- **Large column or scale mismatches:** [PMC10021859](https://pmc.ncbi.nlm.nih.gov/articles/PMC10021859/) (40 flags, Tables 3–6) pairs standardized `Beta` with unstandardized `S.E`, while all 40 `B-/S.E` ratios are compatible with `t` after rounding. Unflagged table-integrity finding: all 12 numeric data rows in Table 6 (`Environmental domain`) duplicate Table 4 (`Psychological domain`) numerically, with 10 of 12 row labels changed, and the Table 6 footnote `SE = 1.971` matches Table 3. [PMC8042453](https://pmc.ncbi.nlm.nih.gov/articles/PMC8042453/) (20 flags) reports LC-MS/MS `peptide/spectrum (% sequence coverage)`. [PMC11124976](https://pmc.ncbi.nlm.nih.gov/articles/PMC11124976/) (8 flags) labels barometric pressure `P` alongside `T` and `RH`. [PMC7532379, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7532379/) (BREV140000-004 through 008, `n = 237, df = 235`) prints standardized `beta = t / sqrt(t^2 + 235)` alongside unstandardized `SE`, matching all 5 `Adj. R^2 = 1 - 236(1 - r^2)/235` and `p` values. [PMC8088592](https://pmc.ncbi.nlm.nih.gov/articles/PMC8088592/) (3 flags) prints exponentiated `Estimate`. [PMC10997695](https://pmc.ncbi.nlm.nih.gov/articles/PMC10997695/) (9 of 10 flags) prints subcategory count pairs `(a+b)/N`.
- **Coding, bootstrap, variance-component and double-truncation explanations:**
  - [PMC9287943, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9287943/) (BREV140000-050 through 054). Truncating both coefficients and standard errors toward zero and rounding t to two places can explain four of the five flags. This fits 21 of 22 reported tests. The Richest row still gives about 52.13 from the displayed inputs, far below 77.21.
  - [PMC11117421](https://pmc.ncbi.nlm.nih.gov/articles/PMC11117421/) (BREV140000-157 through 163): conditional double 2-decimal truncation toward zero of both `B` and `OR` reconciles all `44/44` `(B, OR)` pairs in Table 5 (vs `37/44` nearest rounding and `42/44` `B`-truncated only) and all `34/34` pairs in Table 6 (vs `30/34` nearest and `32/34` `B`-truncated only). Not uniquely proven without unrounded output.
  - [PMC9058859, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9058859/) (BREV140000-108 through 111): conditional `±1` effects coding reproduces all 4 `beta = ln(OR)/2`, `SE = ln(U/L)/7.84`, and `p` values.
  - [PMC8182347, Tables 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8182347/) (BREV140000-095, 096, 098, 099): Methods explicitly state that statistical significance and CIs were determined via 1,000-sample bootstrapping, explaining divergence from normal Wald `b/SE`. One row (`BREV140000-097`, Table 4 `CRP >= 7`) remains a discrepancy (`exp(1.61) = 5.0028` vs printed `4.88`).
  - [PMC9297543, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9297543/) (BREV140000-038, 039, 040): random-effect variance tests (`Variance / SE`) match one-sided normal `p` values (`0.003049`, `0.003025`, `0.004347` vs printed `0.003`, `0.003`, `0.0043`).
  - Rounding and display precision also account for [PMC10816093](https://pmc.ncbi.nlm.nih.gov/articles/PMC10816093/) (`067, 069, 071`, 2-step rounding), [PMC6913160](https://pmc.ncbi.nlm.nih.gov/articles/PMC6913160/) (`059, 060`, 1-dp zero-padded) and [PMC8484488](https://pmc.ncbi.nlm.nih.gov/articles/PMC8484488/) (`093`, printed Table 2 / XML wrap 3 `41/77 = 53.24675%` -> `53.25%` -> `53.3%` via 2-step `ROUND_HALF_UP`).
- **Pairs of test statistics and P values (8 flags):** 3 variance-component rows in [PMC9297543](https://pmc.ncbi.nlm.nih.gov/articles/PMC9297543/) (benign one-sided), [PMC9031927](https://pmc.ncbi.nlm.nih.gov/articles/PMC9031927/) (`036` compatible with a one-sided test or two-sided truncation; `035` discrepancy `t = 2.174, p = 0.002`), [PMC11015946](https://pmc.ncbi.nlm.nih.gov/articles/PMC11015946/) (`057` Pearson `chi2 = 0.651` mislabeled as `t`, retracted), [PMC10698426](https://pmc.ncbi.nlm.nih.gov/articles/PMC10698426/) (`085` `t = 0.040, p = 0.965` vs `0.9682` at illustrative `df = 78`), and [PMC10020859, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10020859/) (`247` `df = 14`, `0.1214/1.3126 = 0.092488 -> p = 0.92762`, nearest `0.928`, vs printed `0.920`; persists in v2).
- **Other notable discrepancies:** [PMC8915619, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8915619/) (`001` Depression `AOR = 1.80 [0.88–3.68], p = 0.020`, Wald `p = 0.105`, omitted from significant-predictor narrative), [PMC8143910, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8143910/) (`143` `5/22 = 22.73%` vs `22.8%`), [PMC11674708](https://pmc.ncbi.nlm.nih.gov/articles/PMC11674708/) (11 rows omit decimal points, `x10^3`, in XML Tables 9–10), [PMC10532060](https://pmc.ncbi.nlm.nih.gov/articles/PMC10532060/) (8 rows sum to 100% despite `1.5–2.4 pp` offset from `n/N`), and [PMC10816093](https://pmc.ncbi.nlm.nih.gov/articles/PMC10816093/) (with conditional count alternatives noted for `065` [`50/91`, `p = 0.1616`] and `072–073` [`112/955` vs `14/91`, `p = 0.3058`]; no raw substitution).
- **Retraction and errata (3 articles):**
  - [PMC11015946](https://pmc.ncbi.nlm.nih.gov/articles/PMC11015946/) (1 flag, `057`) is retracted via [PMC10977199](https://pmc.ncbi.nlm.nih.gov/articles/PMC10977199/) (PMID 38550110, `doi:10.1155/2024/9897420`, 20 March 2024, citing systematic manipulation indicators).
  - [PMC8484488](https://pmc.ncbi.nlm.nih.gov/articles/PMC8484488/) (1 flag, `093`, printed Table 2 / XML wrap 3) has an erratum ([PMC8484402](https://pmc.ncbi.nlm.nih.gov/articles/PMC8484402/), PMID 34550541, `doi:10.1007/s13555-021-00615-8`, October 2021) concerning printed Table 3 (XML wrap 4) `Dermatitis atopic 2 (1.5)`, distinct from `093`.
  - [PMC11339618](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339618/) (4 flags, `235–238`) has a funding-statement corrigendum ([PMC11339610](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339610/), PMID 39176083, `doi:10.3389/fimmu.2024.1472919`, 8 August 2024) that does not address Tables 2 or 4.
- **Second versions (3 articles in [versions.csv](../../discovery/pmc/versions.csv)):** [PMC10020859](https://pmc.ncbi.nlm.nih.gov/articles/PMC10020859/), [PMC8182347](https://pmc.ncbi.nlm.nih.gov/articles/PMC8182347/) and [PMC9601778](https://pmc.ncbi.nlm.nih.gov/articles/PMC9601778/) are table-identical between versions 1 and 2; all flagged values persist unchanged.

## Verification

Checked 29 December 2026 Eastern time against export `5337117a705bcde4a13c069da1b89c6a3d5fd7b1`. All 74 archived version 1 XML digests match the inventory. PubMed and Europe PMC returned records for all 74 articles. Crossref was not queried during this run because of an active rate-limit window. Additional publisher notices may exist.

Run from the repository root to compare locations, numbers and source hashes with the screening files.

```sh
python3 -B research/fulltext/verify_reviews.py broad 140000 145000 broad-review-140000
```
