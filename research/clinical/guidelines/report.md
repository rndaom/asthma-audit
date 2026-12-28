# Clinical Asthma Guideline Evidence-Chain Audit

**Access date:** 2026-12-28
**Directory:** `research/clinical/guidelines/`
**Raw cache:** `research/clinical/scratch/guidelines/`

## 1. Screened vs Checked Counts

| Category | Screened / Inventoried | Checked at Reference or Full-Text Level | Notes |
|---|---:|---:|---|
| Guideline/label inventory rows (`GL-01`..`GL-24`) | 24 rows | 19 checked rows + 5 metadata-only rows | See exact non-overlapping row-by-row breakdown below (`GL-18` is 1 row bundling 3 openFDA labels + 2 enforcement records) |
| Structured guideline references extracted & cross-checked | 4,026 | 4,026 | GINA 2026 (1,072), NAEPP 2020 (264), CTS 2021 Focused (78) & Broad (53), ERS/ATS 2020 (85) & 2014 (223), ERS 2021 (80) & 2022 (140), SINA 2024 (537) & 2021 (496), Italian J Pediatr 2026 (108), Indian ICS/NCCP 2015 (453), Endocrine Rev 2024 (270), J Clin Med 2023 (167) |
| Full-text PDF/HTML evidence reviews & pages scanned | 11 documents | 11 documents | NG245 Rev N/P/Q, NG80, SIGN 158 (215 pp.), plus 6 AAH v3.0 HTML pages |
| Retracted / EoC / notice records cross-checked | 205 (staged in `scratch/guidelines/flagged_index_205.csv`) | 205 | 154 retracted publications + 6 expressions of concern + 45 retraction notices; 440 errata excluded from bulk matching |
| Curated clinical integrity watch-list entries | 19 | 19 | Vitamin D, VESTRI/Cates, VitC/Zn (incl. Ghaffari et al. 2021), BRONAS, Potts Kant, Sherman Smith, pediatric statistical audits, and adult retracted/flagged studies (Guven 2014, Konno 2015, Erin 2006, PMC11999425, PMC6544936); `PMID 40535465` excluded as out of scope |
| Automated flag hits (`citation_flags.csv`) | 23 | 23 manually audited | 0 unreviewed rows; full breakdown below |
| OpenAlex citing-works checks for key flagged/superseded records | 12 DOIs | 12 DOIs | Liu 2022 (38), VESTRI (144/148), Martineau 2016 (328/339), Jolliffe 2017 (377/395), Cates 2018 (77/78), Biltagi 2009 (82/88), Ghaffari et al. 2021 (15/15), PMC3320558 (3/3), Guven 2014 (26/26), Konno 2015 (16/16), Erin 2006 (100/280), PMC6544936 (53/56) |
| Concrete Recommendation → SR/MA → RCT chains traced | 24 | 24 | Recorded in `evidence_chains.csv` |

### 1.1 Exact `GL-01`..`GL-24` Inventory Breakdown (Non-Overlapping, Sum = 24)

| Group | Count | Rows | Exact `audit_status` values |
|---|---:|---|---|
| Checked: full text & references / evidence reviews | 11 | `GL-01`, `GL-03`, `GL-04`, `GL-05`, `GL-06`, `GL-19`–`GL-24` | `checked_full_text_and_refs` (9), `checked_recs_and_3_reviews` (1), `checked_full_text_scan` (1) |
| Checked: selected open HTML pages | 1 | `GL-13` | `checked_key_pages` (1; 9 of 93 HTML pages) |
| Checked: regulatory product labels & safety records | 1 | `GL-18` | `checked_full_relevant_sections` (1 row covering 3 openFDA labels — Advair Diskus `2025-08-08`, Symbicort `2024-04-15`, Singulair `2026-10-19` — plus FDA NIDPOE `155764` and `FR 2024-11546`) |
| Checked: bibliography-only / full text unavailable | 6 | `GL-07`–`GL-10`, `GL-11`, `GL-12` | `checked_refs_and_abstract_only` (4, paywalled), `checked_refs_only_paywalled` (1), `checked_refs_only_challenge_blocked` (1; `GL-12` Cloudflare HTTP 403) |
| Screened: metadata / archive only | 5 | `GL-02`, `GL-14`, `GL-15`, `GL-16`, `GL-17` | `metadata_superseded` (1), `screened_policy_level` (1), `screened_non_english` (2), `screened_oa_unavailable` (1) |
| **Total** | **24** | **`GL-01`..`GL-24`** | **19 checked rows (18 guidelines/consensus + `GL-18` covering 3 openFDA labels) + 5 metadata-only rows = 24** |

*Exact disposition breakdown of `citation_flags.csv` (23 rows):*
- `active_citation_site_misconduct_undisclosed`: 3 (GINA 2026 Ref 456; Italian J Pediatr 2026 Ref 59; Australian Asthma Handbook v3.0 children 6–11y — all VESTRI)
- `bibliography_only_full_text_unverified`: 1 (CTS 2021 Broad `GL-12`, CrossRef Ref 48 = VESTRI DOI match; PDF blocked by Cloudflare HTTP 403, so presence/absence of any site-exclusion caveat cannot be verified)
- `active_label_site_misconduct_undisclosed`: 2 (US FDA Advair Diskus label 2025-08-08; Symbicort label 2024-04-15 — both VESTRI)
- `active_citation_pools_flagged_site_trial`: 3 (GINA 2026 Ref 376; SINA 2024 Ref 131; SINA 2021 Ref 134 — all Cates 2018 `CD006922.pub4`)
- `active_citation_superseded_and_amended`: 1 (BTS/SIGN 158 Ref 372 — Martineau 2016 `CD011511.pub2`)
- `active_citation_erratum_and_superseded_context`: 2 (GINA 2026 Ref 502; BTS/SIGN 158 Ref 373 — both Jolliffe 2017)
- `active_citation_erratum_explicitly_disclosed`: 1 (AAH v3.0 adult complementary page — Jolliffe 2017 erratum disclosed)
- `contextual_superseded_properly_contrasted`: 1 (J Clin Med 2023 Ref 152 — Martineau 2016 contrasted with Williamson 2023 Ref 153)
- `pre_retraction_background_citation`: 1 + 1 `pre_retraction_background_citation_index_pair` (Indian ICS/NCCP 2015 Ref 388 — Guven 2014, cited 8 months prior to Dec 2015 retraction notice)
- `excluded_by_guideline_review`: 3 (NG245 Rev Q: Cao 2023 p.874, Cates 2018 pp.876–877, Stempel 2016 VESTRI p.942)
- `false_positive_regex`: 4 (NG245 Rev N Petsky/Cates 2018; NG245 Rev Q Yi/Zhan/Liu 2022; SIGN 158 Pearlman/Stempel 2009; Endocrine Rev 2024 Ref 144 Martineau/Jolliffe BMJ 2017 RTI)

## 2. Key Verified Findings

### 2.1 Retracted Publications from `flagged_index_205.csv` Across 4,026 Guideline References
Across 4,026 structured references and 11 full-text PDF/HTML guideline documents, **only one retracted study** matched by DOI/PMID/title: **Guven et al. 2014** (`PMID 25003729`, `10.12932/ap0360.32.2.2013`), cited as **Ref 388** in the **Indian ICS/NCCP 2015 guideline** (`PMC4405919`, `PMID 25948889`, published **April 2015**) as background context on obstructive sleep apnea as an asthma comorbidity. Crucially:
- The retraction notice (**`PMID 26708400`**) was published **December 2015** — **8 months after** the guideline (ordinary pre-retraction update lag).
- The primary retraction notice explicitly states the error was *"included a patient who has not given informed consent... although this error does not affect the validity of the study."*
- It had **zero** pooled or treatment-recommendation impact.

**Caveat:** Index-based retraction screening misses unflagged papers, site-level regulatory misconduct without article retraction (e.g., VESTRI below), and non-retracted statistical errors.

### 2.2 VESTRI (`SAS115358` / `NCT01462344` / Stempel et al. *NEJM* 2016): Active Reliance, CSR 109-Participant Center vs 42-Participant Untreated Gap
- **Regulatory and clinical-study-report records:**
  - FDA Notice of Initiation of Disqualification Proceedings (`https://www.fda.gov/media/155764/download`, inspection Feb 6–Apr 28, 2017) links Yvelice A. Villaman-Bencosme, M.D. (Sunrise, FL) to Protocol **SAS115358 (VESTRI)** and describes false entries in pediatric case histories. Federal Register debarment `2024-11546` (`https://www.govinfo.gov/content/pkg/FR-2024-05-28/html/2024-11546.htm`) links study coordinator Palacio and **Unlimited Medical Research LLC** to VESTRI, stating GSK reported irregularities to FDA. A 2021 federal court order (`https://www.casemine.com/judgement/us/614216e3372b700f1b4eb0fc`) recites an allegation of "more than 100 children" enrolled at Unlimited.
  - **FDA clinical review (`https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/021077Orig1s056.pdf#page=110`, printed p.14, §3.2)** identifies US **site 205463** (**109 randomized participants**, no reported serious asthma outcomes, unchanged primary conclusions when omitted).
  - **GSK SAS115358 Clinical Study Report** (`https://s3.amazonaws.com/ctr-gsk-7381/115358/bc2f8161-7391-46ad-9537-985edc713d06/71087cda-1e89-41ca-ae4e-cf4fd497a69c/gsk-115358-clinical-study-report-redact-v1.pdf`, Attachment 6 p.743, §§5.2–5.3, paired safety/efficacy tables) distinguishes **two separate counts**:
    1. **42 randomized-but-untreated participants** (`6,250 - 6,208 = 42`), who were already outside **both** analysis populations.
    2. **109 randomized participants at the single US center with a data-integrity concern** (**55 FSC / 54 FP**), excluded in the supplemental reduced analysis (`6,208 → 6,099`, i.e., `3,052 / 3,047`). Every event count is unchanged between full and reduced tables (`27/21` participants with a serious asthma outcome, `28/22` serious asthma events, `265/309` ≥1 qualifying exacerbation, `304/362` total exacerbations), so **all 109 removed records fell in the reported zero-exacerbation category** (`2,842/2,792` → `2,787/2,738`).
  - **Identity caveat:** Public records strongly connect redacted US site `205463` (109 randomized, data-integrity concern) to Unlimited Medical Research LLC, **but do not conclusively link the redacted CSR code to the clinic name**.
- **Active downstream reliance (all citing main analysis `n=6,208` with no site-exclusion disclosure):**
  - **GINA 2026** PDF pp.108–109 (printed pp.107–108), **Ref 456** (direct citation for pediatric Step 3/4 ICS-LABA safety).
  - **Australian Asthma Handbook v3.0 (2025)**, *Treatment levels for children 6–11 years* (direct citation: *"addition of LABA to ICS does not increase risk of exacerbations, [Stempel 2016]"*; note also VESTRI's primary endpoint was serious asthma-related events, with exacerbations secondary).
  - **Italian J Pediatr 2026 Expert Opinion** (`PMC12958778`, `PMID 41639716`), **Ref 59** (direct citation of 6,208 children 4–11y even in 2026).
  - **GINA 2026 Ref 376** (p.96), **SINA 2024 Ref 131** (`PMC10911239`), and **SINA 2021 Ref 134** (`PMC7908897`) all cite **Cates et al. 2018 Cochrane `CD006922.pub4`** (`PMID 30521673`), which pools AUSTRI (11,679) + **VESTRI (6,208)** without flagging the FDA NIDPOE or CSR reduced analysis. By contrast, **Busse et al. 2018 *NEJM*** (`PMID 29949492`, n=36,010; GINA Ref 377, SINA 2024 Ref 132) restricted to ages ≥12 years and did **not** include pediatric VESTRI. OpenAlex also links **JGL 2021 Executive Summary** (`PMID 36959028`, paywalled) and **French SPLF 2021** (`PMID 34799211`, paywalled) to Cates 2018 `CD006922.pub4`.
  - **US FDA Advair Diskus label** (effective `2025-08-08`, Sections 5.1 & 14) and **Symbicort label** (effective `2024-04-15`, Section 5.1) both rely on the 6,208-subject main analysis (`27/3,107` [0.9%] vs `21/3,101` [0.7%], HR `1.29` [95% CI: `0.73–2.27`], NI margin `2.7`) with no mention of the CSR `n=6,099` reduced analysis or Unlimited Medical Research LLC.
  - **NICE/BTS/SIGN NG245 Rev Q (Nov 2024)** *excluded* both Stempel 2016 VESTRI (p.942, population not relevant) and Cates 2018 `CD006922` (pp.876–877, reference-check table).
- **Bibliography-only DOI match (full text unverified):**
  - **CTS 2021 Broad Update (`GL-12`, `10.1080/24745332.2021.1945887`), CrossRef Ref 48 (`CIT0048`):** Exact DOI match to Stempel 2016 (`10.1056/NEJMoa1606356`) verified in CrossRef only. The publisher PDF was blocked by an HTTP 403 Cloudflare anti-bot challenge, so prose framing and whether the full text includes a site-exclusion caveat could not be verified.
- **Non-inferiority metric and verification (`verify_chain_numbers.py`):**
  - VESTRI's primary non-inferiority margin was a **time-to-event hazard ratio (HR) margin of `2.675`** (reported rounded as `2.7` in FDA labels), **not** a crude 2×2 risk ratio. Both full (`n=6,208`) and reduced (`n=6,099`) CSR analyses report the same time-to-event **`HR = 1.285 (95% CI: 0.726–2.272), p = 0.006`** for non-inferiority.
  - For descriptive cross-checking only (unadjusted 2×2 counts, not directly comparable to the HR NI margin): full `27/3,107` vs `21/3,101` yields RR `1.2832 [0.7271–2.2648]` (Fisher `p = 0.4692`); reduced `27/3,052` vs `21/3,047` yields RR `1.2839 [0.7275–2.2660]` (Fisher `p = 0.4692`).
- **Ordinary explanation & caveat:** Regulators and global guidelines ordinarily report the primary analysis (`n=6,208`) when a sensitivity analysis omitting a questioned site leaves the primary HR unchanged (`1.285`). Distinguishing the **main `n=6,208` analysis** from the **reduced `n=6,099` sensitivity analysis** remains essential, because zero recorded qualifying events among the 109 removed records does not establish absence of symptoms, full follow-up completion, or unredacted clinic identity. No inference of intent follows.

### 2.3 Vitamin D Evidence Chain: Zero Guideline Propagation of Liu 2022; Contrast in Erratum Handling
- **Liu 2022 (`10.3389/fnut.2022.860628`, `PMID 35873428`, `PMC9300755`):** All **38 citing works** in OpenAlex (`W4286632092`) screened: **0 major clinical practice guidelines** cite Liu 2022. Propagation is limited to secondary/umbrella reviews (notably 2026 articles `PMC13210331`, `PMC13226577`, `PMC13246613`) and one clinical brief (`10.1097/ebp.0000000000002293`). Williamson 2023 (`CD011511.pub3`, mislabeling the year as "Liu 2021") cites it solely to note improper inclusion of open-label `Dodamani 2019`.
- **Benchmark handling:**
  - **Australian Asthma Handbook v3.0 (2025)** explicitly cites **Williamson 2023** AND appends **`[published correction appears in Lancet Respir Med. 2018; 6: e27.]`** to Jolliffe 2017, while keeping ACVID 2021 (calcifediol) distinct from `<25 nmol/L`.
  - **J Clin Med 2023 (`PMC10487522`, PICO 9 Sec 3.9.1)** explicitly contrasts Martineau 2016 (Ref 152) against Williamson 2023 (Ref 153).
  - **Endocrine Reviews 2024 (`PMC11405507`, Ref 156)** cites Williamson 2023 cleanly.
- **Nuances & update lag:**
  - **GINA 2026 (PDF p.117 / printed p.116, Refs 501–504)** correctly reflects Williamson 2023's null overall finding (OR `1.04 [0.81–1.34]`, RR `0.86 [0.62–1.19]`), with two precision caveats:
    1. It cites Jolliffe 2017 (Ref 502) without noting its June 2018 erratum (`PMID 29856328`, `10.1016/S2213-2600(18)30208-X`).
    2. It pairs Ref 502 (Jolliffe 2017, `<25 nmol/L` IPD subgroup) and **ACVID 2021** (Ref 503, `PMID 33154023`, `NCT02805907`) in a single sentence referring to `"baseline 25(OH)D of less than approximately 25–30 nmol/L"`. In public records, ACVID's **eligibility criterion** was `<30 ng/mL` (`<74.88 nmol/L` at `2.496 nmol/L per ng/mL`), its **mean baseline 25(OH)D** was **`41.8 nmol/L` (intervention) / `43.7 nmol/L` (control)** (Williamson 2023 Characteristics table), its primary endpoint was asthma control (ACT) using weekly calcifediol (`16,000 IU/week`), and its exacerbation-rate effect in Williamson 2023 was `RR = 0.43 (0.22–0.82; 1 study, n=112; low-quality evidence)`. No `<25` or `<30 nmol/L` subgroup appears in the public abstract (`PMID 33154023`) or registry (`NCT02805907`); whether the paywalled *Thorax* full text reports any internal low-baseline subgroup cannot be verified without full-text access. Note also Williamson 2023 Analysis 1.4.1 (`<25 nmol/L`) is imprecise/null (`OR 0.78 [0.15–3.96]`, 4 studies, n=198; prose erroneously says "three studies").
  - **BTS/SIGN 158 (2019, updated PDF Feb 2023, Sec 6.2.8, PDF pp.63–64, Refs 372–373)** still rates **Martineau 2016** (amended Sept 13, 2017: IRR `0.63 [0.45–0.88]` → `0.64 [0.46–0.90]`) and **Jolliffe 2017** as `1++` (ordinary update lag; chronic-management scope superseded by NG245 Nov 2024, which omits Vitamin D).

### 2.4 Downstream Checks for Pediatric & Adult Flagged/Retracted Records
- **NICE/BTS/SIGN NG245 Rev Q (Nov 2024, PDF/printed p.874)** screened **Cao et al. 2023** (`PMC10698450`, `PMID 38078144` — confirmed Table 1/2/3/6–8 discrepancies in `pediatric-reviews/phase1_extraction_audit.csv`) and excluded it on protocol relevance (*"Study does not contain an intervention relevant to this review protocol"*), not integrity grounds; not pooled.
- **Zero major clinical guidelines** cited `PMC3320558`, retracted `Biltagi 2009` (`PMID 19154523`, 82/88 OpenAlex citers checked), `Ghaffari et al. (2021)` (`PMC8223044`, `10.22088/cjim.12.3.236`, 15/15 OpenAlex citers checked — 0 formal guidelines; includes narrative review `10.2147/jaa.s364964`), `He 2026` (`PMC12927119`), `Wu 2018` (`PMC6122559`), `BRONAS` (`PMC4212055`), `Potts Kant` (`PMC4394302`), `Sherman Smith` (`PMC1071052`), `Konno 2015` (`PMID 26414124`, 16/16 OpenAlex citers checked), or `PMC11999425` (`PMID 40228283`).
- **Secondary OpenAlex leads (paywalled / non-major guidelines):** Retracted `Erin 2006` (`PMID 16840747`, retracted `PMID 21288870`) was cited by the 2015 EAACI IG Biologicals task force paper (`10.1111/all.12616`, paywalled); `PMC6544936` (2019 dupilumab MA) was cited by a 2020 EAACI dupilumab SR (`10.1111/all.14268`, paywalled) and a 2025 Russian *Pediatric Pharmacology* guideline article (`10.15690/pf.v22i4.2938`).

### 2.5 Other Clinical Domains
- **AIR / MART, severe asthma biologics (incl. NICE TA278/431/565/751/880 verified live), macrolides/azithromycin, bronchial thermoplasty, allergen immunotherapy, montelukast (FDA boxed warning verified `2026-10-19`):** All checked chains are intact & current or reflect ordinary update lag / grading framework differences (e.g., GINA 2026 p.114 retains `(Evidence A)` next to Petsky 2016 FeNO while integrating null RAACENO 2022 & Murphy 2022 in text; NAEPP 2020 vs GINA 2026 diverge on BT and SLIT).

## 3. Exact Queries & Reproducible Commands

All scripts run cleanly on a **fresh repository clone with zero dependency on `scratch/`** (using tracked metadata `audit_dataset.json` and `source_manifest.csv`). Optional `--fetch` and `--mode scan` flags allow re-downloading open endpoints and re-running raw extraction into `research/clinical/scratch/guidelines/`:

- **Europe PMC REST API** (2026-12-28): `fullTextXML` for `PMC7924476`, `PMC10911239`, `PMC7908897`, `PMC12958778`, `PMC4405919`, `PMC11405507`, `PMC10487522`; targeted DOI/PMID queries.
- **CrossRef API** (2026-12-28): `https://api.crossref.org/works/<doi>` for `10.1080/24745332.2021.{1877043,1945887}`, `10.1183/13993003.{00588-2019,04173-2020,01585-2021}`, `10.1183/09031936.00202013`.
- **OpenAlex API** (2026-12-28): `cites:<work_id>` screens for Liu 2022, VESTRI, Martineau 2016, Jolliffe 2017, Cates 2018, Biltagi 2009, Ghaffari et al. (2021), PMC3320558, Guven 2014, Konno 2015, Erin 2006, and PMC6544936.
- **ClinicalTrials.gov API v2 & openFDA API** (2026-12-28): `NCT01462344`, `NCT02805907`, `ADVAIR DISKUS`, `SYMBICORT`, `SINGULAIR`.
- **Fresh-clone self-contained verification (no `scratch/` needed):**
  ```bash
  python3 research/clinical/guidelines/crosscheck_guidelines.py
  python3 research/clinical/guidelines/verify_chain_numbers.py
  ```
- **Optional raw re-acquisition & re-scan:**
  ```bash
  python3 research/clinical/guidelines/crosscheck_guidelines.py --fetch
  python3 research/clinical/guidelines/crosscheck_guidelines.py --mode scan
  ```

## 4. Documented Access Limits & Unresolved Records

1. **Paywalled/closed full-text guideline prose:** ERS/ATS 2014 & 2020, ERS 2021/2022, CTS 2021 Focused (`10.1080/24745332.2021.1877043`), JGL 2021 Exec Summary (`PMID 36959028`), French SPLF 2021 (`PMID 34799211`), EAACI 2015 (`PMID 25819018`), and EAACI 2020 (`PMID 32154939`). Checked at CrossRef reference-list / OpenAlex / PubMed abstract level only.
2. **Anti-bot challenge (stopped immediately):** CTS 2021 Broad Update PDF (`https://www.tandfonline.com/doi/pdf/10.1080/24745332.2021.1945887`) returned HTTP 403 Cloudflare challenge; prose around Ref 48 (VESTRI) remains unverified.
3. **Jolliffe 2017 erratum (`PMID 29856328`, `10.1016/S2213-2600(18)30208-X`):** PubMed lists title only; full correction text is paywalled.
4. **Non-English guidelines:** Spanish GEMA 5.4/5.5, German NVL Asthma v5.0 (AWMF `nvl-002`), and Japanese JGL 2024 screened at metadata level only.
5. **Remaining NICE NG245 diagnostic/monitoring reviews (A–M, O, R) and AAH v3.0 pages (84 of 93 HTML pages):** Scoped out after covering all primary pharmacological/monitoring/Vitamin D/severe-asthma/complementary pages.
6. **VESTRI primary NEJM text & unredacted site code:** NEJM full text/supplement paywalled. GSK SAS115358 CSR (redacted PDF) and FDA NDA `021077/S-056` are publicly cited/accessible, while the unredacted clinic name corresponding to site code `205463` remains non-public.
7. **ACVID 2021 full text (`PMID 33154023`):** *Thorax* full text is paywalled; public abstract, `NCT02805907`, and Williamson 2023 Characteristics table verify eligibility `<30 ng/mL` (`74.88 nmol/L`) and mean baseline `41.8 / 43.7 nmol/L`, but an internal post-hoc subgroup check requires full-text access.
8. **Out-of-scope record:** `PMID 40535465` is excluded from this audit to avoid duplicating separate ongoing review.
