# Independent Extension Check: `abstracts/probabilities` (Remaining 53 Records, rev2)

Access date for all checks: `2026-12-28`.

## Scope and Completeness

`research/abstracts/probabilities/flags.csv` contains **152 unique records** (`220` flag rows). The prior check ([`../independent-checks/probabilities_check.csv`](../independent-checks/probabilities_check.csv)) audited **99 records** (all 98 non-`empty_tail` records, including `PPR134693` and `PPR157108`, plus `PMID 24825935`).

[probabilities_ext.csv](probabilities_ext.csv) audits the exact **53 remaining records** (`99 + 53 = 152`, **0 overlap** with the prior 204 checks): **49 `MED` PMIDs** (1 batched NCBI PubMed `efetch` XML, `HTTP 200`, `642 KB`), **2 `PMC` conference abstracts** (`PMC3537383`, `PMC6846801`, `HTTP 200`), and **2 `PPR` preprints** (`PPR127437`, `PPR817880`, not queried on Europe PMC). **All 21 linked PMCIDs** (19 `MED` PMCIDs + 2 standalone `PMC` records) are resolved at `HTTP 200` (`0` unchecked PMCIDs remaining). All 53 records carry `empty_tail` zero-bound flags only (`< 0.000`, `< 0.00`, `< .000`, `< 0.0000`, `< 000`, `< .00`).

## Summary Counts (`probabilities_ext.csv`, `n = 53`)

| Dimension | Category | Count |
|---|---|---:|
| `evidence_tier` | `verified_full_text` | 21 |
| `evidence_tier` | `pubmed_abstract_marker_only` | 30 |
| `evidence_tier` | `metadata_or_access_limited` | 2 |
| `challenge_verdict` | `refuted_alternate_method_or_convention` | 49 |
| `challenge_verdict` | `confirmed_abstract_typo_primary_intact` | 1 |
| `challenge_verdict` | `confirmed_in_abstract_full_text_unverified` | 1 |
| `challenge_verdict` | `unresolved_access_limited` | 2 |
| `disagreement_with_source_audit` | `agrees` | 36 |
| `disagreement_with_source_audit` | `partial_or_nuance` | 16 |
| `disagreement_with_source_audit` | `disagrees_upgrades_or_adds_finding` | 1 |

## Key Findings & Disagreements vs. `followup.csv`

- **Upgraded finding — `PMID 41762435` (*Probiotics Antimicrob Proteins* 2026; `disagrees_upgrades_or_adds_finding`):** `followup.csv` classifies both occurrences as `strict_zero` (`threshold`) with no secondary check. In the PubMed abstract, the first occurrence pairs `p < 0.000` with `MD = −4.16 (95% CI: −6.75, −1.57)`. Under a standard normal approximation, `SE = 1.321`, `z = −3.148`, two-sided **`p = 0.00164`** — above the `< 0.0005` rounding threshold for `0.000` (compatible with an alternate `df`/model or reporting error). OpenAlex confirms **closed OA** (`is_oa = False`, `1` citation); CrossRef returned `HTTP 200` with no `update-to` or `updated-by` records; no PMCID exists (`pubmed_abstract_marker_only`).
- **Abstract truncation confirmed vs. intact body — `PMID 37130344` (`PMC10321385`, `confirmed_abstract_typo_primary_intact`):** Abstract prints `Mintercept = 5.73, p < .00`, whereas full-text Results print `Mintercept = 5.73, p < .001` (24 occurrences of `p < .001` in body). Five additional records with `p < 0.000` / `p < 0.00` in the abstract also print `p < 0.001` in the full text (`20351959`/`PMC2841807` [plus dropped-decimal `P < 000`], `23165550`/`PMC7612815`, `38673380`/`PMC11050571`, `38812629`/`PMC11031147`, `42194624`/`PMC13207057`).
- **Published erratum identified — `PMID 40379333` (`PMC12086917`, *BMJ Open* 2025; `partial_or_nuance`):** PubMed XML links **`ErratumIn: PMID 41401999`** (`PMC12706223`, `10.1136/bmjopen-2024-090336corr1`, `2025 Dec 15`). Direct inspection of `PMC12706223` (`HTTP 200`) confirms it is an authorship correction adding missing third author `"Tsegaye Melaku Kebede"` and does not alter statistical values. Separately, `AOR 6.91 (95% CI 2.46, 19.42)` yields Wald `z = 3.667`, `p = 0.000245` (`< 0.001`, displayed as `p < 0.00` at 2 decimals).
- **PubMed XML `CommentsCorrections` screen across all 49 `MED` PMIDs:** 1 `ErratumIn` (`40379333` above), 1 `CommentIn` (`31543331` → `PMID 31690533`, not an erratum/retraction), 0 `RetractionIn`.
- **Statistically corroborated small `P` values (from printed adjacent statistics):**
  - `PMID 27442618` (`PMC4956029`): `OR 4.13 (95% CI 2.45–6.95)` → Wald `z = 5.332`, `p = 9.71e-8`.
  - `PMID 28439076` (`PMC5435088`): `χ²(3, n = 238) = 33.24` → exact upper tail `p = 2.87e-7`.
- **Monte Carlo exact-test `P` CIs & shared cohort:** Full text of `PMID 35616138` (`PMC9543356`, `p < 0.000, 95% CI 0.000–0.009` and `0.000–0.006`) and `PMID 35766133` (`PMC9796899`, IBM SPSS 27.0, both `P < 0.001, CI 0.000–0.011` and `P < 0.000, CI 0.000–0.011`) confirms Monte Carlo exact-test confidence intervals around `p` in the same 502-patient Finnish atopic dermatitis cohort.
- **Additional full-text nuances:** `PMID 36569132` (`PMC9773125`, SPSS 26) prints Wilcoxon `Z = 24.824, P < 0.000` and `Z = 22.94, P < 0.008`, where leading `'2'` appears to substitute for minus signs (`z = −4.824` → `p = 1.4e-6`, `z = −2.94` → `p = 0.0033`). `PMC3537383` (*J Thorac Dis* 2012 conference abstract `s081`) matches `PMID 27686218` (*J Asthma* 2017) text verbatim (`methacholine (P<0,014) and mannitol (P<0.000)` — probable earlier conference abstract of the same study). `PMID 37355820` encodes `< 0.000` via HTML-escaped `&lt;` in PubMed XML.

## Cross-Reference Note on New `followup.md` Additions (Excluded from CSV to Preserve Zero Overlap)

`research/abstracts/probabilities/followup.md` and `check_35923761.py` were added after the initial check and primarily expand **already-audited** identifiers (`35923761`, `31547356`, `38459891`, `36573775`, `35310195`). Running `python3 -B research/abstracts/probabilities/check_35923761.py` independently reproduced its Table 2–5 arithmetic checks. Those records already appear in `../independent-checks/all_independent_checks.csv` and are intentionally **not duplicated** in `probabilities_ext.csv`.

## Access Limits (`2026-12-28`)

- **PubMed E-utilities XML:** `HTTP 200` for all `49/49` missing `MED` PMIDs plus erratum `PMID 41401999`.
- **PMC OA S3 & PMC HTML (`21/21` linked PMCIDs resolved, `0` unchecked):** `17` via `pmc-oa-opendata.s3.amazonaws.com/<PMCID>.1/<PMCID>.1.xml` (`HTTP 200`: `PMC2841807`, `PMC7612815`, `PMC4859045`, `PMC4956029`, `PMC5435088`, `PMC6182197`, `PMC9022950`, `PMC9543356`, `PMC9796899`, `PMC9773125`, `PMC10164385`, `PMC11050571`, `PMC11031147`, `PMC12048451`, `PMC12441199`, `PMC12947441`, `PMC13207057`); `4` via `pmc.ncbi.nlm.nih.gov` HTML (`HTTP 200`: `PMC10321385`, `PMC12086917` + erratum `PMC12706223`, `PMC3537383`, `PMC6846801`).
- **Non-PMC `MED` records (`30` rows):** Evaluated from PubMed XML abstracts; `PMID 41762435` confirmed closed OA via OpenAlex (`is_oa = False`) and CrossRef (`HTTP 200`, no updates).
- **Europe PMC:** Not queried; `PPR127437` and `PPR817880` remain `unresolved_access_limited` (`metadata_or_access_limited`).
- **Scope note:** Zero-bound expressions (`p < 0.000`, `p < 0.00`) generally reflect low-precision reporting conventions; findings above do not establish intent or recover raw observations.
