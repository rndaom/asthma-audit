# Direct Asthma Multi-Flag Verification (Set 1)

Independent table-level verification, alternative-explanation testing, supplement inspection, and notice/citation review for five asthma-relevant PMC Open Access articles carrying multiple baseline flags (`46` unique baseline adjudication rows: `39` confirmed numerical/table discrepancies and `7` benign denominator/rounding rows), plus `25` additional verified checks from the same cached XML tables and prose.

Checked date: `2026-12-28`. All five targets are sole `v1` records in the local PMC version index, with SHA-256 verified against the cached XML manifest.

## Target Articles and Source Hashes

| ID | PMCID | PMID | DOI | Journal (Year) | Cached `.1.xml` SHA-256 | Baseline Rows (Confirmed / Benign) | Additional Checks | Supplement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | `PMC10009986.1` | `36907916` | `10.1186/s40359-023-01097-3` | *BMC Psychology* (2023) | `a1a38f16c603a34936dbc747bebc500fbd58c88a742d876c369b197592b20d46` | 12 (12 / 0) | 4 | None in XML |
| S2 | `PMC13678659.1` | `42898776` | `10.1183/23120541.00135-2026` | *ERJ Open Research* (2026) | `c9fa3a9b7ff2a150cd744e6d21903d0abe5e64d63697ff40a96daed7a1915c26` | 8 (8 / 0) | 1 | None in XML |
| S3 | `PMC12230318.1` | `40626195` | `10.2147/JAA.S525727` | *J Asthma Allergy* (2025) | `ad91b83a77e1474587c5384924abab815e3f284b742a0b7af8261337fcf07602` | 13 (7 / 6) | 3 | None in XML |
| S4 | `PMC7035747.1` | `32085726` | `10.1186/s12890-020-1081-6` | *BMC Pulm Med* (2020) | `16bd5b1b24b53567605b36c5f4cec6d473124cd8f3203491ee3254fdb7caac1c` | 6 (6 / 0) | 17 | `MOESM1_ESM.docx` (questionnaire template only; no data) |
| S5 | `PMC7533381.1` | `33043055` | `10.1183/23120541.00348-2019` | *ERJ Open Research* (2020) | `b310ac1891f4c79358bde6c68c3ca3b8219ce8671afb5b80f0209a6ed2c5bf1b` | 7 (6 / 1) | 0 | `00348-2019.supplement.pdf` (Tables S1-S3; none overlap flagged cells) |

## Deliverables and Reproduction

- [check_direct_asthma_multiflag_1.py](check_direct_asthma_multiflag_1.py) — standalone Python 3 standard-library script; reads no external or cached files at runtime and accepts `--out DIR`.
- [table_checks.csv](table_checks.csv) — `71` rows (`46` baseline adjudication rows + `25` additional checks), `15` columns.
- [alternative_explanations.csv](alternative_explanations.csv) — `40` quantitative hypothesis checks across S1-S5, `9` columns.
- [notices_and_citations.csv](notices_and_citations.csv) — `27` rows (`5` target summaries + `1` `CommentIn` editorial + `1` `ErratumIn` correction + `20` remaining PubMed-indexed citing articles), `11` columns.

Regenerate into any output directory:

```bash
python3 -B check_direct_asthma_multiflag_1.py --out /tmp/multiflag1_check
```

## Key Findings by Study

### S1 — `PMC10009986.1` (Cai et al., 2023, *BMC Psychology*, IBM SPSS 23.0)

- **Pattern:** All `12` baseline flags in `Table 4` print a `Coefficient` outside its accompanying `95% CI`. The same pattern occurs in `4` additional unflagged rows where wide or near-null CIs still bracket the printed coefficient.
- **Mechanism:** `Table 4` reports **standardized `β`** in the `Coefficient` column (the Abstract explicitly labels the four multivariate values as `β`) paired with **unstandardized `95% CI` for `B`**, without column-label distinction.
- **Quantitative test:** Using combined-sample SDs computed from `Table 1` (`n=151` well controlled, `n=80` uncontrolled), `SD_Y = SD_X * (B_mid / β)` yields a nearly constant `SD(AQLQ-overall) = 0.940-0.984` across all four univariate predictors with known SDs (`Age`, `Duration of ICS use`, `FEV1% predicted`, `Medication adherence`). Applying the mean `SD_Y` (`0.966`) to the eight `0-10` BIP items yields realistic implied SDs (`2.13-3.26`). All `16` printed `95% CIs` agree closely with printed `p-values` (Wald `z` from CI midpoint/width).
- **Impact on conclusions:** Reporting/labeling mismatch only; direction, significance, and substantive findings are unchanged if interpreted as standardized `β` alongside `B` CIs.

### S2 — `PMC13678659.1` (Almutairi et al., 2026, *ERJ Open Research*, Stata/SE 16.1)

- **Pattern:** All `8` rows of `TABLE 5` (logistic regression for binary ICS adherence during mepolizumab treatment) show incompatibility between `Coefficient` / `Standard error` and `Wald` / `Odds ratio` / `95% CI` / `p-value`.
- **Mechanism:** A single uniform unit-rescaling factor is rejected: `b/ln(OR)` varies non-uniformly (including `b=0.06` with `OR=1.00` for Age, `b=0.74` with `OR=1.11` for baseline ICS adherence, and a sign flip for highest eosinophils: `b=-4.50` vs `Wald=+0.49`, `OR=2.10 [0.02-3.40]`). Additionally, `SE/SE_CI` spans `2.60x` to `46.81x`, and `geom(0.02, 3.40) = 0.26` disagrees with `OR=2.10` on the highest-eosinophils row.
- **Additional check:** `TABLE 2` row 14 duplicates the row 13 label `"Blood eosinophils (×10^9·L^-1), median (IQR)"` while reporting higher values (`0.56 -> 0.11` vs `0.53 -> 0.07`), omitting `"highest"` (cf. `TABLE 2` row 12 `"FENO highest"` and `TABLE 3-5`).
- **Impact on conclusions:** The main conclusion (baseline ICS adherence as the sole significant predictor, `OR=1.11 [1.07-1.16]`, `p<0.001`) aligns with the `Wald`/`OR`/`CI`/`p` columns, but the source of the printed `Coefficient` and `Standard error` columns (and the asymmetric eosinophils CI) cannot be resolved without the original regression output.

### S3 — `PMC12230318.1` (Abballe et al., 2025, *J Asthma Allergy*)

- **Baseline rows (`13` total: `7` confirmed, `6` benign):**
  - `Table 1` `r59` (`33/83 [39.3%]`): `33/83 = 39.76%`, whereas `33/84 = 39.29%` matches the adjacent responses (`34+33+8+3+6 = 84`), indicating a denominator typo (`83` for `84`).
  - `Table 2` `r13` (`3/48 [6.5%]`, exact `6.25%`; `6.5%` repeated in prose) and `r29` (`38/48 [75.0%]`, exact `79.17%`): neither matches `/48` or an obvious subgroup header.
  - `Table 3` `r32-r34`: `4` cells print unscaled, truncated decimal proportions with a `%` sign (`21/42 [0.5%]` vs `50.0%`; `9/38 [0.23%]` vs `23.7%`; `6/42 [0.14%]` vs `14.3%`; `14/38 [0.36%]` vs `36.8%`).
  - `6` benign baseline rows (`REV5000-41` to `REV5000-46`) reflect denominator-label mismatches: the four non-Asian race rows print subtotal `/38` while computing percentages on `N=90`, and two school-type rows (`75/90 [84.3%]`, `8/90 [9.0%]`) compute percentages on `n=89` (`75+6+8`).
- **Additional checks (`3`):** `Table 1` prints a reversed median age range (`13.5 [16.0-11.3]`), gender counts summing to `89` (`42+47`) against `/90`, and a Results-prose swap of the `<$60K` (`30.0%`) and `>$100K` (`21.1%`) income percentages relative to `Table 1` (`17-19`).
- **Impact on conclusions:** Minor display/prose inconsistencies; main descriptive disparities are unchanged except the `6.5%` vs `6.25%` prose repetition.

### S4 — `PMC7035747.1` (Abegaz et al., 2020, *BMC Pulmonary Medicine*, SPSS v20)

- **Dropped digits in lower 95% CI bounds (`6` baseline + `2` additional = `8` cells):** Restoring a dropped `0` (or leading `1` on `Table 6` Age AOR: `0.21` -> `1.021`) reproduces the symmetric log-CI geometric center `sqrt(alt_LCL * UCL)` within `0.002` of the printed OR in `7/8` cases (`Table 6` Age `1.097`, Primary `0.528`, University `0.877`, Urban COR `0.308`, 5-10 exac `0.501`, No regular f/u COR `0.751`, Not competent `0.168`). In `Table 5` `Regular care: Yes COR` (`0.294 [0.43-2.599]`), restoring `0.043` matches `inv(13/238 vs 1/55) = 0.333 [0.043-2.599]`, while `0.294` differs slightly from `0.333`.
- **Systematic 1-row cyclic shifts (all `6` multi-category blocks in `Table 5` and `Table 6`):** Every printed COR in `Education`, `Occupation`, and `Exacerbations/day` matches exact `2x2` ORs using the **last** category (`University`, `None`, `Continuously`) as reference, shifted down one row when the reference label `"1"` was placed on row 1 (`19/19` pairs match to rounding). In `Table 6` `Occupation`, this shifts the zero-cell output `".000[0.000"` from `Student` (`0/11` controlled) onto `None` (`3/100` controlled).
- **Inverted binary COR directions (`4` cells):** `Table 5` `Salbutamol+Beclomethasone` (`1.081 = 1/0.925`), `Table 6` `Urban` (`0.308 = 1/3.248`, opposite to `AOR=8.970`), `Table 6` `No regular follow-up` (`0.751 = 1/1.332`), and `Table 6` `Salbutamol+Beclomethasone` (`4.292 = 1/0.233`). On the last row, the raw controlled rate is `5/191 (2.6%)` for `Salb+Bec` vs `12/116 (10.3%)` for `Salbutamol` alone, yet Results prose writes `"ten times control over the symptoms"` (citing `COR 4.292` / `AOR 10.275`).
- **Additional checks:** `Regular care/follow-up` totals differ by `42` patients between `Table 5` (`251 Yes / 56 No`) and `Table 6` (`293 Yes / 14 No`) for the same `n=307` cohort. Formatting/prose typos include `Table 3` `"33,910.7%)"` (`33 [10.7%]`), `Table 6` `"14,246.25%)"` (`142 [46.25%]`), Results `"AOD 1.47 [1.29-1.737]"`, and Discussion citing Step 2 cap removal as `88.7%` vs `Table 4`/Results `304/307 (99%)`.
- **Supplement:** `12890_2020_1081_MOESM1_ESM.docx` contains only the blank 25-item barriers questionnaire.
- **Impact on conclusions:** High for predictor attribution within `Table 5`/`Table 6` (shifted rows, `Reg care` count mismatch, and inverted `Salb+Bec` prose interpretation); descriptive MDI competency (`56/307 = 18.2%`) and uncontrolled asthma (`290/307 = 94.5%`) counts are unaffected.

### S5 — `PMC7533381.1` (Korsten et al., 2020, *ERJ Open Research*, R 3.5.1 / Latent Gold 5.1)

- **Baseline rows (`7` total: `6` confirmed, `1` benign):**
  - `TABLE 1` `r6 c4` (`Breastfed`, 8-year follow-up): `430/742 (42%)` vs exact `57.95%`; `42%` is the exact complement (`100% - 57.95% = 42.05%`).
  - `TABLE 1` `r14 c2` (`Allergic father`, total cohort): `785/2040 (39%)` — benign two-step rounding (`38.48% -> 38.5% -> 39%`).
  - `TABLE 2` 8-year medical diagnosis: `Asthma (ever) 98/1031 (9.4%)` vs `9.5%`, `Wheeze (ever) 55/1031 (4.8%)` vs `5.3%` (`4.8%` duplicates age-5 `50/1031`), and `Current asthma medication 28/1011 (2.6%)` vs `2.8%`. `TABLE 4` prints the exact values (`9.5%`, `5.3%`, `2.8%`).
  - `TABLE 4` parent-reported: `Ever wheeze` new cases `27/118 (22.3%)` vs `22.9%`, and `Ever asthma` persistent `29/41 (58.0%)` vs `70.7%` (`58.0%` equals `29/50`, using the adjacent column's age-8 denominator `50`).
- **Supplement:** `00348-2019.supplement.pdf` contains Tables S1-S3 (definitions, age-5 lung function, latent class fit statistics) and does not reproduce the flagged cells.
- **Impact on conclusions:** Low for main agreement conclusions (kappa and latent class results), though the `54-58%` consistency statement in Results draws on the erroneous `58.0%` (`29/41 = 70.7%`) cell.

## Notices and Citation Audit

All `21` unique PubMed `citedin` records across S1-S5 plus the separate linked `CommentIn` editorial for S2 (`PMC13678838`, `PMID:42899100`, `DOI:10.1183/23120541.01219-2026`) — **`22/22` PMC OA XMLs** — were fetched sequentially and inspected:

- **S2 `CommentIn` (`PMC13678838.1`, *ERJ Open Research* 2026):** Cites `OR 1.11, 95% CI 1.07-1.16; p<0.001` from the consistent side of `TABLE 5`; does not mention the incompatible `Coefficient`/`Standard error` columns or the highest-eosinophils row.
- **S4 `ErratumIn` (`PMC7169000.1`, `PMID:32312277`, `DOI:10.1186/s12890-020-1122-1`, 2020-04-20):** Corrects only the 4th author's surname spelling (`Gebreyohanns` -> `Gebreyohannes`). It does not address any `Table 3`/`Table 5`/`Table 6` numerical or shift discrepancies.
- **S4 citing SR/MA (`PMC8758033.1`, `PMID:35025962`, *PLoS One* 2022):** Extracts raw counts only (`n=307`, `17` well-controlled) and qualitative notes on follow-up/MDI competency; does not pool any `Table 5`/`Table 6` ORs or CIs.
- **Other `19` citing PMC OA articles:** All cite the targets narratively; none reuse or pool the flagged regression coefficients, incompatible SEs, decimal-as-percent cells, complement-inverted cells, or shifted ORs.
- **Retractions / expressions of concern:** None found in PubMed, CrossRef (`update-to`/`updated-by`), or OpenAlex (`is_retracted=False`) for S1-S5 as of `2026-12-28`.

## Limits

- Analysis uses published aggregate tables, XML prose, and two available supplements only; no individual-participant data, original SPSS/Stata/R output logs, or author/journal correspondence were accessed.
- Citation coverage is restricted to PubMed-indexed `citedin` links plus the linked `CommentIn` editorial (`22` PMC OA XMLs). Additional citations recorded in CrossRef/OpenAlex (`S1`: `5` CrossRef / `26` OpenAlex; `S2`: `1` / `1`; `S3`: `1` / `1`; `S4`: `1` / `12`; `S5`: `5` / `5`) were not accessible via PubMed `citedin` and were not audited.
- Three citing XMLs (`PMC13473413`, `PMC12077792`, `PMC10500759`) contained matching reference-list entries without resolved inline `<xref>` links to those entries; numeric scans were applied to full bodies instead.
- This check evaluates internal numerical and reporting consistency only and does not determine how any discrepancy arose or certify unchecked elements of any article.
