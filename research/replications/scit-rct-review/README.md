# Independent Replication: `PMC3919950.1` and `PMC8761047.1/.2`

Access date: `2026-12-28`

Targets:
- **`PMC3919950.1`** (`PMID:24520258`, `DOI:10.3892/etm.2014.1469`, `sha256: edb0a71ccdf17922216f618b86e4193e634973734e4b6f33ab4c22b45269d5c8`, `59,283` B): Hui Y, Li L, Qian J, Guo Y, Zhang X, Zhang X. *Efficacy analysis of three-year subcutaneous SQ-standardized specific immunotherapy in house dust mite-allergic children with asthma.* *Experimental and Therapeutic Medicine* (2014); 7(3):630–634. No supplementary files listed in the XML.
- **`PMC8761047.1` / `.2`** (`PMID:35034305`, `DOI:10.1007/s11356-022-18558-8`): Ahmed AS, Ibrahim DA, Hassan TH, Abd-El-Azem WG. *Prevalence and predictors of occupational asthma among workers in detergent and cleaning products industry and its impact on quality of life in El Asher Men Ramadan, Egypt.* *Environmental Science and Pollution Research International* (2022); 29(23):33901–33908. `v1`: `87,865` B (`sha256: 35267ce64eff2a09501292b97b333cee3e061139e770a8cca1b1937dbee27676`); `v2`: `87,832` B (`sha256: af669a82312931d80dc3280878aa3c4471a8a89adcfeceace33d4aec17e0525d`). No supplementary files listed in the XML.

## 1. Deliverables

- [check_scit_rct_review.py](check_scit_rct_review.py): standalone Python 3 stdlib script embedding verbatim aggregate values extracted from the XML files; reproduces all four CSVs byte-identically in an isolated temporary directory without external files.
- [table_checks.csv](table_checks.csv): `56` rows covering all `28` `t`-test rows plus `Z`, adverse-reaction, unit, prose, and design checks in `PMC3919950.1`, and all tables (`Tables 1–6`), `Fig. 1`, and prose checks in `PMC8761047.2`.
- [alternative_explanations.csv](alternative_explanations.csv): `19` rows testing SD vs SE, Student vs Welch, paired (`df=29`, `44`) vs unpaired (`df=58`, `72`, `88`), one-sided vs two-sided bounds, rounding boxes, implied `df`, variance ratios, `Table 5` coefficient decompositions, and `Table 4` pooled sum-of-squares checks.
- [v1_v2_diff.csv](v1_v2_diff.csv): `9` rows capturing the complete diff between `PMC8761047.1.xml` and `PMC8761047.2.xml`.
- [notices_and_citations.csv](notices_and_citations.csv): `17` rows (`2` target notice summaries and `15` PubMed-linked citing articles checked via PubMed E-utilities and public PMC OA S3 XMLs).

## 2. `PMC3919950.1` Findings

- **Sample-size / degrees-of-freedom mismatch (`Tables I–II` vs stated `N = 90`):** Recomputing `P` from printed `t`-values across all `28` rows yields **`16/28` exact 3-decimal matches at `df = 58` (`n = 30 vs 30`)**, `10/28` at completer `df = 72` (`n = 36 vs 38`), and `6/28` at stated `df = 88` (`n = 45 vs 45`). All **`12/12` rows in `Tables I–II`** plus `2/2` baseline rows in `Table III` match `df = 58` within `±0.0005`. Furthermore, all **`4/4` `Table II` (`ICS doses`) `t`-values** match Student's `t` computed directly from printed means and SDs at **`n = 30 vs 30`** (`implied n/group = 30.04, 29.89, 30.04, 30.01`; vs `−0.843` to `−3.080` at `n = 45 vs 45`).
- **`10/10` flagged post-baseline `t, P` pairs (`Table III` Y1–Y3, `Table IV` BL–Y2, `Table V` Y1):** None match `df = 88`, `df = 72`, `df = 58`, paired `df = 44`/`29`, Welch `t`, SD-vs-SE substitution, or rounding boxes. **`9/10` have printed `P` below even the asymptotic one-sided normal (`z`) limit** (mathematically impossible for any positive `df`); the sole exception, `Table IV` Year 2 (`t = 2.324, P = 0.018`), fits only a one-sided test at `df = 13.74`. Across `Tables III–V`, the raw printed means and SDs still produce `P < 0.05` at `n = 45 vs 45` and `n = 36 vs 38` for all Year 2–3 endpoints, but **`Table V` Year 2 IgE (`80.4 ± 14.2` vs `90.3 ± 25.6`) crosses to non-significant (`P = 0.0691`) at `n = 30 vs 30`**.
- **Duplicated, swapped, and mismatched statistics:** `Table I` `Serum IgE` (`R11`) and `PEF value (%)` (`R12`) print identical `t = 0.074, P = 0.941`, while `Table IV` Baseline (`C2`) prints `t = 0.941, P = 0.074` (digit swap) and `Table IV` Year 1 (`C3`) prints `t = 1.346` (same magnitude as `Table II` Year 1 `t = −1.346`). `Table I` `ICS` baseline (`R10`) prints `t = −1.775, P = 0.081`, whereas `Table II` (`C2`) prints `t = −0.689, P = 0.494` for identical means and SDs. `Table I` control baseline IgE (`90.9 ± 19.2`) differs from `Table V` (`92.6 ± 24.5`).
- **`Z`-test mismatches:** `Table I` `Gender` (`24/45 vs 22/45`) prints `Z = −1.026, P = 0.305` (two-proportion `Z = 0.422, P = 0.673`), and Results ICS discontinuation (`13/45 [28.9%] vs 9/45 [20.0%]`) prints `Z = −2.327, P = 0.020` (two-proportion `Z = 0.981, P = 0.327`; Fisher exact `P = 0.462`). Adverse reactions (`203/1,735 = 11.7%`) match exactly.
- **Units, prose, and study-design contradictions:** `Table I` reports baseline PEF as `%` while `Table IV` reports the same values as `(l/min)`. Results prose says Year 1–2 IgE showed no difference (`P = 0.897`, `P = 0.665`, values resembling within-control comparisons), contradicting `Table V` Year 2 (`P = 0.024`) and the Abstract. Discussion says PEF values were *lower* in the treatment group (reversed vs `Table IV`: `91.3` vs `81.6`). Design descriptions conflict across sections: Methods calls it randomized, double-blind, placebo-controlled (yet states controls received a desensitization vaccine), Abstract says controls received ICS alone, and Discussion calls it both an open clinical observation (ITT) and a three-year retrospective study. Exclusion criterion `(iii)` contradicts inclusion criterion `(v)`, and `>800 g beclomethasone` omits `μ`.

## 3. `PMC8761047.1` → `.2` Diff and Findings

- **Exact `v1` vs `v2` diff ([v1_v2_diff.csv](v1_v2_diff.csv)):** `PMC8761047.1.xml` and `PMC8761047.2.xml` have **identical abstract, body text, all `6` tables, and references**. All `8` changed XML fields are PMC repository/collection metadata (`pmc-domain-id: 3814 → 365`, `pmc-domain: phenaturepg → springeropen`, `pmc-collection-title: "Springer Nature - PMC COVID-19 Collection" → "Springer"`, version/archive/issue IDs, and `pmc-last-change: 2026-05-29 → 2026-07-07`). Version `2` is therefore a PMC re-deposit, not a scientific correction.
- **`Table 5` `R5` (`Female gender`, persists in `.2` and Abstract):** `Positive history of atopy` (`R3`) and `Manually working` (`R4`) satisfy standard SPSS Wald logistic regression relations (`exp(B)`, `(B/SE)²`, `P`, and `95% CI`). `Female gender` (`B = 0.434, SE = 0.175, Wald = 5.662, P = 0.047*, OR = 1.397, 95% CI 1.092–1.96`) conflicts across all five columns:
  - From `B = 0.434, SE = 0.175`: `OR = 1.543 (1.095–2.175), Wald = 6.150, P = 0.0131` (lower CI `1.095` near printed `1.092`).
  - From `OR = 1.397 (B = 0.334), SE = 0.175`: `95% CI = (0.991–1.969), Wald = 3.650, P = 0.0561` (**crosses `1.0`, non-significant**; upper CI `1.969` near printed `1.96`).
  - From printed `CI = (1.092–1.96)`: geometric midpoint `OR = 1.463`, implied `SE = 0.1492`.
  - From printed `Wald = 5.662`: implied `P = 0.0173`, not `0.047`.
  - For context, univariate `Female gender` derived from `Fig. 1` counts (`78/186` vs `198/594`) yields `χ² = 4.584, P = 0.0323`, `OR = 1.444 (1.031–2.024)`.
- **`Table 4` `R3` vs `Table 1` (`Duration of work`):** `Table 1` prints `7.79 ± 3.86` (total `SS = 11,606.8`), whereas `Table 4` prints `8.03 ± 2.96` (`N = 504`) and `7.76 ± 2.38` (`N = 276`), pooling to `7.934 ± 2.770` (total `SS = 5,977.8`, roughly half of `Table 1`). Printed `t = 1.718, P = 0.091` also disagrees with both Student (`t = −1.302, P = 0.1932`) and Welch (`t = −1.387, P = 0.1660`).
- **Prose inversions and consistent checks:** Results prose inverts both `Table 3` percentages, reporting `66.5%` on long-term treatment (actually `No`; `YES = 33.5%`) and `82.7%` changed work (actually `No`; `Yes = 17.3%`). Discussion states `7%` PPE (`Table 1`: `7.8%`) and `20%` smokers (`Table 1`: `24.0%`). All `Table 1–3` percentages, `Table 4` `Age` and `χ²` tests (including the legitimate `427/77` overlap in non-OA `Occupation` and `Atopy`), and `Fig. 1` (`χ² = 4.58, P = 0.032`) reproduce accurately. `Table 6` QoL `t`-values (`25.47, 26.33, 0.53, 3.44, 21.60`) align more closely with Welch unequal-variance `t` (`25.62, 26.43, 0.56, 3.60, 22.00`) than Student `t` (`29.35, 29.26`), consistent with Levene-switched SPSS output.

## 4. Notices and Downstream Citations (`2026-12-28`)

- **Notices:** `0` retractions, errata, or expressions of concern across PubMed `CommentsCorrectionsList`, CrossRef `update-to`/`updated-by`, and OpenAlex `is_retracted` for both targets (`PMC3919950`: PubMed `13`, CrossRef `22`, OpenAlex `27` citations; `PMC8761047`: PubMed `2`, CrossRef `11`, OpenAlex `16` citations). OpenAlex citing-works list queries returned HTTP `429`.
- **PubMed-linked citing XML checks (`10/15` checked via PMC OA S3; `4` HTTP `404` absent from public OA S3, not inferred as paywalled; `1` without PMCID):**
  - **`PMC3919950`:** Cited by `PMC7317851` (2020 EAACI User's Guide, `ref 374`) for steroid-sparing effect and grouped among **DBPCRTs** (contrasting with Discussion's open/retrospective wording); cited by `PMC7924476` (2020 NAEPP Focused Updates, `ref 203`) within `199–203` for Recommendation 17; cited by `PMC10801290` (`ref 62`) as placebo-controlled in `90` children; listed as `SCIT+ICS 45, ICS+placebo 45` in `PMC13544763` (`ref 138`); included inside study ranges in `PMC12964469` (2026 meta-analysis, `29 RCTs [10–38]`) and `PMC10310999` (2023 *Front Pediatr*, `B23`); **excluded after full-text review** by `PMC5770836` (2017 *BMJ Open*, `ref 36`). None of the `8` checked citing XMLs quote the flagged `t`/`P` values directly.
  - **`PMC8761047`:** `PMC12325056` (`ref13`) cites it for background smoke-related vulnerability and `PMC10379107` (`ref B24`) cites it solely for spirometry protocol. Neither quotes `Table 5` regression values or inverted `Table 3` prose percentages.

## 5. Limits

- Raw participant-level data and original SPSS outputs are unavailable, so it cannot be determined which column or statistic contains the entry error in either paper.
- OpenAlex citing-works endpoints returned HTTP `429`, so citation context inspection covers PubMed-linked citing records only (`10/15` available in public PMC OA S3 XML). Per-study extraction tables in `PMC12964469` and `PMC10310999` reside outside the retrieved main XML (supplements/figures not inspected here).
- This report documents numerical and reporting discrepancies only; it makes no inference regarding intent or cause.

## Reproduction

```bash
python3 -B check_scit_rct_review.py --out .
```
