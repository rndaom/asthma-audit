# Direct Corpus Notice-Classifier Audit (`223,698` Records, v3 Primary-Source & Reproducibility Audit)

Check date: `2026-12-28`
Scope: Complete audit of `scripts/screen.py` across all **225** pages of `.local/direct/` (`223,698` unique records = **`941` `notice==1`** + **`222,757` `notice==0`**; `0` mismatches vs `data/direct/index-{0000..0200}.csv`; `research/relations/snapshot.json` SHA-256 `3e1f0f91afc450aff479139986acaf70b158022eba45a78b7a0e239238da5ed6`).
Status separation: Every table and record separates **`primary_publication_status`** (what the publisher, journal, or preprint record actually is) from **`algorithm_status`** (what `scripts/screen.py` or the hardened classifier did).

Deliverables:
- [`term_audit_manifest.json`](term_audit_manifest.json) (corpus & probe SHA-256 manifest)
- [`direct_flag1_fp_audit.csv`](direct_flag1_fp_audit.csv) (**941 / 941** `notice==1` audit with separated `prior_census_status`, `primary_publication_status`, and `algorithm_status`)
- [`term_audit_fn_master.csv`](term_audit_fn_master.csv) (**589** unique rows = `588/588` Stage 1 queue + `1` Levenshtein `<= 1` discovery)
- [`term_audit_fn_confirmed.csv`](term_audit_fn_confirmed.csv) (**458** confirmed missed notices, article-side relations, updates, & republications)
- [`term_audit_skipped_covered.csv`](term_audit_skipped_covered.csv) (**23** already-covered or `research/relations`-tracked hits)
- [`term_audit_clinical_filter_audit.csv`](term_audit_clinical_filter_audit.csv) (**65** unique rows covering `66` filtered clinical-noise events)
- Validation & merge script: [`scripts/merge_and_verify_term_audit.py`](scripts/merge_and_verify_term_audit.py)

---

## 1. Executive Summary & Exact Corpus Closure

| Audit Layer | Total | Primary Publication Status | Algorithm Status / Result |
| --- | ---: | --- | --- |
| Full `data/direct` corpus (`.local/direct/00000..00224`) | **223,698** | `941` flagged + `222,757` unflagged | `0` mismatches vs `index-{0000..0200}.csv` |
| `notice==1` census & FP audit | **941 / 941** | **`612` `verified_editorial_notice_or_action`**, **`224` `unverified_access_limited_notice`**, **`105` `verified_non_notice_false_positive`** (`prior_census_status`: `612` TP / `225` unknown / `104` FP; `MED:33151656` cleanly resolved) | `screen_v1`: `941` flagged; `hardened_v2`: `840` flagged (`101` dropped, `0` added) |
| Stage 1 6-probe `notice==0` candidates | **611** unique | — | `23` skipped (`21` `already_covered_non_fp`, `2` `relations_erratum_tracked`) + **`588`** audited |
| Extra Levenshtein `<= 1` discovery | **+1** | `published_article_with_unlinked_erratum_reference` (`MED:2008988`) | `missed_by_screen_v1_title_typo_errarum_and_empty_relations` |
| **Merged `term_audit_fn_master.csv`** | **589** | **`1` `publisher_note_replacing_prior_eoc`**, **`3` `withdrawn_preprint_v2`**, **`1` `published_article_with_unlinked_erratum_reference`**, **`453` updates/republications/companion addenda**, **`131` non-notices** | `4` `confirmed_fn_genuine_notice`, `1` `confirmed_fn_article_side_relation`, `453` `confirmed_fn_republication_or_update`, `131` `not_a_notice_false_alarm` |
| Hardened classifier simulation (`223,698`) | `941 → 840` | Evaluated against `primary_publication_status` | **`612/612` (`100.00%`) verified TP recall**, **`101/105` (`96.19%`) verified FP eliminated**, **`224/224` (`100.00%`) unverified retained**, `0` added |

---

## 2. Five Newly Uncovered Missed Notices & Article-Side Relations (`notice==0`)

Every record below carried `notice==0` in `data/direct/`. None of them is a newly discovered retraction of a primary asthma RCT.

| Source / ID | `primary_publication_status` | `algorithm_status` | Verified Primary-Source Finding |
| --- | --- | --- | --- |
| **`PMC:PMC13535025`** (`10.1177/20503121261486349`, `epub` `2026-08-28`) | **`publisher_note_replacing_prior_eoc`** *(NOT a new active EoC)* | `missed_by_screen_v1_title_publishers_note_and_article_type_other` | *SAGE Open Med* Publisher's note replacing the May 18, 2026 EoC on Hooker & Miller 2020 (`10.1177/2050312120925344`, vaccinated vs unvaccinated children incl. asthma). Together with same-day Corrigendum `PMC13187378`, closes the first concern (Acknowledgements only) and reports a second concern (undisclosed data reuse in subsequent articles) as **inconclusive** due to lack of Sage access. See Section 3. |
| **`PPR:PPR205276`** (`10.21203/rs.3.rs-35942/v2`) | **`withdrawn_preprint_v2`** (`2020-08-24`; v1 `2020-06-22`) | `missed_by_screen_v1_pubtype_preprint_only_withdrawal_in_abstract` | Research Square bronchial asthma Vitamin D preprint withdrawn for *"author disagreement"*. No PubMed journal publication found; Crossref `relation`/`update-to`/`updated-by` empty. |
| **`PPR:PPR206209`** (`10.21203/rs.3.rs-61653/v2`) | **`withdrawn_preprint_v2`** (`2020-08-26`; v1 `2020-08-25`) | `missed_by_screen_v1_pubtype_preprint_only_withdrawal_in_abstract` | Research Square asthma severity YAP/HIF-1α preprint withdrawn for *"erroneous posting"*. No PubMed journal publication found; Crossref relations empty. |
| **`PPR:PPR216932`** (`10.21203/rs.3.rs-61505/v2`) | **`withdrawn_preprint_v2`** (`2020-09-17`; v1 `2020-08-24`) | `missed_by_screen_v1_pubtype_preprint_only_withdrawal_in_abstract` | Research Square asthmatic paecilomycosis preprint with withdrawal requested for *"erroneous posting"*. No PubMed journal publication found; Crossref relations empty. |
| **`MED:2008988`** (`10.1164/ajrccm/143.4_pt_1.755`, *Am Rev Respir Dis* 1991;143(4 Pt 1):755–60) | **`published_article_with_unlinked_erratum_reference`** *(original paper not retracted)* | `missed_by_screen_v1_title_typo_errarum_and_empty_relations` | Caught by Levenshtein `<= 1` scan: PubMed title embeds `[published errarum appears in Am Rev Respir Dis 1992 Aug;146(2):540]` with empty `CommentsCorrectionsList` (Europe PMC `CC: None`). PubMed abstract already embeds a `[corrected]` sentence comparing wheeze vs cough (`FEV1`, BHR, PEF variation). Crossref locates the 1992 erratum DOI **`10.1164/ajrccm/146.2.540`** (`Errata`, `1992-08-01`, `abstract: null`, `update-to: null`; **no separate PMID in PubMed**; absent from `.local/direct`). OUP landing page returned **HTTP 403**. |

**Access note for the 3 Research Square preprints:** Research Square v2 HTML returned an HTTP 200 SPA shell without server-rendered withdrawal text; primary verification completed via Crossref v1/v2 (`6/6` HTTP 200) and Europe PMC REST (`3/3` HTTP 200). All 30 remaining Probe D preprints are `active_preprint_not_withdrawn` / `correctly_unflagged_by_screen_v1`.

**Republications, Duplicate Publications, Companion Addenda, & Updates (`453` rows; not error/retraction notices):**
- **438 Cochrane `Update in` / `Update of` relations** (`432` `cochrane_update` + `6` overlapping `update_or_version` from Probes E/F): **`438 / 438` reconciled in `research/relations/versions.csv`**, **`0 / 438`** in `withdrawn_updates.csv`.
- **7 `Duplicate Publication` pubType records:** `MED:8543734`, `8835130`, `11713356`, `12756002`, `12796233`, `12950585`, `14621085`.
- **4 `Republished` records:** `MED:23341639`, `26187954`, `41698813` (`Republished:` title prefix), and `MED:8554863` (`RepublishedIn` relation).
- **3 clinical guideline addenda:** `MED:8115920`, `14531176`, `33728628`.
- **1 companion follow-up addendum:** `MED:27115049` (`PMC4988436`, *Gut Microbes* 2016 — invited follow-up companion article; Europe PMC `pubTypeList` tags `'addendum'`, PubMed `PublicationType` lists only `Journal Article`; not a correction or editorial notice).

---

## 3. Hooker & Miller 2020 — Verified 3-Document Primary-Source Chain

1. **Original article (`10.1177/2050312120925344`, `PMID:32537156`, `PMC7268563`, May 27, 2020):** *"Analysis of health outcomes in vaccinated and unvaccinated children: Developmental delays, asthma, ear infections and gastrointestinal disorders."* Crossref `updated-by` carries both `expression_of_concern` and `correction` on `2026-05-18` pointing to the same DOI (`10.1177/20503121261448849`); PubMed lists `ErratumIn PMID:42170649`.
2. **Corrigendum replacing the May 18, 2026 EoC (`10.1177/20503121261448849`, `PMID:42170649`, `PMC13187378`, `Published Erratum`):** The notice says the authors and publisher jointly replaced the prior expression of concern. Scope is **Acknowledgements section only** — adds disclosure of Pediatric Health Outcomes Initiative (PHOI), stating PHOI referred physicians from three pediatric practices (one a PHOI board member) and had no involvement in data handling, study design, study conduct, or funding. The notice specifies no change to the numbers, cohort, diagnostic codes or timing.
3. **Publisher's Note (`10.1177/20503121261486349`, `PMC13535025`, `epub` `2026-08-28`):** **`publisher_note_replacing_prior_eoc`** (not a new active EoC). Along with the same-day Corrigendum, replaces the May 18, 2026 EoC and states that a second reader concern (whether data were reused in subsequent articles without disclosure) is **inconclusive** because Sage lacks access to the necessary information.

The following numbers identify what the correction covers. They do not verify the study design or establish a causal relationship. The authors describe an observational comparison using three practices and conditional logistic regression.

**Asthma-specific estimates in `PMC7268563` (unchanged by Corrigendum `PMC13187378` and Publisher's Note `PMC13535025` — verified directly from PMC XML Tables 1–9):**
- **ICD definition (Table 1):** ICD-9 `493` / ICD-10 `J45` (*"Asthma, excludes wheezing, not otherwise specified"*).
- **Table 4 (≥3 yrs, overall):** `67/1412 (4.7%)` vs `7/629 (1.1%)`, OR **`4.49 (2.04–9.88)`**, `p = 0.0002`.
- **Table 5 (males):** `40/716 (5.6%)` vs `3/342 (0.9%)`, OR **`6.89 (2.10–22.6)`**, `p = 0.0015`.
- **Table 6 (females):** `27/696 (3.9%)` vs `4/287 (1.4%)`, OR **`2.70 (0.93–7.87)`**, `p = 0.068`.
- **Table 7 (quartiles):** Q1 `1.94 (0.59–6.40)`, Q2 `6.48 (2.64–15.9)`, Q3 `3.66 (1.42–9.46)`, Q4 `4.62 (1.68–12.7)`.
- **Table 8 (temporal):** 6m `3.10 (1.64–5.85)`, 12m `4.49 (2.04–9.88)`, 18m `3.74 (1.69–8.28)`, 24m `5.99 (2.15–16.7)`.
- **Table 9 (≥5 yrs):** `45/803 (5.6%)` vs `4/273 (1.5%)`, OR **`4.93 (1.75–13.9)`**, `p = 0.0026`.

---

## 4. False-Positive Audit of All `941` `notice==1` Records & Classifier Simulation

- **Historical vs audited status separation (`941` rows):**
  - `prior_census_status` (Phases 1–6 baseline): `confirmed_tp` = **612**, `unknown_or_access_limited` = **225**, `confirmed_fp` = **104**.
  - **`primary_publication_status` (v3 audited):** `verified_editorial_notice_or_action` = **612**, **`unverified_access_limited_notice` = 224**, **`verified_non_notice_false_positive` = 105**. **`MED:33151656`** (2012, `.local/direct` title **`"Boswellia Serrata"`**) is cleanly reclassified from `unknown_or_access_limited` → `verified_non_notice_false_positive` (`botanical_species_substring_errata`). All remaining **224** `unverified_access_limited_notice` rows were checked against `.local/direct` titles & `pubTypes` with **`0` hidden FPs remaining**.
  - `algorithm_status`: `screen_v1_flagged_hardened_v2_flagged` = **840**, `screen_v1_flagged_hardened_v2_dropped` = **101**.
- **By match locus (`941`):** `both` = **545**, `pubType_only` = **242**, `title_only` = **154**.
- **By regex trigger (non-exclusive):** `correct` = **541**, `errata` = **497**, `retract` = **233**, `corrigend` = **124**, `withdrawn` = **23**, `eoc` = **6**.
- **Non-English (`language != 'eng'`):** **60** non-`'eng'` records (`49` tagged non-English languages + `11` `language='unknown'` preprints). **30 / 30 Russian (`rus`) `notice==1` records are `verified_non_notice_false_positive`** (clinical/therapeutic `"correction"` in translated titles).
- **`105` `verified_non_notice_false_positive` breakdown:** `clinical_or_therapeutic_correction` = **39**, `other_non_notice_title_collision` = **28**, `botanical_species_substring_errata` = **16** (incl. `MED:33151656`), `statistical_or_measurement_correction` = **13**, `anatomical_or_clinical_retract_substring` = **5**, `behavioral_term_withdrawn` = **2**, `patent_document_not_scholarly_notice` = **2**.
- **Precision-hardened classifier simulation (`223,698` unique records):** `941 → 840` (`101` dropped, `0` added); **`612 / 612` (`100.00%`) `verified_editorial_notice_or_action` recall**; **`101 / 105` (`96.19%`) `verified_non_notice_false_positive` eliminated** (`4` kept: `MED:21735389`, `24155047`, `2771912`, `8924321`); **`224 / 224` (`100.00%`) `unverified_access_limited_notice` retained**.

---

## 5. Negative Sensitivity Checks (Zero Additional Missed Editorial Notices)

| Sensitivity Check | Corpus Scope | Hits Reviewed | New Genuine Editorial Notices |
| --- | ---: | ---: | ---: |
| Filtered clinical-noise withdrawal/removal audit | **65** unique (`66` filter events: `62` Probe B, `1` Probe D, `3` Probe E) | 65 / 65 | **0** (`65/65` `verified_clinical_noise_not_a_notice`) |
| `versionNumber > 1` `notice==0` preprints (of `3,841` total PPR, `2,560` with `versionList`) | **199** preprints | 199 / 199 | **0** beyond Probe D (`3` total, all already in Probe D) |
| Non-English `notice==0` broadened multilingual + bracketed scan | **25,740** records | `50` token hits (`2` strong: `MED:21158087`, `12775263` Chinese `"rectifier"` K⁺ channels) | **0** |
| Levenshtein `<= 1` typo scan (`erratum/errata/corrigendum/retraction/retracted/withdrawn/correction/addendum`) | **222,757** titles | `1` non-common-English hit | **`1`** (`MED:2008988` `errarum` — added to master) |
| Distinct `pubType` inventory (`notice==0`) | **113** distinct `pubType` values | 113 / 113 | **0** retraction/erratum/concern/withdrawal `pubTypes` (`1` *Gut Microbes* companion `'addendum'` audited in Probe A) |
| `commentCorrectionList` retraction/concern/withdrawal relations (`notice==0`) | **11** hits | 11 / 11 | **0** untracked beyond `research/relations/` |
| `extCommentList` (`CRD`) records (`notice==0`) | **328** CRD records | 328 / 328 | **0** notice/withdrawal/erratum/concern cues |

---

## 6. Reproducibility Classification & Clean-Copy Test

An end-to-end clean-copy test copied only the non-cache deliverables and scripts into a temporary workspace with **no pre-existing cache directory** (symlinking repository `data/`, `.local/`, and sibling `research/` inputs), executed `build_term_audit_candidates.py` → `audit_flag1_fp.py` → `audit_sensitivity_supplement.py` → `merge_and_verify_term_audit.py --merge`, and confirmed `0` errors and **byte-for-byte parity** across `direct_flag1_fp_audit.csv`, `term_audit_clinical_filter_audit.csv`, and `term_audit_skipped_covered.csv`. (One field mismatch in `MED:2008988`'s `doi` column between the cached-JSON and clean-copy branches of `merge_and_verify_term_audit.py` was found by the test and fixed immediately so both branches emit `10.1164/ajrccm/143.4_pt_1.755`.)

| Script | Classification | Role |
| --- | --- | --- |
| [`scripts/build_term_audit_candidates.py`](scripts/build_term_audit_candidates.py) | **`OFFLINE-REPRODUCIBLE`** | Full-corpus `223,698` ingestion, `941` census, and 6-probe FN queue |
| [`scripts/audit_flag1_fp.py`](scripts/audit_flag1_fp.py) | **`OFFLINE-REPRODUCIBLE`** | `941` FP audit & precision-hardened classifier simulation |
| [`scripts/audit_sensitivity_supplement.py`](scripts/audit_sensitivity_supplement.py) | **`OFFLINE-REPRODUCIBLE`** | `65` clinical-noise filter audit, `113` `pubType` audit, `328` CRD audit |
| [`scripts/merge_and_verify_term_audit.py`](scripts/merge_and_verify_term_audit.py) | **`OFFLINE-REPRODUCIBLE`** | Validates closure (`941/941`, `588/588 + 1 = 589`) and merges master tables |
| [`scripts/audit_fn_slice1_ppr_noneng.py`](scripts/audit_fn_slice1_ppr_noneng.py) | **`INITIAL-RETRIEVAL`** | Live checks for Probe D preprints (`33`), `199` `v>1`, `25,740` non-English |
| [`scripts/audit_fn_slice2_bib_spelling.py`](scripts/audit_fn_slice2_bib_spelling.py) | **`INITIAL-RETRIEVAL`** | Live checks for Probe B + non-Update A, `438` Cochrane updates, Levenshtein `<= 1` |
| [`scripts/audit_fn_slice3_inplace_legacy.py`](scripts/audit_fn_slice3_inplace_legacy.py) | **`INITIAL-RETRIEVAL`** | Live checks for Probe E in-place/publisher notes + Probe F legacy MED terse |
| [`scripts/recheck_hooker_primary.py`](scripts/recheck_hooker_primary.py) | **`INITIAL-RETRIEVAL`** | Primary-source 3-document retrieval & Table 1–9 comparison for Hooker & Miller 2020 |
