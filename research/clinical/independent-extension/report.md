# Extension Independent Checks for Remaining `research/abstracts/` Identifiers

**Access date:** 2026-12-28
**Scope:** Bounded, read-only checks of all identifiers missing from the initial 204-row pass (`research/clinical/independent-checks/all_independent_checks.csv`) across the five `research/abstracts/` families (`counts`, `partitions`, `probabilities`, `signed`, `significance`). Sources used: batched NCBI PubMed `efetch` XML, NCBI PMC OA S3 `.1.xml`, NCBI PMC HTML and figure images, Research Square full preprint HTML (`PPR465831`), CrossRef, and OpenAlex; Europe PMC was not queried.
**Outputs:** [all_extension_checks.csv](all_extension_checks.csv), [summary_counts.csv](summary_counts.csv), [summarize_extension.py](summarize_extension.py), [signed_significance_completeness.md](signed_significance_completeness.md), and the three family extensions ([counts_ext.csv](counts_ext.csv), [counts_ext.md](counts_ext.md), [partitions_ext.csv](partitions_ext.csv), [partitions_ext.md](partitions_ext.md), [probabilities_ext.csv](probabilities_ext.csv), [probabilities_ext.md](probabilities_ext.md)).

## 1. Completeness and Zero-Overlap Reconciliation

Normalized IDs strip `MED:`, `PMID:`, `PMC:`, and `PPR:` prefixes and match case-insensitively. Zero normalized-ID overlap exists between the 179 extension rows and the prior 204 row-level checks.

| Family | Source CSV unique IDs | Prior pass (`independent-checks/`) | Extension (`independent-extension/`) | Overlap | Combined coverage |
| --- | ---: | ---: | ---: | ---: | :---: |
| `counts` | 80 | 27 | 53 | 0 | **80 / 80** |
| `partitions` | 88 | 15 | 73 | 0 | **88 / 88** |
| `probabilities` | 152 | 99 | 53 | 0 | **152 / 152** |
| `signed` | 44 | 44 | 0 | 0 | **44 / 44** |
| `significance` | 19 | 19 | 0 | 0 | **19 / 19** |
| **Total rows** | **383** | **204** | **179** | **0** | **383 / 383** |

Distinct-study accounting across both passes:

- `383` total audited rows span **`382` unique family-record identifiers** (`PMID:41956172` overlaps `signed` and `probabilities` in the prior pass) and **`379` distinct studies** after collapsing three within-family duplicate/preprint/reprint pairs: `SIG-07`/`SIG-08` (`37814234`/`PPR642381`), `SG-15`/`SG-16` (`25030199`/`25504973`), and **`CNT-14`/`CNT-EXT-53` (`36041773`/`PPR465831`)**.
- Within `independent-extension/` alone, `179` rows represent **`179` unique normalized IDs** (`0` cross-family overlap) and **`178` distinct studies not previously represented in `independent-checks/`** (excluding paired preprint `PPR465831`).
- Completeness proof for `signed` (`44/44`, 0 missing) and `significance` (`19/19`, 0 missing) is recorded in [signed_significance_completeness.md](signed_significance_completeness.md).

## 2. Extension Matrices (`n = 179`)

Full stratified counts (including `material_impact_class`, `decade`, and `paired_with_prior_check`) appear in [summary_counts.csv](summary_counts.csv).

### Evidence Tier (Strict Separation of Abstract Markers vs Full Text)

| `evidence_tier` | `counts` | `partitions` | `probabilities` | Total (`n=179`) | Share |
| --- | ---: | ---: | ---: | ---: | ---: |
| `verified_full_text` | 12 | 22 | 21 | **55** | 30.7% |
| `linked_publication_crosscheck` | 0 | 0 | 0 | **0** | 0.0% |
| `pubmed_abstract_marker_only` | 41 | 51 | 30 | **122** | 68.2% |
| `metadata_or_access_limited` | 0 | 0 | 2 | **2** | 1.1% |

Note: **`54 / 55` linked PMCIDs** across the 179 extension rows were verified directly in full text (`11/12` in `counts`, `22/22` in `partitions`, `21/21` in `probabilities`), plus `PPR465831` (`rs-1409411/v1` full Research Square HTML, HTTP 200, `211,749 B`) = **`55` `verified_full_text`**. The sole unresolved linked PMCID is **`PMC5736256`** (`PMID:29290744`, `CNT-EXT-28`: abstract-only PMC XML `9,421 B`, `oa.fcgi` HTTP 404, S3 `.1.xml` HTTP 404, DOI `jppt.kglmeridian.com` JS-only SPA shell `1,444 B`).

### Challenge Verdict

| `challenge_verdict` | `counts` | `partitions` | `probabilities` | Total (`n=179`) |
| --- | ---: | ---: | ---: | ---: |
| `confirmed_material_in_primary` | 5 | 0 | 0 | **5** |
| `confirmed_abstract_typo_primary_intact` | 5 | 0 | 1 | **6** |
| `confirmed_in_abstract_full_text_unverified` | 39 | 0 | 1 | **40** |
| `refuted_parser_or_extraction_artifact` | 2 | 28 | 0 | **30** |
| `refuted_alternate_method_or_convention` | 2 | 45 | 49 | **96** |
| `resolved_by_published_correction_or_disclosure` | 0 | 0 | 0 | **0** |
| `unresolved_access_limited` | 0 | 0 | 2 | **2** |

### Agreement / Disagreement with Prior Source Audit Narratives

| `disagreement_with_source_audit` | `counts` | `partitions` | `probabilities` | Total (`n=179`) |
| --- | ---: | ---: | ---: | ---: |
| `agrees` | 48 | 71 | 36 | **155** |
| `disagrees_refutes_claim` | 0 | 0 | 0 | **0** |
| `disagrees_upgrades_or_adds_finding` | 2 | 1 | 1 | **4** |
| `partial_or_nuance` | 3 | 1 | 16 | **20** |
| `no_prior_source_narrative` | 0 | 0 | 0 | **0** |

## 3. Upgrades, Newly Verified Full-Text Findings, and Nuances

### `disagrees_upgrades_or_adds_finding` (`n = 4`)

| ID | Family | Record | Evidence tier | Verdict | Finding beyond source audit |
| --- | --- | --- | --- | --- | --- |
| `CNT-EXT-16` | `counts` | `PMID:19957776` | `pubmed_abstract_marker_only` | `confirmed_in_abstract_full_text_unverified` | Beyond `80.9%, 36/41` (`36/41=87.80%`), abstract contains a broader internal count mismatch: `86 (83.5%) + 14 (13.6%) + 3 (2.9%) = 103` patients and `86×1 + 14×2 + 3×3 = 123` diagnoses (matching all six cause percentages) vs printed `83` and `32`. |
| `CNT-EXT-19` | `counts` | `PMID:22288513` | `pubmed_abstract_marker_only` | `confirmed_in_abstract_full_text_unverified` | Back-calculation from next sentence (`286` of wheezers = `42.7%`: `286 / 0.427 = 669.8`) indicates `670` wheezers fits both `670/1,879 = 35.66%` (`35.7%`) and `286/670 = 42.69%` (`42.7%`), vs printed `560`. |
| `PTX-14` | `partitions` | `PMID:12510415` | `pubmed_abstract_marker_only` | `refuted_parser_or_extraction_artifact` | Partition flag is a regex artifact (`21` males + `19` females = `40`, two arms `20+20=40`). **Raw XML byte check:** `"B-400 mg of budesonide twice a day."` is literal ASCII (`hex 422d343030206d67`), not a stripped UTF-8 `µ` symbol (the same XML prints `"micrograms/mL"` twice in Results). Closed Italian journal (*La Clinica Terapeutica* 2002;153:317–21, no DOI, `is_oa=False`, `cited=13`); print PDF unavailable. |
| `PEX-46` | `probabilities` | `PMID:41762435` | `pubmed_abstract_marker_only` | `confirmed_in_abstract_full_text_unverified` | `followup.csv` classified `empty_tail` `p < 0.000` as `strict_zero` without checking the adjacent CI. `MD = -4.16 (95% CI -6.75 to -1.57)` gives normal-approx `SE = 1.321, z = -3.148, p = 0.00164`, above the `0.0005` rounding cutoff for `0.000`. OpenAlex reports closed OA (`is_oa=False`, 1 cite); CrossRef HTTP 200 shows no updates; no PMCID. |

### Notable Newly Verified Full-Text Findings (`probabilities` rev2, 18 PMCIDs)

- **`PMID:37130344` (`PMC10321385`, upgraded to `confirmed_abstract_typo_primary_intact`):** Abstract prints `Mintercept = 5.73, p < .00`, whereas Results body prints `Mintercept = 5.73, p < .001` (24× `p < .001` in body).
- **Five additional body texts printing `p < 0.001` vs abstract `< 0.000`/`< 0.00`:** `20351959` (`PMC2841807`, also drops decimal in `P < 000`), `23165550` (`PMC7612815`), `38673380` (`PMC11050571`), `38812629` (`PMC11031147`), and `42194624` (`PMC13207057`).
- **`35616138` (`PMC9543356`) and `35766133` (`PMC9796899`, SPSS 27.0):** Confirm Monte Carlo exact-test `p` CIs (`0.000–0.006`, `0.000–0.009`, `0.000–0.011`) in a shared 502-patient Finnish AD cohort.
- **`36569132` (`PMC9773125`, SPSS 26):** Reports Wilcoxon `Z = 24.824, P < 0.000` and `Z = 22.94, P < 0.008` (consistent with minus-sign encoding rendered as leading `'2'`: `z=-4.824` → `1.4e-6`, `z=-2.94` → `0.0033`).

### Additional `partial_or_nuance` Highlights (`n = 20` total)

- **`counts` (3):** `CNT-EXT-15` (`19957775`: all three uncorrected Pearson `χ²` values match `13/50` to 3 decimals: `5.272`, `10.657`, `13.833`); `CNT-EXT-43` (`41218860`: Yates continuity-corrected `χ² = 17.0159` matches printed `17.02`, vs Pearson `20.41`); `CNT-EXT-45` (`42414790` / `PMC13341984`: `103` is `PSQ-SRBD ≥ 0.33`, while `16 [18%]` is the repeat-PSG subset).
- **`partitions` (1):** `PTX-54` (`37085538` / `PMC10121678`, non-asthma glioma GWAS/DNAm MR screen false positive; bonus subtype sum `6,191 + 6,305 = 12,496` vs `12,488`).
- **`probabilities` (16):** Includes the newly verified full-text nuances above plus `PEX-43` (`40379333` / `PMC12086917`: linked `ErratumIn: PMID 41401999` / `PMC12706223` adds missing 3rd author `"Tsegaye Melaku Kebede"` only; `AOR 6.91 [2.46–19.42]` gives Wald `p = 0.000245`), `PEX-22` (`27442618`, `OR 4.13 [2.45–6.95]` → `p = 9.71e-8`), `PEX-24` (`28439076`, `χ²(3) = 33.24` → `p = 2.87e-7`), `PEX-28` (`31543331`, linked `CommentIn PMID 31690533`), `PEX-50` (`PMC3537383`, conference abstract matching `PMID 27686218` text), and `PEX-52`/`PEX-53` (`PPR127437`/`PPR817880`, preprint abstracts unavailable).

## 4. `confirmed_material_in_primary` Records: Clinical Impact vs Minor Reporting Errors (`n = 5`)

All five occur in `counts` and all five are directly `verified_full_text`. `material_impact_class` in [all_extension_checks.csv](all_extension_checks.csv) and [summary_counts.csv](summary_counts.csv) separates statistical/clinical interpretation impact (`1`) from minor numerical/reporting errors with clinical conclusions intact (`4`):

| ID | Record (`PMCID` / source) | `material_impact_class` | Verified discrepancy |
| --- | --- | --- | --- |
| `CNT-EXT-39` | `PMID:38075428` (`PMC10705848`) | `statistical_or_clinical_interpretation_affected` | Visually verified Figure 2 JPEG: asthma subgroup has `107/101,132` ICS vs `53/108,493` comparison (`107/160 = 66.875%` share of deaths vs printed `"60.88%"` labeled mortality, actual ICS death share `0.106%`); COPD `382/558 = 68.46%`; subset `1.1.3` `107/1,428 = 7.49%`; `Choi 2020` appears in all three subgroups (`7.1% + 2.3% + 9.2% = 18.6%` weight). Agrees with `research/abstracts/counts/mortality.md`. |
| `CNT-EXT-38` | `PMID:37946121` (`PMC10636813`) | `minor_reporting_conclusions_intact` | Results and Discussion repeat `"33 participants (25.4%)"` among `139` fallers (`33/139 = 23.74%`, gap `1.66 pp`; `33/130 = 25.38%` if 9 missing responses). Clinical conclusions intact. |
| `CNT-EXT-36` | `PMID:33725123` (`PMC9170567`) | `minor_reporting_conclusions_intact` | Results repeats `"47/92 (52.2%)"` (`47/92 = 51.09%`, gap `1.11 pp`; `48/92 = 52.17%`). Clinical conclusions intact. |
| `CNT-EXT-35` | `PMID:33364779` (`PMC7751582`) | `minor_reporting_conclusions_intact` | Results repeats `"37/107 (36.4%)"` (`37/107 = 34.58%`, gap `1.82 pp`; `39/107 = 36.45%`). Clinical conclusions intact. |
| `CNT-EXT-53` | `PPR465831` (`rs-1409411/v1` HTML) *(paired w/ `CNT-14`)* | `minor_reporting_conclusions_intact` | Directly verified in Research Square full preprint HTML (HTTP 200, `211,749 B`): Abstract writes `"18 (45%) of the 38"` and Results writes `"in 18 (45%) participants, 10 in the ICS withdrawal group and 8 in the usual care group"` (`18/40 = 45.00%` randomized vs `18/38 = 47.37%` completers). Paired duplicate of `PMID:36041773` / `PMC9438092` (prior `CNT-14`); count once per study. |

## 5. Linked Notices Resolution (`ErratumIn` / `CommentIn`) and Coverage Limits

- **`counts` (`77` MED PMIDs):** `0` `ErratumIn`/`RetractionIn`.
- **`partitions` (`9` `ErratumIn` notices across `7` PMIDs — all checked 2026-12-28):**
  - **Verified full text in PMC (2/9; both unrelated to partition counts):** `10632281` → `PMC8684036` (`PMID:34919121`, *JAMA* 2022;327(2):185, COI disclosure update only); `32916135` → `PMC7854358` (`PMID:33412107`, *Lancet Respir Med* 2021;9(2):e18, Table 1 biomarker threshold ranges only, corroborated verbatim via OpenAlex).
  - **Access-limited Elsevier/Lancet linkinghub redirects (7/9; no PMCID/abstract, `2,561 B` JS redirect):** `25736990` (`25890659` bronze, `27707464` closed), `28903864` (`28919285` closed, `28965717` bronze), `31522849` (`32771105` bronze), `32918892` (`33412106` bronze), and `36963417` (`37084752` bronze).
- **`probabilities` (`49` MED PMIDs):** `1` `ErratumIn` (`40379333` → `41401999`/`PMC12706223`, authorship only), `1` `CommentIn` (`31543331` → `31690533`), `0` `RetractionIn`.
- **Remaining coverage limits:** `122/179` (`68.2%`) rows have no accessible open full text (`pubmed_abstract_marker_only`, including `PMC5736256`) and `2/179` (`1.1%`) are `metadata_or_access_limited` (`PPR127437`, `PPR817880`).
- **Cross-referenced new source followups:** `counts_ext.md` cross-references `research/abstracts/counts/mortality.md` and `review.csv`; `probabilities_ext.md` notes `research/abstracts/probabilities/followup.md` expansions on already-audited IDs (`35923761`, `31547356`, `38459891`, `36573775`, `35310195`) without duplicating them in `probabilities_ext.csv`.
- **Neutrality boundary:** These records separate verified primary discrepancies from abstract-only markers, parser artifacts, and reporting conventions. No inference of intent is made, and no editorial actions are proposed.

## 6. Reproducibility

Run the standalone stdlib script from any clean copy containing `counts_ext.csv`, `partitions_ext.csv`, and `probabilities_ext.csv`:

```bash
python3 research/clinical/independent-extension/summarize_extension.py
```

The script validates exact 18-column headers, row widths, enum sets, unique `ext_id` and `normalized_id` keys across all 3 families (`179` rows), flags `PPR465831`, and classifies `material_impact_class` before regenerating [all_extension_checks.csv](all_extension_checks.csv) (20 columns × 179 rows) and [summary_counts.csv](summary_counts.csv) (6 columns × 28 rows).
