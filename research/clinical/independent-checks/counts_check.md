# Independent Checks — `research/abstracts/counts/`

Access date: `2026-12-28`. Public sources checked: NCBI PubMed E-utilities XML (single batch of all 77 unique `MED` PMIDs in `counts/flags.csv`), NCBI PMC E-utilities XML (10 open PMC full-text or abstract records), ClinicalTrials.gov v2 API (`NCT02134028`, `NCT02528214`), CrossRef API, OpenAlex API, and direct open publisher HTML/PDF (`revistaalergia.mx` / `ram-184.pdf`). Zero Europe PMC bulk scans. Across all 77 `MED` PMIDs in `counts/flags.csv`, `0` carry `ErratumIn`, `RetractionIn`, `ExpressionOfConcernIn`, or `UpdateIn` tags in PubMed `CommentsCorrectionsList`.

## 1. Audit Coverage & Verdict Counts

- `counts/summary.json` baseline: `223,698` distinct records (`185,293` with abstract text), `2,730` with checked count/percentage triples, `5,903` triples (`5,469` fits, `343` small_gap, **`91` flagged in `80` records** = `77` `MED`, `2` `PMC`, `1` `PPR465831` duplicate of `PMID 36041773`).
- Audited here in `counts_check.csv`: **`27` records** (`10/10` records from `counts/README.md` incl. priority `15858257`, `7/7` additional open-PMC records from `flags.csv`, and `10` high-gap / artifact / alternate-convention `MED` records; `PPR465831` is paired with `36041773` in `CNT-14`, leaving `52` lower-gap/paywalled/non-OA records unadjudicated at full-text level).
- CSV SHA-256: `227e29c4064379b4c90a76e823f188f18187475f8794e3673d31fdd9bab5f7e7` (`16` columns x `27` rows).

- `confirmed_abstract_typo_primary_intact`: **5**
- `confirmed_in_abstract_full_text_unverified`: **15**
- `confirmed_material_in_primary`: **5**
- `refuted_alternate_method_or_convention`: **1**
- `refuted_parser_or_extraction_artifact`: **1**

## 2. Priority Deep-Dive — `PMID 15858257` (`CNT-01`)

- **Citation**: Gaszczyk G, Latos T, Slowikowski A, Janiak B. *Med Wieku Rozwoj* 2004 Jul-Sep;8(3 Pt 2):847–56 (Polish; no DOI, `is_oa=False`, OpenAlex `cited_by_count=0`, no PubMed `CommentsCorrections`).
- **Denominator check**: Reported arm totals are `40` (montelukast: `25 + 3 + 12 = 40`) and `32` (placebo: `4 + 1 + 27 = 32`; total `72`). `27/42 = 64.29%`, whereas `27/32 = 84.375%` (rounds to printed **`84.4%`**). Thus `42` is arithmetically consistent with a typo for `32`.
- **Additional discrepancy missed by `counts.py`**: Partial protection in placebo is printed as **`1/32 (3.3%)`** (`1/32 = 3.125%`, gap `0.175 pp < 1.0 pp` screen threshold; note `1/30 = 3.33%`).
- **Odds-ratio check (`OR = 1.87`)**: For complete protection (`25/40` vs `4/32`), exact crude `OR = (25 × 28) / (15 × 4) = 11.67` (Woolf 95% CI `3.42–39.82`, `RR = 5.00`, `RD = +50.0 pp`). Complete-or-partial protection gives `OR = (28 × 27) / (12 × 5) = 12.60`, `RR = 4.48`. By contrast, the raw non-responder count ratio is **`28 / 15 = 1.8667` (rounds to `1.87`)**, though `OR = 1.87` could also arise from an unstated model/contrast in the Polish text. Because the Polish full text is unavailable publicly on `2026-12-28`, verdict is `confirmed_in_abstract_full_text_unverified`.

## 3. Key New Primary-Source Findings Beyond `counts/README.md`

- **`CNT-03` (`PMID 27174756`, `ram-184.pdf`)**: Closed the PDF gap noted in `counts/README.md`. Both direct HTTP 200 HTML (`revistaalergia.mx/article/ram-184`) and `ram-184.pdf` (516,997 B) confirm Spanish abstract, Results, and Discussion all print **`4/186 (2.2%)`**; only the English abstract prints **`47/186 (2.2%)`**. Verdict: `confirmed_abstract_typo_primary_intact`.
- **`CNT-09` (`PMID 41111549`, `PMC12535299`)**: In addition to `60.7%` vs `319/552` (57.79%) and `319/522` (61.11%), the same Results paragraph prints **`57.6% (418/552)`** for cough-variant allergic asthma (`418/552 = 75.72%`), whereas its mutually exclusive subsets sum to `148 + 77 + 17 + 76 = 318` (`318/552 = 57.61%`, +100 typo). Verdict: `confirmed_material_in_primary`.
- **`CNT-07` (`PMID 38627029`, *Arch Dis Child* 2024)**: Beyond `50/66 (81.9%)` and `11/66 (18.0%)` (consistent with `n=61` submitted sites, with `50/61 = 81.97%` truncated to `81.9%`), phase I routine adherence uses semicolon format missed by `counts.py`: **`16/66; 21.4%`** (`16/66 = 24.24%`, gap `2.84 pp`). Direct `adc.bmj.com` fetch returned HTTP 403.
- **`CNT-02` (`PMID 31317041`, `PMC6601683`)**: In addition to Table 1 confirming `2,849` (2.4%) and `3,079` (2.6%) over `N=117,364`, Abstract Methods prints **`111,364`** twice instead of `117,364`. Verdict: `confirmed_abstract_typo_primary_intact`.
- **`CNT-11` (`PMID 38291494`, `PMC10826209`)**: Table 1 verifies AR `No N=987 | Yes N=564` (`564/1,551 = 36.36%`). Both Abstract and Results copied the complement (`987`) into the numerator. Abstract also prints AD `24.5% (393/1,542)` vs Table 1/Results `25.5%` (gap `0.99 pp`, below 1 pp screen). Verdict: `confirmed_material_in_primary`.
- **`CNT-12` (`PMID 35875810`, `PMC9297457`)**: Abstract copied the consent rate (`95.5%`) onto `1,476/1,512` (Results confirms `97.6%` 12-month completion). Verdict: `confirmed_abstract_typo_primary_intact`.
- **`CNT-13` (`PMID 40468299`, `PMC12139374`)**: Results XML repeats `Fifty-three samples (29%)` (`53/170 = 31.18%`, gap `2.18 pp`; `170 - 53 = 117` retained). Verdict: `confirmed_material_in_primary`.
- **`CNT-14` (`PMID 36041773`, `PMC9438092` + `PPR465831`)**: `40` randomized, 1 died, 1 lost (`n=38`). Abstract pairs `18 (45%)` with `of the 38` (`18/40 = 45.00%`, `18/38 = 47.37%`). Verdict: `confirmed_material_in_primary`.
- **`CNT-15` (`PMID 26739411`, `PMC4713881`)**: Table lists 13 cases (`3 Yes`, `9 No`, `1 NA` for atopy), inconsistent with prose `40% (4/11)` (`36.36%`). Verdict: `confirmed_material_in_primary`.

## 4. Refuted / Alternate-Convention Flags (`n = 2`)

- **`CNT-18` (`PMID 19817317`)** — `refuted_parser_or_extraction_artifact`: regex matched `'1/3 (36,2%)'` while ignoring `'More than '`; `36.2%` is consistent with `>33.3%` and matches ACT `<19 (36,2%)` in the prior sentence.
- **`CNT-19` (`PMID 26852726`)** — `refuted_alternate_method_or_convention`: `'43 (10%) of 155 treatment-emergent adverse events'` and `'54 (13%) of 154'` report patient-level percentages over the arm safety population (`N ~ 426`, implied by `18 [4%]` and `28 [6%]` diarrhoea rates), not over total TEAEs.

## 5. Unverified Access Limits (`2026-12-28`)

- `CNT-01` (`15858257`): Polish journal *Med Wieku Rozwoj* 2004, no DOI, `is_oa=False`.
- `CNT-04` (`23663334`): Chinese journal *Zhonghua Yi Xue Za Zhi* 2013, no DOI, `is_oa=False`.
- `CNT-07` (`38627029`): `adc.bmj.com` and DOI redirect returned HTTP 403; `is_oa=False`.
- `CNT-08` (`26500933`, `PMC4606262`): PMC XML is abstract-only; `jcdr.net` PDF endpoint returned HTML wrapper (`17,463 B`).
- `CNT-10` (`36356712`): CT.gov `NCT02134028` confirms `97 + 90 = 187` VENTURE rollover total but has no CRS-NP baseline measure; `annallergy.org` returned HTTP 403 (Cloudflare).
- Remaining `52` of `80` records in `counts/flags.csv` were screened via batched PubMed XML for `CommentsCorrectionsList` (`0` errata/retractions) but not individually verified against publisher full texts.
