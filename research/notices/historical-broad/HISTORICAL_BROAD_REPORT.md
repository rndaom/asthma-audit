# Historical Broad-Corpus Notice Recovery (`broad-0250`–`broad-0700`)

Check date: `2026-12-28`
Scope: All **`36`** unique deduplicated `direct_asthma` unchecked-PDF notices across `broad-0250` (`5`), `broad-0300` (`5`), `broad-0400` (`6`), `broad-0500` (`4`), `broad-0600` (`11`), and `broad-0700` (`5`), after excluding **`1`** confirmed overlap with `research/clinical/correction-trials/corrections_audit.csv`.

- **Excluded overlap (`1`):** `PMC1884626` (`B400-P4-019` / original `HB-012`, *Br J Clin Pharmacol* 2004;58(5):563) is the exact same erratum already verified as **`CT-054`** in [`../../clinical/correction-trials/corrections_audit.csv`](../../clinical/correction-trials/corrections_audit.csv) (`PMC1884609` / `PMID:15373934`). Excluded cleanly from [`historical_broad_recovery.csv`](historical_broad_recovery.csv) (`36` rows, renumbered `HB-001`..`HB-036`).
- **Zero dosing advice:** All historical dose/technique unit corrections below are recorded strictly as archival bibliographic facts.

---

## 1. Recovery & Classification Summary (`36` Unique Rows)

| Dimension | Category | Count |
| --- | --- | ---: |
| `recovery_status` | `metadata_only_target_linked_body_unavailable` | **12** |
| | `unrecovered_paywall_or_challenge` | **8** |
| | `unrecovered_no_public_scan_or_pdf` | **6** |
| | `recovered_full_notice_visual_verified` | **6** |
| | `recovered_full_notice_text_or_html` | **4** |
| `verified_disposition_group` | `unknown_or_access_limited` | **26** |
| | `genuine_previously_missed_action` | **10** |
| `verified_notice_subtype` | `unknown_erratum_or_notice` | **26** |
| | `substantive_erratum` | **7** |
| | `minor_erratum` | **3** |
| `asthma_relevance` | `direct_asthma` | **34** |
| | `adjacent_respiratory_or_allergy` | **1** |
| | `non_asthma_broad_hit` | **1** |
| `erratum_error_category` | `not_applicable_retraction_eoc_or_non_notice` | **26** |
| | `narrative_or_methods_or_discussion_error` | **4** |
| | `dose_reporting_error` | **2** |
| | `minor_typo_or_author_metadata` | **2** |
| | `figure_or_display_error` | **1** |
| | `secondary_or_other_result_error` | **1** |
| `error_pertains_to_asthma` | `unknown_unrecovered` | **26** |
| | `yes_asthma_primary_or_dose` | **2** |
| | `yes_asthma_secondary_or_covariate_or_text` | **6** |
| | `no_non_asthma_error` | **2** |
| `classification_changed` | `false` | **26** |
| | `true` | **10** |

- **`explicit_primary_endpoint_error = 0`**. All `26` unrecovered notices remain strictly in `unknown_or_access_limited` / `unknown_erratum_or_notice`.

---

## 2. Recovered Notices (`10`: `6` Visually Verified PNG Scans + `4` Official PMC HTML)

| ID | Batch | Record | Year | Journal & Locus | Subtype / Category | Relevance / Pertains | Verified Summary (Archival) |
| --- | --- | --- | ---: | --- | --- | --- | --- |
| `HB-024` | `broad-0600` | `PMC1982353` | `1969` | *BMJ* 18 Jan 1969, p. 198, col. 3 | `substantive_erratum` / `dose_reporting_error` | `direct_asthma` / `yes_asthma_primary_or_dose` | Palmer & Diament (4 Jan, p. 31): salbutamol dose corrected from `200 mg` to **`200 μg`** (1,000× unit error). |
| `HB-013` | `broad-0400` | `PMC2802620` | `2010` | *CMAJ* 2010;182(1):65 | `substantive_erratum` / `dose_reporting_error` | `direct_asthma` / `yes_asthma_primary_or_dose` | Balter et al. (*CMAJ* 2009;181:915–22) Table 2: corrects HFA BDP (`100–250` / `>250–500` / `>500–1000 μg`) and ciclesonide (`100–200` / `>200–400` / `>400–1600 μg`) daily dose bands. |
| `HB-031` | `broad-0600` | `PMC474146` | `1994` | *Thorax* 1994, p. 96 | `substantive_erratum` / `figure_or_display_error` | `direct_asthma` / `yes_asthma_secondary_or_covariate_or_text` | BTS Asthma Guidelines (Mar 1993) Chart 6: moderate pathway `>50–75%` PEF corrected to **`50–75%`** throughout, plus dotted-arrow amendments. |
| `HB-036` | `broad-0700` | `PMC2523010` | `1926` | *BMJ* 17 Jul 1926, p. 144, col. 2 | `substantive_erratum` / `narrative_or_methods_or_discussion_error` | `direct_asthma` / `yes_asthma_secondary_or_covariate_or_text` | Dr. S. Gilbert Scott (*Method of Treating Asthma by Radiation*, 5 Jun, p. 940, col. 1): under *Technique*, **`"25 mm."`** corrected to **`"25 cm."`** (10× distance unit error). |
| `HB-026` | `broad-0600` | `PMC1985502` | `1968` | *BMJ* 6 Apr 1968, p. 64, col. 3 | `substantive_erratum` / `secondary_or_other_result_error` | `direct_asthma` / `yes_asthma_secondary_or_covariate_or_text` | *Long-term Corticosteroid Treatment of Asthma* (16 Mar, p. 661): Table IX `Group` column corrected to `5,3,4,4,3; 5,4,3; 4,4`. |
| `HB-012` | `broad-0400` | `PMC2535748` | `2008` | *CMAJ* 2008;179(7):678 | `substantive_erratum` / `narrative_or_methods_or_discussion_error` | `direct_asthma` / `yes_asthma_secondary_or_covariate_or_text` | McKenzie & Boulet (*CMAJ* 2008;179:543–8): restores omitted p. 546 sentence on asthma comorbidities/confounders in athletes and fixes print ref order. |
| `HB-025` | `broad-0600` | `PMC1985327` | `1968` | *BMJ* 9 Mar 1968, p. 654, col. 3 | `minor_erratum` / `narrative_or_methods_or_discussion_error` | `direct_asthma` / `yes_asthma_secondary_or_covariate_or_text` | *Deaths from Asthma* letter (I.W.B. Grant, 2 Mar, p. 575): restores warning against permitting patients to use powerful drugs to excess. |
| `HB-007` | `broad-0300` | `26527376` (`PMC4613736`) | `2015` | *Paediatr Child Health* 2015;20(7):361 | `minor_erratum` / `minor_typo_or_author_metadata` | `direct_asthma` / `yes_asthma_secondary_or_covariate_or_text` | French abstract wording refinement for CTS/CPS preschooler asthma position paper (`PMID:25893310`). |
| `HB-009` | `broad-0300` | `29165221` (`PMC3974113`) | `2013` | *Allergy Asthma Proc* 2013;34(1):107 | `substantive_erratum` / `narrative_or_methods_or_discussion_error` | `adjacent_respiratory_or_allergy` / `no_non_asthma_error` | Reprints corrected Abstract for FeNO trial in nonasthmatic EoE (`20.3` vs `17.6 ppb`, `p=0.009`; `PMID:23394511`). |
| `HB-023` | `broad-0600` | `PMC1943490` | `1966` | *BMJ* 10 Sep 1966, p. 632, col. 3 | `minor_erratum` / `minor_typo_or_author_metadata` | `non_asthma_broad_hit` / `no_non_asthma_error` | All 3 *Corrections* items are non-asthma (cough seizures date 1951, appointment pct `83.3` not `38.3`, author address London E.10). |

---

HB-031 describes a chart change that also appeared in the [1993 BMJ correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC1679229/). Count the two notices separately for publication history and once for the underlying chart revision. HB-036 corrects a distance in a historical methods description. Neither item changes the count of medication dose corrections. The part files retain IDs before exclusion. Use the combined table for all HB numbers in this report.

## 3. Unrecovered Notices & Access Limits (`26`)

- **`metadata_only_target_linked_body_unavailable` (`12`):** `HB-001..005` (`broad-0250`: `27931278`, `28129032`, `28129033`, `28234043`, `28562178`), `HB-006`, `HB-008`, `HB-010` (`broad-0300`: `26377055`, `26852882`, `PMC1746412`), `HB-011`, `HB-014..016` (`broad-0400`: `PMC1740053`, `PMC3814269`, `PMC3814270`, `PMC4990014`). Exact target PMIDs/PMCIDs linked; no open notice body found in PMC HTML/XML, Europe PMC, or Crossref (publisher PDFs unchecked).
- **`unrecovered_no_public_scan_or_pdf` (`6`):** `HB-017..020` (`broad-0500`: `PMC152678`, `PMC2080746`, `PMC2791656`, `PMC479331`), `HB-021..022` (`broad-0600`: `PMC1745425`, `PMC1746261`). No inline scan blob present; `citation_pdf_url` returned an HTML wrapper.
- **`unrecovered_paywall_or_challenge` (`8`):** `HB-027..030` (`broad-0600`: `PMC2328380`, `PMC2380047`, `PMC2551101`, `PMC296468`), `HB-032..035` (`broad-0700`: `PMC1953267`, `PMC2027779`, `PMC2062248`, `PMC2079071`). Official PMC HTML returned a browser verification challenge; stopped cleanly without bypass.

---

## 4. Reproducibility & Scripts

- Queue builder (`OFFLINE-REPRODUCIBLE`): [`scripts/build_historical_broad_queue.py`](scripts/build_historical_broad_queue.py).
- Recovery builders: [`scripts/build_part1.py`](scripts/build_part1.py), [`scripts/build_hb_part2.py`](scripts/build_hb_part2.py), [`scripts/build_hb_part3.py`](scripts/build_hb_part3.py).
- Validation & merge (`OFFLINE-REPRODUCIBLE`): [`scripts/merge_and_verify_historical_broad.py`](scripts/merge_and_verify_historical_broad.py) → [`historical_broad_recovery.csv`](historical_broad_recovery.csv).
