# Independent Verification — `significance` Family (19 Records / 26 Flags)

Access date: `2026-12-28`

## 1. Scope & Verdict Summary

All 19 unique records (26 flag rows: 21 `includes_one_low_p`, 5 `excludes_one_high_p`) in `research/abstracts/significance/flags.csv` were checked directly against NCBI PubMed XML (`eutils.ncbi.nlm.nih.gov`), 9 full-text PMC HTML pages (`pmc.ncbi.nlm.nih.gov`), the NCBI CDN table image for `PMC12396079`, the official publisher HTML for priority record `PMID 20153575` (`elsevier.es`), the Research Square HTML for preprint `PPR642381`, and OpenAlex citation/retraction metadata (`api.openalex.org`). `PMID 37814234` and `PPR642381` represent the same study and are kept as separate rows to match `flags.csv`.

| `challenge_verdict` | Records | Flags | IDs |
| --- | ---: | ---: | --- |
| `confirmed_material_in_primary` | **7** | 11 | `20153575` (5), `31057326`, `24600208`, `41602086`, `30854109`, `37814234`, `PPR642381` |
| `confirmed_abstract_typo_primary_intact` | **1** | 1 | `39379406` |
| `confirmed_in_abstract_full_text_unverified` | **3** | 5 | `35385932` (3), `39821126`, `16210050` |
| `refuted_alternate_method_or_convention` | **3** | 3 | `40877155`, `30615668`, `16136455` |
| `unresolved_access_limited` | **5** | 6 | `39044420` (2), `23101184`, `17643973`, `16141015`, `8102844` |
| **Total** | **19** | **26** | All 19 unique records in `flags.csv` |

*(No PubMed `CommentsCorrectionsList` notices were present on 17/18 PMIDs; `PMID 8102844` carries an unlinked `ErratumIn: Arch Intern Med 1993 Nov 8;153(21):2412`. OpenAlex reported `is_retracted=False` for all 16 DOI-bearing PMIDs.)*

## 2. Priority Record Deep Dive: `PMID 20153575` (`Sabry EY, 2010`)

- **Citation:** Sabry EY. *The prevalence of aspirin-induced asthma in Saudian asthmatic patients.* *Allergol Immunopathol (Madr)*. 2010 Jul–Aug;38(4):181–186. DOI: `10.1016/j.aller.2009.09.010`. OpenAlex citations: `11`.
- **Direct primary source verified:** Official publisher page `https://www.elsevier.es/en-revista-allergologia-et-immunopathologia-105-articulo-the-prevalence-aspirin-induced-asthma-in-S0301054610000108` (HTTP 200, 139,305 B; ScienceDirect and Academia returned HTTP 403; the `elsevier.es` PDF link returned a 7,735 B HTML wrapper). This supersedes prior reliance on an Academia transcription.
- **Verdict:** `confirmed_material_in_primary`.
- **Table 3 may interchange `FA/I` and `FHA` rows:** Using Table 1 Group I (`n=46`) vs Group II (`n=319`) final sex-summed counts and unadjusted two-sided tests:

| Table 1 variable | Group I / II | Recalculated OR [95% CI] | Pearson `p` | Fisher `p` | Printed Table 3 row | Printed Table 3 OR [95% CI] |
| --- | --- | --- | ---: | ---: | --- | --- |
| Allergic rhinitis (`AR`) | 40 / 240 | 2.194 [0.90–5.37] | 0.0787 | 0.0933 | Allergic rhinitis | 2.19 [0.89–5.37] |
| Pollinosis (`P`) | 21 / 110 | 1.596 [0.85–2.98] | 0.1398 | 0.1430 | Pollinosis | 1.59 [0.85–2.98] |
| Drug allergy (`DA`) | 16 / 95 | 1.258 [0.65–2.41] | 0.4906 | 0.4962 | Drug allergy *(abstract: antibiotic)* | 1.25 [0.65–2.41] |
| Atopic dermatitis (`AD`) | 30 / 186 | 1.341 [0.70–2.56] | 0.3727 | 0.4244 | Atopic dermatitis | 1.34 [0.70–2.55] |
| Food allergy/intolerance (`FA/I`) | 26 / 161 | **1.276 [0.68–2.38]** | 0.4427 | 0.5285 | **Family history of allergy** | **1.27 [0.68–2.37]** *(Grp II: 0.78 [0.42–1.46])* |
| Family history (`FHA`, final cols) | 34 / 236 | **0.996 [0.49–2.01]** | 0.9921 | 1.0000 | **Food allergy** | **0.99 [0.44–2.01]** *(Grp II: 1.00 [0.49–2.02])* |
| Chronic urticaria (`CU`) | 30 / 217 | 0.881 [0.46–1.69] | 0.7035 | 0.7370 | Chronic urticaria | 0.88 [0.45–1.69] |

  - `1 / 0.996 = 1.004` (`[0.498, 2.024]`) and `1 / 1.276 = 0.784` (`[0.420, 1.462]`), close to Table 3’s Group II reciprocal columns. The small differences in the interval endpoints remain unresolved. These estimates favor a Group II `FHA` count of `236` (`53+183`), not the Table 1 severity-cell sum `266` (`20+136+17+27+16+50`; the 30-patient discrepancy corresponds to mild-female Group II `136/146 = 93.2%` vs `106/146 = 72.6%`, identical to `AR` right below it). The source table does not establish which count is correct. Severity-sum `266` would yield `OR=0.565 [0.27–1.16], p=0.1164`.
- **Additional discrepancies inside the official HTML:**
  - *Data analysis* specifies SPSS 15.0 chi-square for independent variables with `p < 0.05` (no 1-sided or multiplicity adjustment noted). Even a 1-sided normal test crosses `0.05` only for `AR` (`z=1.758, p=0.0393`).
  - *Results* prose writes: *"Group II showed significance prevalence of food allergy (OR=1.00, 95% CI 0.49–2.02, p<0.05) and chronic urticaria (OR=0.88, 95% CI 0.45–1.69, p<0.05)"* — calling `OR=1.00` significant and printing Group I's `CU` OR (`0.88`) under Group II (`1.13`).
  - *Table 2* prints Group I total severe `OR=2.86 (1.24–6.59)`, whereas Table 1 counts `28/46` vs `84/319` give `OR=4.352 [2.29–8.27]`, and copies the Male moderate cell `0.94 (0.27–3.28)` verbatim into Total moderate.
- **Conclusion impact:** Abstract and Results label all 5 comorbidities statistically significant (`p<0.05`); the paper's own Conclusion emphasizes the `12.6%` prevalence estimate and notes that further study of links with allergic comorbidities is required.

## 3. Additional Primary-Source Findings Beyond Prior Notes

- **`PMID 16136455` (`PMC1476781`, 214 citations) — resolved (`refuted_alternate_method_or_convention`):** Methods states verbatim: *"the 1-sided McNemar's exact conditional test was used. Because of small numbers, we present an exact confidence interval (CI) for a Mantel-Haenszel common odds ratio (OR)."* With `b=7, c=1` discordant pairs, exact `OR=7`, 2-sided Clopper-Pearson 95% CI is `[0.899, 315.483]` (matching lower `0.9`; paper prints `0.9–312`), and 1-sided exact McNemar `p=9/256=0.0352` (reported as `.03`; asymptotic `chi2=4.5, p=0.0339`; 2-sided exact `p=0.0703`).
- **`PMID 40877155` (`PMC12396079`) — visually confirmed (`refuted_alternate_method_or_convention`):** NCBI CDN Table IV image (`in_vivo-39-2567-i0001.jpg`) confirms `15/71 vs 17/174`, `OR=2.16 (1.02–4.56), p=0.0637`, and footnote `a` specifying Yates' correction (`p=0.063663` exact match vs Wald `p=0.0431`).
- **`PMID 41602086` (`PMC12833363`) — Table 4 upper-bound typo pinpointed (`confirmed_material_in_primary`):** Raw counts `LPG/PNG` (`40/438`) vs `wood/dung` (`16/51`) yield `OR=0.2911, Wald 95% CI [0.1522, 0.5566], p=0.00019` (Pearson `p=0.00009`), confirming Table 4's `1.577` (rounded to Abstract `1.58`) is a typo for `0.557` that preserves the protective conclusion.
- **`PMID 35385932` (Chinese SCIT study, publisher timeout) — `beta` mislabeled as `OR`:** All 7 logistic-regression rows in the PubMed abstract are symmetric around their point estimates (including negative `"OR=-3.5 [-4.3, -2.7]"`), matching log-odds coefficients `beta` tested against `0`: e.g. `b=0.7 [0.1,1.3]` -> `z=2.29, p=0.022`; `b=0.9 [0.3,1.6]` -> `z=2.71, p=0.0067`; `b=1.0 [0.4,1.6]` -> `z=3.27, p=0.0011`.
- **`PMID 37814234` (`PMC10563355`) & `PPR642381` (duplicate preprint):** Both full HTML pages print `age (OR 1.053, 95% CI 0.097–1.07, p < 0.001)` (`sqrt(1.037×1.07)=1.0534`, consistent with a typo for `~1.037`). Table 3 of `PMC10563355` also prints `Cancer: 3.72 (095–14.58)` (missing decimal).
- **`PMID 31057326` (`PMC6452430`) & `PMID 24600208` (`PMC3933457`):** Both primary tables confirm discrepancies directly (`Table 6`: `P=0.072` vs Abstract/Results `P<0.05`; `Table 4`: `B=0.968, SE=1.520` -> 2-sided Wald `p=0.5242`, CI `[0.134, 51.787]` vs printed `P<0.001*`, CI `0.134–52.79`).
- **`PMID 30854109` (`PMC6400814`):** Table 2 (lung adenocarcinoma) carries multiple internal inconsistencies beyond `N stage` (`HR=0.965 [0.328–1.359], P=0.008`), including `EPX` univariate `2.023 [1.867–4.589]`, `Tumor size` univariate `2.246 [1.235–4.578], P=0.231`, and `Age` multivariate `0.963 [0.754–1.628]`.
- **`PMID 16210050` (67 citations, HTTP 403):** Geometric-mean check (`34.6^2 / 109.3 = 10.953`, `sqrt(10.9×109.3) = 34.52`) indicates a likely dropped leading `1` (`10.9–109.3 -> 0.9–109.3`) in the abstract; unverified in paywalled table.
- **`PMID 39821126` (Springer HTTP 503):** `rash p=0.454` has 3 digits whereas all 5 sibling p-values in the sentence have 4 digits `<0.05` (`0.0043, 0.0157, 0.0318, 0.0099, 0.0208`), consistent with a dropped `0` (`0.0454`); unverified in full-text table.
- **`PMID 16141015` (42 citations, HTTP 403):** For Trial 1 (`n=80`; assuming `40` vs `40`), a unique `2x2` count pair (`21/19 vs 12/28`) reproduces `OR=2.579, Wald 95% CI [1.030, 6.457]`, Wald `p=0.0431`, Yates `p=0.0692`, and Fisher `p=0.0685`; kept `unresolved_access_limited` because the blocked full text was not inspected.

## 4. Access Limits Logged (`2026-12-28`)

| PMID | Target URL / Publisher | HTTP / Status |
| --- | --- | --- |
| `20153575` | `sciencedirect.com`, `academia.edu` (note `elsevier.es` HTML succeeded) | HTTP 403 (`elsevier.es` PDF link -> HTML wrapper) |
| `40877155` | `iv.iiarjournals.org` PDF (note PMC HTML + Table IV CDN img succeeded) | HTTP 403 |
| `16136455` | `academic.oup.com` (note PMC HTML succeeded) | HTTP 403 |
| `35385932` | `doi.org/10.3760/cma.j.cn112140-20211230-01089` | Connection timeout |
| `39821126` | `link.springer.com/article/10.1007/s10067-024-07286-8` | HTTP 503 |
| `39044420` | `digitalcommons.chapman.edu` OA repository PDF | HTTP 403 |
| `23101184` | `www.jiaci.org` (no DOI) | HTTP 403 |
| `17643973` | `www.resmedjournal.com/article/S0954611107002752/pdf` | HTTP 403 |
| `16210050` | `www.jacionline.org/article/S0091674905013540/pdf` | HTTP 403 |
| `16141015` | `doi.wiley.com/10.1197/j.aem.2005.04.020` | HTTP 403 |
| `8102844` | `jamanetwork.com` (no DOI; unlinked `ErratumIn: 1993 Nov 8;153(21):2412`) | HTTP 403 |

## 5. Neutrality & Limitations

Aggregate published values only were checked; no intent is inferred and no clinical recommendations are made. `significance/check.py` relies on adjacent-token regex matching and does not detect whether a CI/p pair uses different hypotheses, tests, or rounding conventions; records lacking accessible full text (`unresolved_access_limited` and `confirmed_in_abstract_full_text_unverified`) remain unconfirmed against typeset tables.
