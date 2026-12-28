# Independent Replication: `direct-asthma-yes-2` (`6` PMC `.1.xml` Targets)

Access date: `2026-12-28`

All six target `.1.xml` files were reused from local verified caches with **6/6 exact SHA-256 matches** against `research/fulltext/direct/files.csv` and are sole `v1` records in `research/discovery/pmc/versions.csv`. Only `PMC7058133` lists a supplementary object (`361,984` B, `type=other`) in `research/supplements/objects.csv`; none list tabular XML supplements inside `<supplementary-material>`.

| PMCID | PMID | DOI | Journal (Year) | Bytes | `.1.xml` SHA-256 (prefix) |
| --- | --- | --- | --- | ---: | --- |
| `PMC11353067.1` | `39201964` | `10.3390/children11081029` | *Children* (2024) | `98,889` | `d1333ae8912c` |
| `PMC7058133.1` | `32175181` | `10.5696/2156-9614-10.25.200310` | *J Health Pollut* (2020) | `129,810` | `b828367db4ce` |
| `PMC7496314.1` | `32491255` | `10.1111/cpf.12647` | *Clin Physiol Funct Imaging* (2020) | `84,410` | `9616a49f9ca1` |
| `PMC8695657.1` | `34963832` | `10.7759/cureus.19810` | *Cureus* (2021) | `77,012` | `dc4bc0894ce3` |
| `PMC8909487.1` | `35283635` | `10.2147/JAA.S348369` | *J Asthma Allergy* (2022) | `89,887` | `feea20cd8349` |
| `PMC9911831.1` | `36778545` | `10.3389/fpubh.2023.1090474` | *Front Public Health* (2023) | `130,390` | `b6094d9940e0` |

## 1. Deliverables

- [check_direct_asthma_yes_2.py](check_direct_asthma_yes_2.py): standalone Python 3 stdlib script embedding verbatim aggregate inputs extracted on `2026-12-28`; reproduces all three CSVs byte-identically in an isolated temporary directory without external files.
- [table_checks.csv](table_checks.csv): `30` rows (`11` columns) covering every flagged cell plus additional main-table and prose discrepancies across all six studies.
- [alternative_explanations.csv](alternative_explanations.csv): `9` rows (`8` columns) testing copy/shift alignments, probit-to-logit scaling, Fisher exact tests, leading-digit typos, dropped scientific-notation exponents, and `df = 58` `t`-test bounds.
- [notices_and_citations.csv](notices_and_citations.csv): `31` rows (`17` columns): `6` target notice summaries and `25` PubMed-linked citing articles checked via PubMed E-utilities and public PMC OA S3 XMLs.

## 2. Study-by-Study Findings

1. **`PMC11353067.1` (`PMID:39201964`, *Children* 2024):**
   - `Table 2 R11` (`Hispanic` mortality) prints `OR = 0.54 (0.25 to 1.17), p = 0.001`: the `OR (95% CI)` is **identical to `R13` (`Allergic Rhinitis`, `p = 0.11`)**, while `p = 0.001` matches `R10` (`African American`) directly above. Wald `P` from the CI is `0.1185`. `R12` (`Others`) prints `0.55 (0.28–1.07), p = 0.94` vs Wald `P = 0.0780`.
   - `Table 4 C4` (hospitalization charges): **12/13 adjacent non-reference rows** have printed lower limits matching the symmetric lower bound (`2 × est − UL`) of the **preceding** row within `±0.05` (confirmed 1-row downward shift). `R19` (`OSA`) prints `10,479.49 (−1093.18 to 10,848.08)`, whereas symmetric `LL = 10,110.90` matches the Abstract (`10,110 to 10,848`). The `Table 4` header also labels linear regression coefficients `"Odds Ratio (95% CI)"`.
   - `Table 1 R21` prints OSA mortality as `1%` instead of `14/11,454 = 0.122%` (`8.2×` higher); Sex/Race/Insurance sums fall slightly below group totals (`11,453` vs `11,454` in OSA).

2. **`PMC7058133.1` (`PMID:32175181`, *J Health Pollut* 2020):**
   - `Table 4 R7` (`Polluted river water`) prints `b = 0.352* (SE = 0.184)` and `OR = 1.565 (0.308–1.039)`. All `12/13` sibling rows follow Amemiya probit-to-logit scaling `OR = exp(c × b)` with `c ∈ [1.515, 1.833]`. For `R7`, the CI geometric mean is `0.566`, giving `ln(geom) / b = −1.618` (exact negated factor, matching `Table 3` correlation `r(Ast, Wq) = −0.07`). Both the leading digit (`1.565` vs `0.566`) and the positive coefficient/prose direction conflict with the printed CI.
   - `Table 1` binary SD check: `4/10` coded `(0/1)` variables match `√(p[1−p])` within `0.001`, whereas `6/10` fall `0.060–0.198` below the Bernoulli SD (e.g., `Outdoor air pollution` `0.297` vs `0.489`; `No awareness` `0.290` vs `0.488`).

3. **`PMC7496314.1` (`PMID:32491255`, *Clin Physiol Funct Imaging* 2020):**
   - `Table 2 R4` (`10% fall of FEV1 among controls`, `100% MVV`) prints `2/70 (19%)` instead of `2.86%`. Fisher's exact test yields `P = 0.5783` for `2/29 vs 2/70` (matching printed **`0.58`**; `13/70` would give `P = 0.2186`), confirming `2/70` is the underlying count and `19%` was copied from `R2` (`14/72 = 19.44%`). `R3` (`0.2972 → 0.30`) and `R5` (`0.2929 → 0.29`) also match Fisher's exact.
   - `Table 1 R4` prints `42/134 (33%)` instead of `31.3%` (same value printed as `31%` in `R5` and `33%` in eczema prose).

4. **`PMC8695657.1` (`PMID:34963832`, *Cureus* 2021):**
   - `Table 4 R20` (`Paternal smoking`): unadjusted prints `1.75 (0.48–1.15), p = 0.19` vs raw `Table 2` `111/69 vs 123/57` giving `OR = 0.745 (0.48–1.15), P = 0.1848` (exact `0.75 → 1.75` leading-digit typo). Adjusted prints **`1.44 (0.22–0.86), p = 0.02`** vs CI geometric mean **`0.435`**, Wald `P = 0.0167` (`0.44 → 1.44` leading-digit typo). The **Abstract repeats `1.44 (0.22–0.86)` as *"higher among children with asthma"***, reversing the protective direction (`< 1.0`) of the CI and raw counts.
   - Additional catches: `Table 4 R16` (`Sibling asthma` adj) prints `1.26 (0.72–1.34), p = 0.99` (`geom = 0.982`); `R18` (`Maternal asthma` unadj) prints the reciprocal `0.63 (0.41–0.96)` of raw `Table 2` `OR = 1.583` (same reference flip in Abstract exclusive breastfeeding: `"46% lower ... OR = 1.85"`); `Table 3 R3:R4` sums `90 + 125 = 215` (printed `208`) and `90 + 55 = 145` (printed `138`), omitting `14` observations from the Total column.

5. **`PMC8909487.1` (`PMID:35283635`, *J Asthma Allergy* 2022):**
   - `Table 3 R38` (`ACT score Baseline`: `10.4 ± 3.4` [`n = 12`] vs `21.9 ± 2.8` [`n = 40`]) prints **`p = 1.69`** (impossible `> 1.0`). Student's `t = −11.87` (`df = 50, P = 3.65 × 10⁻¹⁶`) and Welch's `t = −10.68` (`df = 15.75, P = 1.28 × 10⁻⁸`) support a dropped scientific-notation exponent (e.g., `1.69 × 10⁻ˣˣ`). Follow-up rows `6–36` months report significant `P` values (`0.0001–0.003`), leaving the substantive baseline-difference conclusion unchanged.
   - Denominator discrepancies: Abstract reports `31 (73%)` controlled (`31/54 = 57.4%`, `31/42 = 73.8%`) and `13 (25%)` lost to follow-up (`13/54 = 24.1%`, `13/52 = 25.0%`); `Table 1` ICS categories sum to `53`, and `Table 3` sums to `52` of `54`.

6. **`PMC9911831.1` (`PMID:36778545`, *Front Public Health* 2023):**
   - Using the `36` pre-pandemic months (`2017–2019`) vs `24` post-outbreak months (`2020–2021`, `df = 58`), `Table 4` reproduces `Temp`, `RH`, `NO2`, `PM2.5`, `PM10` (Student `t`) and `SO2` (Welch `t`) closely. However, **`R10` (`O3`: `129.58 ± 48.44` vs `144.04 ± 42.30`) prints `t = −1.191, P = 0.039`**, whereas Student `t = −1.190` gives **`P = 0.2388`** (Welch `P = 0.2266`; asymptotic normal two-sided limit `≥ 0.2337`, one-sided `≥ 0.1168`). Results prose states `O3` *"increased ... with significant differences (P < 0.05)"*.
   - `R6` (`Wind velocity`: `2.57 ± 0.31` vs `2.67 ± 0.39`) prints `t = 2.424, P = 0.059`, whereas Student `t = −1.103, P = 0.2745` differs in both sign and magnitude (`t_rep = 2.424` gives `P = 0.0185` at `df = 58`).

## 3. Notices and Downstream Citations (`2026-12-28`)

- **`0` retractions, errata, or expressions of concern** in PubMed `CommentsCorrectionsList` (`6/6` PMIDs HTTP `200`) or CrossRef `update-to`/`updated-by` (`6/6` DOIs HTTP `200`). OpenAlex batch DOI lookup returned HTTP `429` (rate-limited; not retried).
- Citation counts (PubMed / CrossRef): `PMC11353067` (`1 / 1`), `PMC7058133` (`8 / 10`), `PMC7496314` (`4 / 4`), `PMC8695657` (`3 / 1`), `PMC8909487` (`6 / 12`), `PMC9911831` (`3 / 3`).
- **`23/24` unique PubMed-linked citing PMCIDs** were retrieved from PMC OA S3 (`1` HTTP `404`: `PMC8315665`, absent from public OA S3, not inferred as paywalled; `1` without PMCID: `PMID:35199229`). **`0/23` checked citing XMLs repeat any of the six flagged erroneous statistics.** Two `PMC8909487` citers (`PMC13224155`, `PMC11931952`) quote only the Abstract's `"25% lost to follow-up"`. A `"1.44 (0.67–3.12)"` hit in `PMC10803272` refers to COPD and is unrelated to `PMC8695657`.

## 4. Limits

- Raw participant-level datasets and original statistical software outputs are unavailable; inferred error mechanisms (column shifts, row copies, dropped exponents, leading-digit typos) rest on internal arithmetic checks.
- OpenAlex batch metadata returned HTTP `429` on `2026-12-28`; notice checks therefore rely on PubMed and CrossRef (`6/6` each).
- No inference regarding intent is made.

## Reproduction

```bash
python3 -B check_direct_asthma_yes_2.py --out .
```
