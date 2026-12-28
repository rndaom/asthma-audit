# Independent Verification of Flagged Claims in `research/abstracts/`

**Access date:** 2026-12-28
**Scope:** Targeted, read-only independent checks against primary public sources (NCBI PubMed E-utilities, NCBI PMC HTML/XML, CrossRef, OpenAlex, ClinicalTrials.gov v2 API, and open publisher pages/PDFs; Europe PMC was not queried) for flagged records across five `research/abstracts/` families: `counts`, `partitions`, `significance`, `signed`, and `probabilities`.
**Outputs:** [all_independent_checks.csv](all_independent_checks.csv), [summary_counts.csv](summary_counts.csv), [summarize_checks.py](summarize_checks.py), and the five family audits ([counts_check.csv](counts_check.csv), [counts_check.md](counts_check.md), [partitions_check.csv](partitions_check.csv), [partitions_check.md](partitions_check.md), [significance_check.csv](significance_check.csv), [significance_check.md](significance_check.md), [signed_check.csv](signed_check.csv), [signed_check.md](signed_check.md), [probabilities_check.csv](probabilities_check.csv), [probabilities_check.md](probabilities_check.md)).

## 1. Cross-Family Verdict Matrix

Across the five family audits, **204 audited rows** span **203 unique record identifiers** and **201 distinct studies** (after collapsing the `SIG-07`/`SIG-08` preprint pair and the `SG-15`/`SG-16` reprint pair). Full stratified counts by decade, `has_pmcid`, `is_priority_7`, and overlap appear in [summary_counts.csv](summary_counts.csv).

| `challenge_verdict` | `counts` | `partitions` | `significance` | `signed` | `probabilities` | Total rows | Unique record IDs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `confirmed_material_in_primary` | 5 | 1 | 7 | 4 | 8 | **25** | 25 |
| `confirmed_abstract_typo_primary_intact` | 5 | 0 | 1 | 4 | 4 | **14** | 14 |
| `confirmed_in_abstract_full_text_unverified` | 15 | 10 | 3 | 15 | 55 | **98** | 98 |
| `refuted_parser_or_extraction_artifact` | 1 | 0 | 0 | 1 | 25 | **27** | 27 |
| `refuted_alternate_method_or_convention` | 1 | 4 | 3 | 20 | 4 | **32** | 32 |
| `resolved_by_published_correction_or_disclosure` | 0 | 0 | 0 | 0 | 0 | **0** | 0 |
| `unresolved_access_limited` | 0 | 0 | 5 | 0 | 3 | **8** | 8 |
| **Total rows** | **27** | **15** | **19** | **44** | **99** | **204** | **203** |

### Record Overlaps and Family-Level Coverage Notes

- **Cross-family overlap (1 PMID, 2 rows):** `PMID:41956172` (`10.1016/j.rmed.2026.108817`) appears in both `signed` (`SG-10`, `refuted_alternate_method_or_convention`) and `probabilities` (`PRB-081`, `refuted_parser_or_extraction_artifact`); both refute the flag as a non-correlation CI adjacent to `r=0.4`.
- **Within-family duplicate/reprint pairs:**
  - `significance`: `SIG-07` (`PMID:37814234` / `PMC10563355`) and `SIG-08` (`PPR642381`, duplicate preprint on Research Square `rs-2721477/v1`).
  - `signed`: `SG-15` (`PMID:25030199` / `PMC8932085`) and `SG-16` (`PMID:25504973`, *Evidence-Based Child Health* reprint of `25030199`).
  - `counts`: `CNT-14` (`PMID:36041773` / `PMC9438092`) documents paired preprint `PPR465831` in the same row rather than adding a second row.
- **Records with blank `pmid`:** `PRB-098` (`PPR134693`) and `PRB-099` (`PPR157108`) are tracked via their preprint IDs in `probabilities_check.csv` (`unresolved_access_limited`).
- **Additional screening outside the 204 CSV rows:** in `counts`, all 77 `MED` PMIDs in `counts/flags.csv` (including 52 not entered as individual rows in `counts_check.csv`) were batch-screened via PubMed XML `CommentsCorrectionsList` with `0` `ErratumIn`/`RetractionIn`/`ExpressionOfConcern`/`UpdateIn` notices. In `probabilities`, 53 `empty_tail`-only records (`< 0.000`, `< 0.00`, etc.) were excluded from row-level auditing; the single strict `p > 1.0` `empty_tail` record (`PMID:24825935`) is included.
- **Published corrections observed:** none of the 204 audited rows met `resolved_by_published_correction_or_disclosure`. Two unrelated or partial notices were verified: `PMID:25536373` (`PMC4421751` corrects DDT/DDE units only, not spirometry) and `PMID:8102844` (unlinked `ErratumIn: Arch Intern Med 1993 Nov 8;153(21):2412`, publisher HTTP 403).
- **Decade distribution (204 rows / 203 unique IDs):** 1980s = 3, 1990s = 25, 2000s = 51, 2010s = 68, 2020s = 53 (52 unique), unknown = 4. Records with a PMCID: 73 (`35.8%`).

## 2. Priority-7 Deep-Dive Checks

Six of the seven priority PMIDs were verified directly in full text (`confirmed_material_in_primary`); one (`PMID:15858257`) is a paywalled Polish-language article verified from PubMed XML only (`confirmed_in_abstract_full_text_unverified`). None of the seven carries a published erratum, correction, or retraction in PubMed, CrossRef (where reachable), or OpenAlex as of 2026-12-28.

| PMID | Family / ID | Year / Journal | Full text | Verdict | OpenAlex cites | Erratum / retraction | Primary effect summary |
| --- | --- | --- | :---: | --- | ---: | --- | --- |
| [`15858257`](https://pubmed.ncbi.nlm.nih.gov/15858257/) | `counts` / `CNT-01` | 2004 *Med Wieku Rozwoj* | No (XML only) | `confirmed_in_abstract_full_text_unverified` | 0 | None (PubMed) | `27/42 (84.4%)` vs `27/32 = 84.375%`; `1/32 (3.3%)` vs `3.125%`; printed `OR=1.87` matches raw non-responder count ratio `28/15 = 1.8667`, not crude complete-protection `OR=11.67`. |
| [`27001656`](https://apjai-journal.org/wp-content/uploads/2016/10/5.-AP0475.pdf) | `partitions` / `PT-01` | 2016 *Asian Pac J Allergy Immunol* | Yes (6-p. PDF) | `confirmed_material_in_primary` | 7 | None (PubMed, CrossRef, OA) | All 6 printed discrepancies confirmed verbatim across pp. 206–211; core age-trend conclusion survives. |
| [`20153575`](https://www.elsevier.es/en-revista-allergologia-et-immunopathologia-105-articulo-the-prevalence-aspirin-induced-asthma-in-S0301054610000108) | `significance` / `SIG-01` | 2010 *Allergol Immunopathol (Madr)* | Yes (publisher HTML) | `confirmed_material_in_primary` | 11 | None (PubMed, OA) | All 5 flagged ORs have two-sided `p >= 0.0787` despite `p<0.05` text; The estimates suggest a possible interchange of the food-allergy and family-history rows. |
| [`41689221`](https://pmc.ncbi.nlm.nih.gov/articles/PMC12911690/) | `signed` / `SG-01` | 2026 *BMJ Open* | Yes (`PMC12911690`) | `confirmed_material_in_primary` | 3 | None (PubMed, CrossRef, OA) | Table 5 asthma HRQoL prints `-3.28 (-0.37 to 6.94), p=0.01*` (abstract/Discussion `p=0.001`, `6.94 to 0.37`); even reflected (`-6.94 to +0.37`), approx `p=0.0786`. |
| [`40726673`](https://pmc.ncbi.nlm.nih.gov/articles/PMC12296371/) | `probabilities` / `PRB-003` | 2025 *J Family Med Prim Care* | Yes (`PMC12296371`) | `confirmed_material_in_primary` | 1 | None (PubMed, CrossRef, OA) | Six negative `P` values across abstract/body/caption; Table 1 `n=56` delta SDs match `|s1-s2|` for ACT, FeNO, and FEV1 and violate integer-sum bounds. |
| [`39606605`](https://pmc.ncbi.nlm.nih.gov/articles/PMC11589639/) | `probabilities` / `PRB-002` | 2024 *Postepy Dermatol Alergol* | Yes (`PMC11589639`) | `confirmed_material_in_primary` | 4 | None (PubMed, OA; CrossRef 429) | All 6 Tables 1–3 Spearman `r` values exceed `1.0` (`2.811` to `17.316`); no tested alternate statistic (`chi2`, `F`, `x/100`) matches the 6 printed `P` values together. |
| [`23179603`](https://pmc.ncbi.nlm.nih.gov/articles/PMC3675711/) | `probabilities` / `PRB-001` | 2013 *J Urban Health* | Yes (`PMC3675711`) | `confirmed_material_in_primary` | 42 | None (PubMed, OA; CrossRef 429) | `chi2(3)=7.41` gives `p=0.05992` (above `0.05`); exhaustive 4×2 rounded-table reconstruction yields `chi2` in `[7.6885, 8.8580]` (`58/64` have `p<0.05`, none equals `7.41`). |

### Item-Level Verification Notes

1. **`PMID:15858257` (`counts` / `CNT-01`, *Med Wieku Rozwoj* 2004;8(3 Pt 2):847–56):**
   - **Verified claims (PubMed XML):** Arm sums are montelukast `n=40` (`25+3+12`) and placebo `n=32` (`4+1+27`, total `72`). Placebo lack of protection is written `27/42 (84.4%)`, whereas `27/42 = 64.29%` and `27/32 = 84.375%`. Partial protection placebo `1/32` is printed `3.3%` (`3.125%`, gap `0.175 pp`).
   - **Alternate-calculation check:** Crude complete-protection `OR = (25×28)/(15×4) = 11.67` (`95% CI 3.42–39.82`, `RR = 5.00`); complete+partial `OR = 12.60`; raw non-responder count ratio `28/15 = 1.8667` (rounds to `1.87`).
   - **Conclusion impact & access limit:** Efficacy direction (`25/40` vs `4/32`) holds, but printed `OR=1.87` and denominator `42` remain unreconciled without the Polish full text (`is_oa=False`, no DOI, `cited_by=0`).
2. **`PMID:27001656` (`partitions` / `PT-01`, *Asian Pac J Allergy Immunol* 2016;34:206–211, `DOI:10.12932/AP0475`):**
   - **Verified claims (6-p. official PDF visually checked):** (a) Abstract preschool `n=360` (sums to `614/620`) vs Results/Table 2 `366`; (b) Methods end date `"November 31, 2006"`; (c) Table 2 `NAA` total `320 (45.2%)` vs `280`; (d) Table 2 `Location` `p<0.001**` vs across-age test specified by footnote `#` (`Pearson chi2(2)=0.8652, p=0.64883`; `G2(2)=0.8700, p=0.64727`); (e) Table 3 *D. farinae* `7–12y` `162 (62.0%)` (`162/213 = 76.06%`) and total `315` vs `345` (`132` reconciles both); (f) Table 3 `Grass Mix` total `10 (1.8%)` vs `11` (`11/620 = 1.77%`).
   - **Alternate-method & benchmark checks:** A 50:50 goodness-of-fit test on Urban (`410`) vs Rural (`210`) yields `chi2(1)=64.5161, p=9.58e-16`, but does not match footnote `#`. The across-age test reproduces Table 2 `Gender` (`p=0.8953` vs `0.895`), `Phenotype` (`p=4.99e-8`), `Female` (`p=0.0234`), `Male` (`p=5.35e-7`), and Table 3 `Dog` (`p=0.0599` vs `0.06`). Table 3 `Both` (`74`) equals `334+80-340`.
   - **Conclusion impact:** The core conclusion (increasing atopic phenotype and aeroallergen sensitization with age) survives.
3. **`PMID:20153575` (`significance` / `SIG-01`, *Allergol Immunopathol (Madr)* 2010 Jul-Aug;38(4):181–186, `DOI:10.1016/j.aller.2009.09.010`):**
   - **Verified claims (official `elsevier.es` publisher HTML, HTTP 200, 139 KB — replaces prior Academia-only caveat):** SPSS 15.0 chi-square, `p<0.05`, with no one-sided or multiplicity language. Exact 2×2 from Table 1 Group I (`n=46`) vs Group II (`n=319`) final sex totals: `AR` (`40 vs 240`) `OR=2.194 [0.90–5.37]` (`p=0.0787`, Fisher `p=0.0933`; 1-sided normal `z=1.758, p=0.0393` for AR only); `pollinosis` (`21 vs 110`) `1.596 [0.85–2.98]` (`p=0.1398`); `DA` (`16 vs 95`) `1.258 [0.65–2.41]` (`p=0.4906`); `AD` (`30 vs 186`) `1.341 [0.70–2.56]` (`p=0.3727`).
   - **Additional primary discrepancies:** Possible Table 1/3 row swap between `FA/I` (`26 vs 161`, `OR=1.276 [0.68–2.38]`, matching Table 3 `"Family history of allergy"` `1.27 [0.68–2.37]`, Group II `0.78`) and `FHA` (`34 vs 236`, `OR=0.996 [0.49–2.01]`, matching Table 3 `"Food allergy"` `0.99 [0.44–2.01]`, Group II `1.00`, closer to `236` than the severity sum `266`, with the underlying counts unresolved). Table 2 severe total `OR=2.86 [1.24–6.59]` diverges from raw `28/46 vs 84/319` (`OR=4.352 [2.29–8.27]`). Results prose calls Group II food allergy `OR=1.00 [0.49–2.02], p<0.05` and `CU OR=0.88 [0.45–1.69], p<0.05`.
   - **Conclusion impact:** Abstract and Results label all five comorbidities significant, whereas primary Conclusion centers on 12.6% AIA prevalence and states further study of allergic comorbidities is needed.
4. **`PMID:41689221` (`signed` / `SG-01`, *BMJ Open* 2026, `PMC12911690`):**
   - **Verified claims (NCBI PMC XML):** Table 4 confirms `Rural -0.20 (-0.34 to -0.05), p=0.007` (`z=-2.70, p=0.0069`) and `CHD -0.40 (-0.64 to -0.08), p=0.012` (midpoint `-0.36`, `p=0.0051`); the abstract dropped both minus signs and changed `0.08` to `0.88`. Table 5 asthma HRQoL prints `SLR 1.85 (-1.00 to 4.69)` and `MLR -3.28 (-0.37 to 6.94), p=0.01*`, whereas abstract and Discussion print `p=0.001` and `6.94 to 0.37`. Even if reflected to `-6.94 to +0.37`, normal-approx `SE=1.865, z=-1.759` yields `p=0.0786` (crosses zero).
   - **Additional primary discrepancies (Tables 4–5):** `Weight loss` `1.52 (0.04 to 3.07), p=0.021` (approx `p=0.049`); `Duration of HF` SLR `0.13 (-0.002 to 0.03)`; `Aspirin` MLR `0.44 (-1.62 to 0.73)`; `Cause of HF` SLR `-0.07 (-0.01 to 0.003)`; `polypharmacy` in abstract Conclusions is absent from Table 5.
   - **Conclusion impact:** Material for the asthma HRQoL predictor claim (`p=0.001`), which is not supported by either printed or reflected CI bounds.
5. **`PMID:40726673` (`probabilities` / `PRB-003`, *J Family Med Prim Care* 2025, `PMC12296371`):**
   - **Verified claims (PMC HTML):** Abstract prints `P = -0.001` while Results prose prints `0.001`; five additional negative `P` values appear across body/captions (`-0.000` twice, `-0.943`, `-0.002`, `-0.123`). Prose also disagrees with Table 1 on ACT v1 (`18.7±1.58` vs `18.77±1.58`), ACT v2 (`23.3±1.318` vs `23.26±1.313`), and FEV1 v2 (`93.54±11.6` vs `93.5±11.67`).
   - **Mathematical bounds:** Integer-sum ACT/c-ACT change with `mean=4.49 [4.485, 4.495]` implies population `SD >= 0.49977` (exceeding printed `0.275`); `n=56` totals `[1302.28, 1302.84]` (`23.26`) and `[251.16, 251.72]` (`4.49`) contain no integers. Forty-eight positive FEV1 changes imply population `SD >= 3.470` at `m=8.5` (exceeding `2.775`). Table 1 delta SDs match `|s1-s2|` for ACT (`0.267`), FeNO (`18.69`), and FEV1 (`2.77`), implying paired `r >= 0.99825, 0.99942, 0.99975`, unlike FVC and FEF25–75.
   - **Conclusion impact:** Affects primary within-group variability and significance summaries for ACT, FeNO, and FEV1; raw paired data and per-outcome denominators are unavailable publicly.
6. **`PMID:39606605` (`probabilities` / `PRB-002`, *Postepy Dermatol Alergol* 2024, `PMC11589639`):**
   - **Verified claims (PMC HTML):** Methods specifies Spearman correlation, yet all 6 pairwise `r` values in Tables 1–3 exceed `1.0` (`15.621, 9.581, 4.027, 17.316, 2.811, 4.137`).
   - **Alternate-statistic scan (against printed `P = [0.002, 0.008, 0.074, 0.000, 0.083, 0.067]`):** `chi2(1)` max `|diff| = 0.0292`, `chi2(2..4)` max `|diff| = 0.162–0.507`, `F(1,98)` max `|diff| = 0.0265`, and `r=x/100` at `n=100` gives `p = [0.121, 0.343, 0.691, 0.085, 0.781, 0.683]`.
   - **Additional primary discrepancies & impact:** Results writes `"IL-33 level was not significantly correlated with the IL-33 level"` (Table 1 compares IL-4 vs IL-33); healthy-control criteria list `"under 2 years of age"` in both inclusion and exclusion (mean age `5.95±1.44 yr`). Directly affects all pairwise cytokine correlation magnitudes summarized in Abstract, Results, and Discussion.
7. **`PMID:23179603` (`probabilities` / `PRB-001`, *J Urban Health* 2013, `PMC3675711`):**
   - **Verified claims (PMC HTML):** Abstract, Results, and Table 1 report head-of-household `chi2(3) = 7.41, p < 0.05`. Exact upper tail is `0.05992` (rounding range `0.05978–0.06005`); `df=2` gives `p=0.02460`.
   - **Table reconstruction & additional discrepancies:** Exhaustive 4×2 integer reconstruction (`n=79` unique `[64,5,8,2]`; `n=755` matching group and total percentages) gives 64 valid tables with Pearson `chi2` in `[7.6885, 8.8580]` (`58/64` have `p<0.05`, none equals `7.41`). Table 2 `"Currently prescribed asthma medication"` prints total `72%` with `71%` and `41%` subgroups (weighted average `43.8%`). Table 4 negative binomial Model 2 prints symmetric CIs crossing `1.0` (`ED 1.22 [0.71–1.73]`, `missed school 0.92 [0.52–1.32]`) marked `**p<0.001`.
   - **Conclusion impact:** Changes the `alpha=0.05` status of the bivariate comparison if read literally at `chi2(3)=7.41`, though primary conclusions rest on Table 4 multivariable logistic ORs (`ED 1.95 [1.15–3.29]`, `hospitalization 3.99 [2.03–7.82]`, `missed school 3.26 [1.60–6.67]`).

## 3. Additional Primary-Verified Highlights (Outside Priority-7)

Beyond the six Priority-7 `confirmed_material_in_primary` records, **19 additional rows (18 distinct studies)** were confirmed material in primary full text ([all_independent_checks.csv](all_independent_checks.csv)):

- **`counts` (5):** `41111549` (`PMC12535299`, additional `+100` typo `57.6% [418/552]` vs subset sum `318`), `38291494` (`PMC10826209`, AR `987` complement copied into Abstract/Results vs Table 1 `Yes=564`; AD `24.5%` vs `25.5%`), `40468299` (`PMC12139374`), `36041773` (`PMC9438092`, paired w/ `PPR465831`), `26739411` (`PMC4713881`). Also closed `27174756` via `ram-184.pdf` (Spanish `4/186 [2.2%]` vs English `47/186 [2.2%]`, classified `confirmed_abstract_typo_primary_intact`).
- **`significance` (6; 5 distinct studies):** `31057326`, `24600208`, `41602086` (`PMC12833363`, Table 4 `0.291 [0.152–1.577]` vs raw `0.2911 [0.1522–0.5566]`), `30854109` (`PMC6400814`, plus 3 Table 2 mismatches), and `37814234` / `PPR642381` (`0.097–1.07` in both published article and preprint). Key refutation: `16136455` (`PMC1476781`, 214 cites) explicitly specifies a one-sided exact McNemar test in Methods.
- **`signed` (3):** `42358363` (`PMC13293580`, third dropped minus `MD=-3.00, 95% CI: 4.07 to -1.93, Z=5.50` + Discussion `RR=1.27` vs Abstract `1.17`), `32349371` (`PMC7246629`, `FEF25-75` and `FEV1/FVC` dropped minuses plus stray `'3'` in `-3.133`), and `38448970` (`PMC10918882`, `FEV1/FVC 0.07 [0.01, 0.01]`).
- **`probabilities` (5):** `21063510` (`PMC2965904`, `"not found to be statistically different"` alongside `r=2.122872, P=0.009` vs Table 4 `beta=-1.836, SE=0.728, p=0.012*`), `22786814` (`PMC6547958`), `31547356` (`PMC6780991`, `r=57`), `32174737` (`PMC7050458`, multiple `chi2`/`P` mismatches in Table 1), and `39246313` (`PMC11377323`, `r=-027`). Key refutations: `25` parser/extraction artifacts (17 Latin `p` for Greek `rho`, plus `P`=placebo/`R`=ratio/chemical tokens) and `4` alternate-method cases including `41796075` (`PMC13327221`, log-scale pooling verified across all three reported CIs).

Full record-by-record details and citations are in [counts_check.md](counts_check.md), [partitions_check.md](partitions_check.md), [significance_check.md](significance_check.md), [signed_check.md](signed_check.md), and [probabilities_check.md](probabilities_check.md).

## 4. Methodology, Boundaries, and Reproducibility

- Every verdict distinguishes confirmed primary-text discrepancies from abstract-only typos, parser/regex artifacts, alternate statistical conventions (one-sided tests, Yates/Fisher vs Pearson/Wald, log-scale CIs, missingness denominators), and access-limited records. No inference of intent is made, and no editorial actions are proposed.
- The 98 `confirmed_in_abstract_full_text_unverified` records are verified directly in PubMed XML or archived abstract text; full publisher tables/PDFs were paywalled, HTTP 403/503, or anti-bot gated on 2026-12-28.
- Regenerate [all_independent_checks.csv](all_independent_checks.csv) (18 columns × 204 rows) and [summary_counts.csv](summary_counts.csv) (9 columns × 20 rows) from a clean copy containing only the five family `*_check.csv` files and the script:

```bash
python3 research/clinical/independent-checks/summarize_checks.py
```
