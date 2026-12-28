# Independent Extension — Remaining `counts` Records (`n = 53`)

Access date: `2026-12-28`. Covers **100% of normalized identifiers in `research/abstracts/counts/flags.csv` missing from `research/clinical/independent-checks/all_independent_checks.csv` (`27` prior + `53` extension = `80/80` unique records; `0` overlap)**, and cross-checks the new followup files `research/abstracts/counts/mortality.md` and `research/abstracts/counts/review.csv`. Public sources used: cached PubMed XML (`0` `ErratumIn`/`RetractionIn` across all `77` `MED` PMIDs), `12` NCBI PMC XMLs (HTTP 200), and visual inspection of `PMC10705848` Figure 2 (`1124-9390_31_4_2023_440-448f2.jpg`, HTTP 200). Zero Europe PMC scans.

## 1. Counts & Coverage (`n = 53`)

CSV SHA-256: `108d1aaa496f39d0ebd0dfe3401aa84f303468ec44b9b2d1d683edc6392cd6cd` (`18` columns x `53` data rows).

### By `evidence_tier`
- `pubmed_abstract_marker_only`: **41**
- `verified_full_text`: **12**

### By `challenge_verdict`
- `confirmed_abstract_typo_primary_intact`: **5**
- `confirmed_in_abstract_full_text_unverified`: **39**
- `confirmed_material_in_primary`: **5**
- `refuted_alternate_method_or_convention`: **2**
- `refuted_parser_or_extraction_artifact`: **2**

### By `disagreement_with_source_audit` (vs `counts/review.csv` & `mortality.md`)
- `agrees`: **48**
- `disagrees_upgrades_or_adds_finding`: **2**
- `partial_or_nuance`: **3**

## 2. Upgrades, Disagreements & Nuances vs `counts/review.csv`

- **`22288513` (`CNT-EXT-19`, `disagrees_upgrades_or_adds_finding`)**: `counts/review.csv` left this unresolved pending weighting/response checks. Back-calculating from the next sentence (`286` severe wheezers = `42.7%`) gives `286 / 0.427 = 669.8` (**`670`**), which matches **both** abstract percentages (`670 / 1,879 = 35.66%` -> `35.7%`, and `286 / 670 = 42.69%` -> `42.7%`), vs `560 / 1,879 = 29.80%` and `286 / 560 = 51.07%`.
- **`19957776` (`CNT-EXT-16`, `disagrees_upgrades_or_adds_finding`)**: Beyond `80.9% (36/41)` (`87.80%`), the abstract prints `83 (83.5%)`, `32 (13.6%)`, `3 (2.9%)` out of `103` patients; the exact integer counts matching those percentages are **`86` (`83.50%`), `14` (`13.59%`), and `3` (`2.91%`)**, summing to `103` patients and **`86×1 + 14×2 + 3×3 = 123` total diagnoses** (reconciling `41/123=33.3%`, `30/123=24.4%`, `25/123=20.3%`, `7/123=5.7%`, `6/123=4.9%`, `4/123=3.3%`).
- **`41218860` (`CNT-EXT-43`, `partial_or_nuance`)**: Continuity-corrected Yates `χ²` for `(5/13 vs 76/85)` = **`17.0159`**, matching printed `χ² = 17.02` exactly (uncorrected Pearson = `20.41`), proving `76/85 = 89.41%` is the exact tested cell rather than printed `'85%'`.
- **`19957775` (`CNT-EXT-15`, `partial_or_nuance`)**: Extends `counts/review.csv` from 1 to **all 3** reported uncorrected Pearson chi-squares — all match `13/50` (`26.0%`) to 3 decimals (`5.272`, `10.657`, `13.833`) vs `13/44` (`6.875`, `12.529`, `15.885`).
- **`42414790` / `PMC13341984` (`CNT-EXT-45`, `partial_or_nuance`)**: Results confirms `103` is `PSQ-SRBD ≥ 0.33` (`103/110 = 94%`, `103/139 = 74%`), while `16 (18%)` applies to persistent/progressive symptoms with 12-month PSG (`16/89 = 17.98%`).

## 3. Verified Full-Text Highlights (`n = 12`) & Impact Separation for `confirmed_material_in_primary` (`n = 5`)

### `confirmed_material_in_primary` — Minor Reporting Errors vs Statistical/Clinical Impact

| ID | Record | Impact Level | Summary |
|---|---|---|---|
| `CNT-EXT-39` | `38075428` / `PMC10705848` | **Statistical/clinical interpretation affected** | Visually verified Fig 2 JPEG (`93,828 B`): Asthma `107/101,132` vs `53/108,493` (death share `107/160 = 66.875%` vs printed `60.88%` mislabeled mortality; actual ICS asthma death proportion `0.106%`), COPD `382/558 = 68.46%`, subset `1.1.3` `107/1,428 = 7.49%`; `Choi 2020` in all 3 subgroups (`7.1%+2.3%+9.2%=18.6%` wt). |
| `CNT-EXT-38` | `37946121` / `PMC10636813` | Minor numerical/reporting error; clinical conclusions intact | Body repeats `33/139` (`23.74%`) vs `25.4%` (`1.66 pp` gap; note `33/130=25.38%`). |
| `CNT-EXT-36` | `33725123` / `PMC9170567` | Minor numerical/reporting error; clinical conclusions intact | Body repeats `47/92` (`51.09%`) vs `52.2%` (`1.11 pp` gap); PE risk gradient intact. |
| `CNT-EXT-35` | `33364779` / `PMC7751582` | Minor numerical/reporting error; clinical conclusions intact | Body repeats `37/107` (`34.58%`) vs `36.4%` (`1.82 pp` gap) in descriptive AIT survey item. |
| `CNT-EXT-53` | `PPR465831` (`rs-1409411/v1`) | Minor denominator-labeling ambiguity; clinical conclusions intact | Direct HTTP 200 Research Square HTML (`211,749 B`): `18 (45%) of the 38` (`18/40=45.00%` ITT vs `18/38=47.37%` completers); Results omits denominator. Duplicate preprint of `CNT-14` (`PMID 36041773` / `PMC9438092`). |

### Other Verified Full-Text Rows (`n = 7`)
- **`confirmed_abstract_typo_primary_intact` (`n = 5`)**: `41994392` (`156/167=93.41%` vs `176`), `31528164` (`64/154=41.6%` vs `159`), `30682576` (`15/159=9.4%` vs `5/24`), `26481737` (`276/2479=11.13%` vs `176`), `42414790` (`16` w/ repeat PSG vs `103`).
- **`refuted_alternate_method_or_convention` (`n = 2`)**: `38857074` (`PMC11196912`, weighted KNHANES `N=1,704; weighted N=2,697,228`), `31651401` (`PMC6914270`, Table 2 mean scores `10.4/18`, `1.2/2`, `5.4/12`).
- **`refuted_parser_or_extraction_artifact` (`pubmed_abstract_marker_only`, `n = 2`)**: `2247966` (`+/- 0.3%` margin matched), `6343815` (`Over 70%` prefix dropped).

## 4. Scope & Access Limits (`2026-12-28`)

- **PMCID resolution (`12/12` checked in CSV & PubMed XML):** `11/12` are `verified_full_text` (`10` full-body PMC XMLs + `PMC10705848` Fig 2 JPEG; `oa.fcgi` returned HTTP 404 for `PMC10705848`). The sole remaining PMCID **`PMC5736256` (`29290744`, `CNT-EXT-28`)** returned abstract-only XML (`9,421 B`, `has_body=False`), `oa.fcgi` **HTTP 404**, S3 `PMC5736256.1.xml` **HTTP 404**, and DOI `10.5863/1551-6776-22.6.436` redirected to a `jppt.kglmeridian.com` JS-only SPA shell (`1,444 B`, no body).
- **`41` `pubmed_abstract_marker_only` records** (`40` non-PMC `MED` + abstract-only `PMC5736256`/`29290744`) could not be checked against full-text tables/PDFs within this modest pass. None carry `ErratumIn`/`RetractionIn` in PubMed XML.
- **`PPR465831` (`CNT-EXT-53`)** was verified directly from Research Square HTML (HTTP 200, `211,749 B`) and is listed separately for exact normalized-ID completeness (`27 + 53 = 80`); it is the preprint version of `PMID 36041773` (`CNT-14` in `independent-checks/counts_check.csv`) and represents one distinct study.
