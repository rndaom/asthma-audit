# Audit of Unresolved `Erratum in` References for Asthma Clinical Trials and Systematic Reviews/Meta-Analyses

**Access date:** 2026-12-28
**Scope:** Public-source content checks of unresolved `Erratum in` targets drawn from `research/relations/unresolved.csv` and matched to the direct Europe PMC snapshot (`1986–2015` publication window for in-scope records).
**Primary outputs:** [candidates.csv](candidates.csv), [select_candidates.py](select_candidates.py), [corrections_audit.csv](corrections_audit.csv), [summary_counts.csv](summary_counts.csv), [summarize_corrections.py](summarize_corrections.py), and shard audits ([shard1_audit.csv](shard1_audit.csv), [shard1_notes.md](shard1_notes.md), [shard2_audit.csv](shard2_audit.csv), [shard2_notes.md](shard2_notes.md), [shard3_audit.csv](shard3_audit.csv), [shard3_notes.md](shard3_notes.md), [shard4_audit.csv](shard4_audit.csv), [shard4_notes.md](shard4_notes.md)).

## 1. Selection Funnel, Publication-Type Subtypes, and Deduplication

Targets were selected from `research/relations/unresolved.csv` using `relation == "Erratum in"` (all 1,029 rows have `role == "target"` and `MED:` prefix; `original_flag` is `0` for 1,015 rows and `1` for 14 rows) and joined against the 225-page direct Europe PMC core snapshot (223,698 records scanned).

| Funnel step | Count | Notes |
| --- | ---: | --- |
| Total rows in `research/relations/unresolved.csv` | 1,039 | Includes 1,029 `Erratum in`, 6 `Retraction in`, 3 `Retraction of`, 1 `Republished from` |
| `relation == "Erratum in"` rows | 1,029 | All `role == "target"`, all `MED:` prefix |
| Unique target `record` IDs | 994 | 33 targets carry >1 `Erratum in` row |
| Matched in direct snapshot (225 pages) | 994 | 0 missing |
| Case-insensitive `asthma` in cleaned title | 593 | Substring `asthma`: 593; word boundary `\basthma\b`: 534 (59 diff: `asthmatic`, `asthmatics`, `status asthmaticus`) |
| Publication type in `{Randomized Controlled Trial, Controlled Clinical Trial, Meta-Analysis, Systematic Review}` | 121 | 100 match `\basthma\b` and 21 are substring-only (including Soler 2001 `MED:11529281`, benralizumab `MED:23866823`, and `MED:10464887`); 15 additional `Clinical Trial`/`Phase II`/`Phase III`-only records excluded; `PMID 40535465` absent |
| Deduplicated prior notice audits (`dedup_prior_notice_audit`) | 5 | Erratum/correction notice already audited in `research/notices/` (`EXT-014`, `EXTD-071`, `DIR-U091`, `DIR-U098`, `DIR-U103`): `2` `RCT_only`, `0` `CCT_only`, `3` `SR/MA` (`2` `MA_only`, `1` `SR+MA`) |
| **Novel in-scope candidates audited across 4 shards** | **116** | **`97` indexed randomized trials (`95` `RCT_only` + `2` `RCT+CCT`) + `7` `CCT`-only + `12` `SR/MA` (`5` `MA_only`, `4` `SR_only`, `3` `SR+MA`); `1` OA (`CT-100`), `115` non-OA (14 with PMCIDs); 108 with target DOI; years 1986–2015** |

### Explicit Publication-Type Subtype Breakdown (`study_subtype` / `trial_pubtype_group`)

To avoid conflating non-randomized controlled clinical trials with indexed randomized controlled trials, `corrections_audit.csv` and `summary_counts.csv` stratify all 121 records by exact `pub_types`:

| `study_subtype` | `trial_pubtype_group` | Novel (`n=116`) | Prior notice audit (`n=5`) | Total (`n=121`) |
| --- | --- | ---: | ---: | ---: |
| `randomized_trial_RCT_or_RCT_CCT` | `RCT_only` | 95 | 2 | 97 |
| `randomized_trial_RCT_or_RCT_CCT` | `RCT+CCT` (`CT-014`, `CT-092`) | 2 | 0 | 2 |
| `CCT_only` | `CCT_only` (`CT-010`, `CT-011`, `CT-013`, `CT-034`, `CT-039`, `CT-051`, `CT-063`) | 7 | 0 | 7 |
| `systematic_review_or_meta_analysis` | `MA_only` | 5 | 2 | 7 |
| `systematic_review_or_meta_analysis` | `SR_only` | 4 | 0 | 4 |
| `systematic_review_or_meta_analysis` | `SR+MA` | 3 | 1 | 4 |
| **Subtotal (`study_category` = `RCT` / `SR/MA`)** | **106 clinical trials (`99` randomized + `7` `CCT`-only), `15` `SR/MA`** | **116** | **5** | **121** |

All 7 `CCT`-only records remain `unverified` (`access_limited_content_unverified`).

Multi-erratum targets inside the 121 candidates (3 total): `MED:16055613` (`CT-059`, 4 rows), `MED:16264042` (`CT-064`, 2 rows), and `MED:17107988` (`CT-072`, 2 rows).

Deduplication breakdown of the 116 novel candidates:

- `novel`: 88 — unmentioned in prior `research/` files.
- `novel_registry_metadata_only`: 25 — 24 appear in `research/registries/publication-notices.csv` with blank `linked_PMID` (metadata only, no erratum text checked) and 1 (`MED:26727762`) appears in `research/registries/links.csv` only.
- `novel_clinical_context_only`: 2 — `CT-041` (`MED:11529281`, trial matrix row only) and `CT-079` (`MED:18214538`, screened abstract-only/paywalled).
- `novel_registry_and_clinical_context_only`: 1 — `CT-091` (`MED:19264686`, registry metadata + trial matrix row only).

Four of the five `oa_flag == "Y"` records in the 121 candidates were already covered in `research/notices/` (`CT-106`, `CT-108`, `CT-112`, `CT-118`), leaving only one novel `oa_flag == "Y"` candidate (`CT-100`, `PMC2993043` / `PMC3462503`). Fourteen novel `oa_flag == "N"` candidates also carry PMCIDs.

## 2. Headline Counts (116 Novel + 5 Prior Notice Audits = 121)

Full stratified counts appear in [summary_counts.csv](summary_counts.csv). Notice sources among the `19` evidenced novel records are separated explicitly into **`7` actual notice texts**, **`3` OpenAlex reconstructions**, **`8` PubMed abstract `[corrected]`/`[correction]` markers**, and **`1` title-only record (`CT-090`)**.

| Dimension | Category | Novel (`n=116`) | Prior notice audit (`n=5`) | Total (`n=121`) |
| --- | --- | ---: | ---: | ---: |
| `clinical_impact_priority` | `high` | 0 | 0 | 0 |
| `clinical_impact_priority` | `moderate` | 9 | 4 | 13 |
| `clinical_impact_priority` | `low` | 2 | 0 | 2 |
| `clinical_impact_priority` | `non_material` | 7 | 0 | 7 |
| `clinical_impact_priority` | `unverified` | 98 | 1 | 99 |
| `material_category` | `sample_size_or_arm_attribution` | 1 | 0 | 1 |
| `material_category` | `multiple_material_issues` | 3 | 2 | 5 |
| `material_category` | `numerical_outcome_or_table_error` | 5 | 2 | 7 |
| `material_category` | `conflict_of_interest_or_disclosure` | 1 | 0 | 1 |
| `material_category` | `minor_author_affiliation_funding_or_typo` | 8 | 0 | 8 |
| `material_category` | `indexed_abstract_discrepancy_notice_unverified` | 1 | 0 | 1 |
| `material_category` | `access_limited_content_unverified` | 88 | 1 | 89 |
| `material_category` | `erratum_not_located_publicly` | 9 | 0 | 9 |
| `access_status_group` | `verified_open_full_text` (actual notice texts) | 7 | 0 | 7 |
| `access_status_group` | `verified_openalex_reconstruction` (`abstract_inverted_index`) | 3 | 0 | 3 |
| `access_status_group` | `verified_pubmed_corrected_marker` (`[corrected]`/`[correction]`) | 8 | 0 | 8 |
| `access_status_group` | `verified_title_only` (`CT-090`) | 1 | 0 | 1 |
| `access_status_group` | `prior_notice_audit_pmc_full_text` | 0 | 4 | 4 |
| `access_status_group` | `prior_notice_audit_xml_only` | 0 | 1 | 1 |
| `access_status_group` | `access_limited_content_unverified` | 88 | 0 | 88 |
| `access_status_group` | `erratum_not_located_publicly` | 9 | 0 | 9 |

No novel record has a **verified** `dosing_correction`. `CT-080` carries `[corrected]` markers and a unit discrepancy in the indexed PubMed abstract, while its published corrigendum (`10.1016/j.rmed.2008.10.021`) returned HTTP 403 and remains `unverified` (classified `indexed_abstract_discrepancy_notice_unverified` / `unverified`).

By study subtype among the 116 novel rows:
- Evidenced (`n=19`): `16` indexed randomized trials (`15` `RCT_only` + `1` `RCT+CCT` [`CT-092`]), `0` `CCT`-only, and `3` `SR/MA` (`moderate` = `8` `RCT_only`, `1` `SR_only`; `low`/`non_material` = `7` randomized trials, `2` `SR/MA`; `unverified` with abstract marker = `1` `RCT_only` [`CT-080`]).
- No notice text or abstract marker (`n=97`): `81` indexed randomized trials, `7` `CCT`-only, and `9` `SR/MA`.

By decade: 1980s = 6, 1990s = 29, 2000s = 61, 2010s = 20 novel (1990s = 1, 2010s = 4 prior notice audits). By shard (29 rows each): evidenced = 7 (Shard 1), 7 (Shard 2), 2 (Shard 3), 3 (Shard 4); `moderate` = 3, 4, 1, 1; `low` = 2, 0, 0, 0; `non_material` = 1, 3, 1, 2; `unverified` = 23, 22, 27, 26.

Across the 116 novel records, **69 carry a resolved standalone erratum identifier** (DOI, PMCID, PMID, or direct journal notice URL), including 54 among the 98 `unverified`-priority rows (53 of the 97 rows with no notice text or abstract marker, plus `CT-080`).

### Exact Mapping of the 19 Evidenced Novel Notice Sources

- **`7` actual notice texts (`verified_open_full_text`):** `CT-037` (*BMJ* HTTP 200 HTML), `CT-054` (`PMC1884626` HTML), `CT-059` (`PMC2080723` and `PMC2111191` HTML — **2 of 4 notices only**; notices 3–4 HTTP 403), `CT-065` (*Chest* 2006 PDF p.15 open copy), `CT-092` (`PMC5464214` HTML), `CT-096` (EPA docket 1-p. publisher PDF), `CT-100` (`PMC3462503` XML).
- **`3` OpenAlex `abstract_inverted_index` reconstructions (`verified_openalex_reconstruction`):** `CT-070` (`10.1111/j.1399-3038.2006.00482.x` — **includes scraped Wiley site chrome**), `CT-094` (`10.5694/j.1326-5377.2009.tb02805.x`), `CT-113` (`10.1111/cch.12234`).
- **`8` PubMed XML abstract `[corrected]`/`[correction]` markers (`verified_pubmed_corrected_marker`):** `CT-017`, `CT-038`, `CT-045`, `CT-057`, `CT-058`, `CT-073`, `CT-080`, `CT-102`.
- **`1` title-only (`verified_title_only`):** `CT-090` (`10.1001/archpediatrics.2009.85`, CrossRef/OpenAlex title; notice HTTP 403).

## 3. Novel `moderate`-Priority Corrections (`n=9`)

No novel correction with verified primary notice text reached `high` priority. For records lacking verified notice text (`CT-080`, all 8 PubMed marker-only records, title-only `CT-090`, unverified notices 3–4 of `CT-059`, and all 97 records with no notice/marker), **no guarantee is made that conclusions, numerical outcomes, or unflagged fields were unchanged**.

| ID | Shard | Target (`PMID` / `PMCID`) | Year / Journal | Subtype | Material category | Evidence tier / locator | Summary |
| --- | :---: | --- | --- | :---: | --- | --- | --- |
| `CT-100` | 1 | `MED:20874458` / `PMC2993043` | 2010 *J Asthma* | `RCT_only` | `sample_size_or_arm_attribution` | Actual notice text: [`PMC3462503`](https://pmc.ncbi.nlm.nih.gov/articles/PMC3462503/) (`10.3109/02770903.2010.550726`) | **Openly available PMC XML corrigendum.** *Results > Plasma Cortisol AUC 0–24 h* biomarker substudy (`n=57`; **not an adverse event and not in Discussion**): swaps week-52 nonsignificant reduction (`p = .076`) from `FP/S 250/50 ug` (16.7% decrease) to **`MF/F 200/10 ug`** (2.2% decrease), and updates `p < .043` to `p <= .043` to match Figure 2. |
| `CT-065` | 3 | `MED:16424409` (SMART) | 2006 *Chest* | `RCT_only` | `multiple_material_issues` | Actual notice text: [*Chest* 2006;129(5):1393 PDF p.15](https://www.rima.org/web/medline_pdf/Chest2006_15-26.pdf) | **Erratum PDF visually verified.** Three edits to pp.24–26 (see precision note below). Primary Table 4 RCT death counts (`13 vs 3`, `37 vs 22`) were not altered. |
| `CT-054` | 2 | `MED:15373934` / `PMC1884609` | 2004 *Br J Clin Pharmacol* | `RCT_only` | `multiple_material_issues` | Actual notice text: [`PMC1884626`](https://pmc.ncbi.nlm.nih.gov/articles/PMC1884626/) | **PMC HTML verified.** (1) Table 1 ICS daily dose unit = micrograms (`13 [65%]`, mean `292 [100–800]` micrograms); (2) Table 2 wrongly bolded two NS diffs (`min DBP -2.2 [-5.1, 0.7]`, `max QRS -0.1 [-2.6, 2.3]`); (3) Ref 10 updated to *Respir Med* 2002;96:412–417. |
| `CT-070` | 4 | `MED:16925692` | 2006 *Pediatr Allergy Immunol* | `RCT_only` | `multiple_material_issues` | OpenAlex reconstruction (**with site chrome**): [`10.1111/j.1399-3038.2006.00482.x`](https://doi.org/10.1111/j.1399-3038.2006.00482.x) | **3,974-char OpenAlex `abstract_inverted_index` reconstruction containing scraped Wiley site chrome header/footer.** Reprints Table 2 12-week efficacy outcomes (`n=213 / 201 / 216`), p.5 para 6 plasma cortisol statement (`n=593`: `83%` Bud/Form vs `87%` Bud and `87%` Bud+Form `>=150 nmol/L`), and refs 14, 16, 28, 31. Prior erroneous values are not printed; **no numerical change is confirmed** and neither discrepancy magnitude nor unchanged conclusions can be established from this reconstruction alone. |
| `CT-058` | 1 | `MED:16002955` | 2005 *Chest* | `SR_only` | `numerical_outcome_or_table_error` | PubMed marker (4×): [`PMID:16002955`](https://pubmed.ncbi.nlm.nih.gov/16002955/) (`10.1378/chest.128.5.3779`) | Pooled nebulized MgSO4 Results sentence: `increase [corrected]`, `treatments [corrected]`, `SMD, 0.22; 95% CI, -0.02 to 0.47 [corrected]`, and `reduced [corrected]` hospitalizations (`RR, 0.67; 95% CI, 0.41 to 1.09`). Published erratum HTTP 403; pre-correction text and conclusions unverified. |
| `CT-045` | 1 | `MED:12475833` | 2002 *Chest* | `RCT_only` | `numerical_outcome_or_table_error` | PubMed marker (1×): [`PMID:12475833`](https://pubmed.ncbi.nlm.nih.gov/12475833/) (`10.1016/s0012-3692(16)34865-6`) | Efficacy phrase in Results: `increase [correction] in the percentage of days free from asthma symptoms (p < or = 0.05 for HFA-BDP, 160 micro g/d, vs placebo at weeks 11 to 12)`. Published erratum HTTP 403; pre-correction text and conclusions unverified. |
| `CT-017` | 2 | `MED:7774317` | 1994 *Chest* | `RCT_only` | `numerical_outcome_or_table_error` | PubMed marker (1×): [`PMID:7774317`](https://pubmed.ncbi.nlm.nih.gov/7774317/) (`10.1378/chest.107.5.1480-a/-b`) | Final 12-month ETS-exposure sentence: `51%` (experimental/counseling), `18%` (monitoring control), and `15%` (usual treatment control) decrease from pre-intervention `[corrected]`. Pre-correction values and full notice behind Elsevier JS redirect; conclusions cannot be guaranteed unchanged. |
| `CT-038` | 2 | `MED:10968496` | 2000 *Eur Respir J* | `RCT_only` | `numerical_outcome_or_table_error` | PubMed marker (1×): [`PMID:10968496`](https://pubmed.ncbi.nlm.nih.gov/10968496/) (*ERJ* 2000;16(3):579) | Secondary/threshold efficacy outcome: `3.8 times more likely to achieve AHR within the normal range ... PD20 of > or = 3.92 micromol by week 16 (p=0.03) [corrected]`. Pre-correction value and full notice unavailable (CrossRef retry HTTP 429). |
| `CT-102` | 2 | `MED:21810636` / `PMC6413330` | 2011 *Arch Pediatr Adolesc Med* | `RCT_only` | `numerical_outcome_or_table_error` | PubMed marker (1×) + CrossRef title: [`PMID:21810636`](https://pubmed.ncbi.nlm.nih.gov/21810636/) (`10.1001/archpediatrics.2011.164`) | CrossRef title (`Error in Abstract`); final Results sentence: `Symptom-free days were significantly increased [corrected] in both air cleaner groups compared with the control group (P = .03)`. Full JAMA notice HTTP 403; conclusions and unflagged edits unverified. |

### Indexed Abstract Discrepancy — Published Notice Unverified (`n=1`)

| ID | Shard | Target (`PMID`) | Year / Journal | Subtype | Material category / priority | Evidence tier / locator | Summary without inference |
| --- | :---: | --- | --- | :---: | --- | --- | --- |
| `CT-080` | 1 | `MED:18387797` | 2008 *Respir Med* | `RCT_only` | `indexed_abstract_discrepancy_notice_unverified` / `unverified` | PubMed marker (3×): [`PMID:18387797`](https://pubmed.ncbi.nlm.nih.gov/18387797/) (`10.1016/j.rmed.2008.10.021`) | The **indexed PubMed abstract** shows `800 mg/day [corrected]` vs `200 mg/day [corrected]` and `200 mg/day [corrected]` in Results alongside `100 or 400microg twice daily` in Methods (1,000× unit discrepancy in the indexed abstract). The **published corrigendum notice returned HTTP 403 and is unverified**; neither an actual dosing correction nor which specific field the erratum corrected is inferred. |

### Precision Note: `CT-065` (SMART Trial, *Chest* 2006;129(5):1393)

The *Chest* May 2006 p.1393 erratum (visually verified from PDF p.15 of the open 15-page copy; direct `journal.chestnet.org` returned HTTP 403 on 2026-12-28) makes three edits to pp.24–26:

1. **p.24 col.1 Adverse Events:** removes `"causing discontinuation"` from the statistically significant Kaplan-Meier endpoint (`"time to first serious adverse event causing discontinuation"` → `"time to first serious adverse event"`, adding `"data not shown"`, retaining `95.61%` salmeterol vs `96.18%` placebo, `p=0.022`).
2. **pp.25–26 Discussion comparative rates:** revises the SMART salmeterol-exposed asthma-related death rate from **`1.22` to `1.98` per 1,000 person-years (`+62.3%`)** and the Martin & Shakir UK LABA death rate from `2.76` to `2.80` per 1,000 person-years.
   - The **`+62.3%` change applies solely to this Discussion comparative rate**, with **no change to the primary Table 4 RCT death counts** (`13 vs 3` asthma-related deaths; `37 vs 22` combined).
   - Table 3 of the primary PDF reports only median exposure, **not** total person-years. Any denominator is therefore **inferred/back-calculated as `~6,566` person-years** (`13 × 1,000 / 1.98 = 6,565.66`) assuming `13` as numerator and `1.98` as rounded rate; it is not directly printed in the paper or erratum.
3. **p.26 Discussion (Ref 19, `n=532`):** changes `"salmeterol use ... (odds ratio, 1.05)"` to `"long-acting beta2-agonist use ... (odds ratio [OR], 0.97)"`.

**Qualified follow-up context:** Separate follow-up work in `research/trial-followup/smart/` tracks the Nelson & Dorinsky reply stating that `1.22` reflected the pooled total population rate whereas `1.98` reflected the active arm rate. A direct check of the cited CiteSeerX mirror on 2026-12-28 returned HTTP 404, so that causal explanation is noted here strictly as unverified external follow-up context rather than established from the May 2006 erratum PDF alone.

## 4. Evidenced Novel `low` (`n=2`) and `non_material` (`n=7`) Records

| ID | Shard | Target (`PMID`) | Year / Journal | Subtype | Material category / priority | Evidence tier / locator | Scope of correction and limits |
| --- | :---: | --- | --- | :---: | --- | --- | --- |
| `CT-113` | 1 | `MED:23662595` | 2014 *Child Care Health Dev* | `RCT_only` | `conflict_of_interest_or_disclosure` / `low` | OpenAlex reconstruction: [`10.1111/cch.12234`](https://doi.org/10.1111/cch.12234) | 1,215-char OpenAlex `abstract_inverted_index` reconstruction: omitted Triple P IP/royalty/COI disclosure. **Material for transparency and governance even when clinical results are unchanged** (NOT `non_material`). |
| `CT-057` | 1 | `MED:15945502` | 2005 *Eur Rev Med Pharmacol Sci* | `RCT_only` | `minor_author_affiliation_funding_or_typo` / `low` | PubMed marker (1×): [`PMID:15945502`](https://pubmed.ncbi.nlm.nih.gov/15945502/) (`9(4):226`) | `[corrected]` on subgroup `(c) mild non-allergic [corrected] asthma (19/70)`; open article PDF reads `mild non-allergic asthma (19/70)`. Separate p.226 notice not located, so pre-correction wording and unflagged edits are unverified. |
| `CT-037` | 1 | `MED:10731173` | 2000 *BMJ* | `RCT_only` | `minor_author_affiliation_funding_or_typo` / `non_material` | Actual notice text: [`bmj.com/content/320/7240/984.1`](https://www.bmj.com/content/320/7240/984.1) (`PMC56373`) | Removes inadvertent error-bars phrase from Fig 1 caption (graphs correct) and corrects author specialty (Pertti Mustajoki: endocrinology, not pulmonary medicine). |
| `CT-059` | 2 | `MED:16055613` | 2005 *Thorax* | `SR+MA` | `minor_author_affiliation_funding_or_typo` / `non_material` | Actual notice text (2/4): [`PMC2080723`](https://pmc.ncbi.nlm.nih.gov/articles/PMC2080723/), [`PMC2111191`](https://pmc.ncbi.nlm.nih.gov/articles/PMC2111191/) | Notices 1–2 (Mar/May 2006) both correct wrong Online First DOI (`10.1136/thx.2005.047803` → `040444`). **Notices 3–4 (`2008;63:1029`, `2010;65:1118`) returned HTTP 403 and remain unverified** — no guarantee about their contents or conclusions. |
| `CT-073` | 2 | `MED:17137405` | 2006 *Drugs* | `RCT_only` | `minor_author_affiliation_funding_or_typo` / `non_material` | PubMed marker (1×): [`PMID:17137405`](https://pubmed.ncbi.nlm.nih.gov/17137405/) (`67(5):759`) | `[corrected]` on manufacturer name `Astra [corrected] Zeneca`. Full *Drugs* notice unavailable (CrossRef retry HTTP 429); unflagged body/table or conclusion edits cannot be ruled out. |
| `CT-090` | 4 | `MED:19255389` | 2009 *Arch Pediatr Adolesc Med* | `RCT_only` | `minor_author_affiliation_funding_or_typo` / `non_material` | Title-only: [`10.1001/archpediatrics.2009.85`](https://doi.org/10.1001/archpediatrics.2009.85) | CrossRef/OpenAlex title names `Errors in Correspondence and Additional Information` only (full notice HTTP 403; cannot guarantee no other text or conclusions were affected). |
| `CT-092` | 2 | `MED:19483109` | 2009 *Am J Respir Crit Care Med* | `RCT+CCT` | `minor_author_affiliation_funding_or_typo` / `non_material` | Actual notice text: [`PMC5464214`](https://pmc.ncbi.nlm.nih.gov/articles/PMC5464214/) | Printer's error transposing authors Joseph R. Arron and Laura L. Koth (`Laura L. Koth, Joseph R. Arron, John V. Fahy`). |
| `CT-094` | 4 | `MED:19619101` | 2009 *Med J Aust* | `RCT_only` | `minor_author_affiliation_funding_or_typo` / `non_material` | OpenAlex reconstruction: [`10.5694/j.1326-5377.2009.tb02805.x`](https://doi.org/10.5694/j.1326-5377.2009.tb02805.x) | OpenAlex `abstract_inverted_index` reconstruction: omitted Acknowledgements funding grant details only (direct MJA DOI HTTP 403). |
| `CT-096` | 3 | `MED:19852559` | 2009 *Crit Rev Toxicol* | `MA_only` | `minor_author_affiliation_funding_or_typo` / `non_material` | Actual notice text: [EPA docket PDF](https://downloads.regulations.gov/EPA-HQ-OAR-2013-0146-0075/content.pdf) (`10.3109/10408441003598370`) | Visually verified 1-p. publisher PDF: subscript typography formatting only (`FEV1,NO2`). |

## 5. Deduplicated Prior Notice Audits (`n=5`)

These five records were excluded from the 4-way novel shards to avoid duplicate auditing; their summaries from `research/notices/` are carried into [corrections_audit.csv](corrections_audit.csv) with `dedup_status == "dedup_prior_notice_audit"`.

| ID | Target (`PMID` / `PMCID`) | Year / Journal | Subtype | Prior audit ID / notice | Summary carried from prior audit |
| --- | --- | --- | :---: | --- | --- |
| `CT-035` | `MED:10464887` | 1999 *Respir Med* | `RCT_only` | `EXT-014` (`PMID:10464829`) | PubMed `Corrected and Republished Article`; prior check inspected XML/metadata only (`unverified` content). |
| `CT-106` | `MED:22329608` / `PMC3586061` | 2012 *Drugs R D* | `RCT_only` | `EXTD-071` (`PMC3677271`) | Table values corrected in budesonide/formoterol pMDI worsening-asthma study (`moderate`). |
| `CT-108` | `MED:23144822` / `PMC3492391` | 2012 *PLoS One* | `SR+MA` | `DIR-U098` (`PMC3966895`) | Incorrect abstract summary effect estimates, 95% CIs, and heterogeneity stats (`moderate`). |
| `CT-112` | `MED:23544105` / `PMC3609729` | 2013 *PLoS One* | `MA_only` | `DIR-U091` (`PMC3692717`) | Fig 4 axis labels reversed in FEV1 meta-analysis (`moderate`; arithmetic verified exact in `research/clinical/adult-reviews/report.md`). |
| `CT-118` | `MED:24963658` / `PMC4070887` | 2014 *PLoS One* | `MA_only` | `DIR-U103` (`PMC4201577`) | Figs 3 and 4 incorrect in RANTES asthma meta-analysis plus missing funding text (`moderate`). |

## 6. Access Limits, Unverified Records, and Disambiguation Notes

Of the 116 novel candidates, **97 have no notice text or abstract marker** (`88` `access_limited_content_unverified`, `9` `erratum_not_located_publicly`), and **`CT-080`** additionally remains `unverified` because its published corrigendum returned HTTP 403 (**98 `unverified` priority total**):

- **Access limits (`88`):** Publisher HTTP 403/Cloudflare blocks (e.g., *Chest*, *ERJ*, *Thorax*, *JAMA*, *AJRCCM*, *NEJM*, Wiley, Taylor & Francis, SciELO, JIACI), Elsevier `linkinghub` JS paywall redirects, Springer HTTP 503, Wolters Kluwer login redirects, Thieme JS challenge, PMC reCAPTCHA/PoW interstitials, and one DNS failure (`allergyasthmaproc.com`). Automated checks stopped immediately on all anti-bot/CAPTCHA gates.
- **Rate limits & missing standalone records (`9`):** `CT-001`, `CT-006`, `CT-008`, `CT-015`, `CT-023`, `CT-025`, `CT-036`, `CT-040`, and `CT-117` (MAGNETIC) had no standalone erratum record returned by PubMed/CrossRef (OpenAlex anonymous search also returned HTTP 429 on 2026-12-28).
- **No guessing rule:** Search-index leads whose primary notice could not be fetched directly are kept strictly outside verified classifications (detailed in [shard1_notes.md](shard1_notes.md)–[shard4_notes.md](shard4_notes.md)). Priority manual follow-ups include `CT-080`, `CT-058`, `CT-045`, `CT-038`, `CT-017`, `CT-102`, `CT-059` (notices 3–4), `CT-073`, `CT-064` (dual *ERJ* errata), `CT-072` (dual *ERJ* errata), `CT-091` (*NEJM* `10.1056/nejmx110005`), `CT-041` (Soler 2001 omalizumab), `CT-097`, `CT-002`, `CT-079`, `CT-111`, `CT-047`, `CT-061`, and `CT-011`.
- **Disambiguation traps avoided:** Excluded adjacent or unrelated same-page hits documented across shards, including `CT-054` adjacent erratum `PMC1884624` (`Choonara` vs verified `PMC1884626`), `CT-027` unrelated 48-char OpenAlex snippet, `CT-015` unrelated transfer-factor letter, `CT-121` *JIACI* `26(3):144` guideline vs `26(2):144` erratum, plus unrelated DOI/PMID hits in Shards 1 and 3 (`shard1_notes.md`, `shard3_notes.md`).

## 7. Ordinary Explanations and Caveats

- Published errata reflect standard post-publication editorial maintenance: typesetting/subscript errors (`CT-096`), transposed author lines (`CT-092`), DOI assignments (`CT-059` notices 1–2), omitted funding acknowledgements (`CT-094`), omitted royalty/COI disclosures (`CT-113` — material for transparency and governance even when clinical results are unchanged), table formatting (`CT-054`, `CT-070`), Results biomarker arm swaps (`CT-100`), or Discussion comparative-rate/text revisions (`CT-065`). Correction presence does **not** imply misconduct or intent.
- Historical pre-2015 records are heavily non-OA (`115/116` novel records have `oa_flag == "N"`), so evidenced classifications disproportionately reflect records with PubMed `[corrected]` abstract markers, PMC deposits, OpenAlex `abstract_inverted_index` reconstructions, or archived open PDFs. The evidenced subset (`19/116`, `16.4%`; `7/116`, `6.0%` actual notice texts) should not be extrapolated as an unbiased rate across the 97 unverified paywalled/unlocated records.
- For the `8` PubMed marker-only records (`CT-017`, `CT-038`, `CT-045`, `CT-057`, `CT-058`, `CT-073`, `CT-080`, `CT-102`), title-only `CT-090`, unverified notices 3–4 of `CT-059`, and chrome-containing OpenAlex reconstruction `CT-070`, pre-correction wording and any body/table edits outside the retrieved fragment remain unverified; **no guarantee can be made that conclusions were unchanged**.

## 8. Reproducibility

Two standalone Python 3 stdlib scripts reproduce candidate selection and summary aggregation:

1. **Candidate selection (`select_candidates.py`):**

```bash
# Verify candidates.csv deterministically from research/relations/unresolved.csv + .local/direct/*.json.gz
python3 research/clinical/correction-trials/select_candidates.py --check

# Public-source retrieval without .local/direct/ (uses NCBI PubMed E-utilities efetch; avoids bulk Europe PMC)
python3 research/clinical/correction-trials/select_candidates.py --public-fetch --out /path/to/public_candidates.csv
```

Note that live PubMed E-utilities queries reflect current MEDLINE records rather than the archived `.local/direct/` snapshot and do not include Europe PMC's `isOpenAccess` flag directly.

2. **Audit merge and summary counts (`summarize_corrections.py`):**

Run from any clean copy of this directory containing `candidates.csv` and `shard1_audit.csv`–`shard4_audit.csv` (requires no `scratch/` and no `.local/direct/`):

```bash
python3 research/clinical/correction-trials/summarize_corrections.py
```

The script validates exact 18-column headers, row widths, enum values, non-overlapping shard coverage (`116` novel rows), and the `5` deduplicated prior-notice rows before regenerating [corrections_audit.csv](corrections_audit.csv) (24 columns × 121 rows) and [summary_counts.csv](summary_counts.csv) (5 columns × 52 rows).
