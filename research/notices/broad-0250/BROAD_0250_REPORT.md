# Phase 7 Incremental Notice Checkpoint (`data/broad/index-0250.csv` & `index-0275.csv`)

Check date: `2026-12-28`
Checkpoint scope: **2** complete `data/broad` shards (`index-0250.csv` + `index-0275.csv`; `49,997` raw & unique rows; `next_broad_from = "0300"`). *(Scope boundary: `data/direct` reached `cursor_exhausted = true` at `index-0200.csv` in Phase 5; unkeyed erratum references and `commentCorrectionList` target links are tracked separately in `research/relations/`.)*
Merged tables:
- [`broad_0250_already_covered.csv`](broad_0250_already_covered.csv) (**68** rows)
- [`broad_0250_dispositions.csv`](broad_0250_dispositions.csv) (**208** truly new rows, 30 columns)
- [`broad_0250_genuine_missed.csv`](broad_0250_genuine_missed.csv) (**157** genuine previously missed actions)
- [`broad_0250_substantive_outcomes.csv`](broad_0250_substantive_outcomes.csv) (**32** substantive health-outcome or asthma-in-outcome-definition rows)
- [`broad_0250_manifest.json`](broad_0250_manifest.json) (exact shard SHA-256 digests & checkpoint cursor)
- Validation & merge script: [`scripts/merge_and_verify_broad_0250.py`](scripts/merge_and_verify_broad_0250.py)

---

## 1. Exact 2-Shard Set Closure & Manifest

| Shard | Rows | `notice==1` | SHA-256 (prefix 12) |
| --- | ---: | ---: | --- |
| `data/broad/index-0250.csv` | 24,999 | 144 | `df2e6ea33048` |
| `data/broad/index-0275.csv` | 24,998 | 132 | `07593ab21987` |
| **Total (2 shards)** | **49,997** | **276** | `0` intra-shard repeats |

- **Set closure (`276 / 276`):** `68` already covered (`48` `master_direct`, `16` `prior_direct_0000_0200`, `4` `master_linked`) + `208` truly new (`205 MED`, `2 PMC`, `1 PPR`) = **`276`** (`overlap = 0`, `missing = 0`, `extra = 0`).
- **Overall `data/broad` progress:** `299,986 / 733,096` unique records processed (`cursor_exhausted = false`; next checkpoint **`--broad-from 0300`**).
- **Prior covered sets deduplicated against:** `research/notices/master_notices_audit.csv`, `data/direct/index-{0000..0200}.csv` (`941` keys), and `data/broad/index-{0000..0225}.csv` (`1,351` keys).

---

## 2. Classification Breakdown (`208` Truly New Rows)

| Dimension | Category | Count | % |
| --- | --- | ---: | ---: |
| **Disposition** | `genuine_previously_missed_action` | **157** | 75.5% |
| | `unknown_or_access_limited` | **30** | 14.4% |
| | `false_positive_notice_flag` | **21** | 10.1% |
| **Notice subtype** | `retraction` | **101** | 48.6% |
| | `unknown_erratum_or_notice` | **33** | 15.9% |
| | `minor_erratum` | **30** | 14.4% |
| | `substantive_erratum` | **20** | 9.6% |
| | `not_a_notice` | **21** | 10.1% |
| | `eoc` | **1** | 0.5% |
| | `retraction_notice` | **1** | 0.5% |
| | `preprint_withdrawal_or_notice` | **1** | 0.5% |
| **Asthma relevance** | `non_asthma_broad_hit` | **73** | 35.1% |
| | `adjacent_respiratory_or_allergy` | **70** | 33.7% |
| | `incidental_mention` | **55** | 26.4% |
| | `direct_asthma` | **10** | 4.8% |
| **Asthma in outcome definition** | `no_non_asthma_outcome` | **173** | 83.2% |
| | `unknown_fulltext_unavailable` | **18** | 8.7% |
| | `yes_primary_or_secondary_outcome` | **11** | 5.3% |
| | `yes_subgroup_or_covariate` | **5** | 2.4% |
| | `not_applicable_review` | **1** | 0.5% |
| **Health-related correction category** | `dose_reporting_error` | **1** | 0.5% |
| | `primary_outcome_error` | **1** | 0.5% |
| | `other_substantive_health_outcome_or_figure` | **19** | 9.1% |
| | `none_or_minor` | **30** | 14.4% |
| | `not_applicable_or_unknown` | **157** | 75.5% |
| **Access status detail** | `recovered_pmc_xml` | **116** | 55.8% |
| | `not_applicable_metadata_sufficient` | **49** | 23.6% |
| | `xml_body_absent_pdf_unchecked_or_unavailable` | **33** | 15.9% |
| | `recovered_pubmed_abstract_or_open_html` | **10** | 4.8% |

> **Zero premature paywall labels:** `verified_paywall_subscription_required = 0`. All **33** unrecovered notice bodies are cleanly recorded as `xml_body_absent_pdf_unchecked_or_unavailable`.

---

## 3. Ten selected corrections involving dosing, results or presentation

Only one of these ten notices explicitly identifies a change to a primary outcome. It concerns an ultrasound-based estimate for an anaphylaxis device. None of the ten establishes a change to an asthma trial’s primary endpoint. The inclusion of a disease in a study and the scope of its correction are separate questions.

We checked the notice bodies in public PMC HTML for the JAMA correction and cached PMC XML for the other nine. We compared the stated outcomes with linked target abstracts. The eight entries below the first two fall under `other_substantive_health_outcome_or_figure`, including corrections to labels and descriptive text. An important result can warrant correction without a documented primary endpoint designation.

| ID and notice | Scope | What the correction establishes |
| --- | --- | --- |
| [B250-P1-030](https://pmc.ncbi.nlm.nih.gov/articles/PMC12549148/) | Adult asthma review, dose reporting | The October 2017 JAMA correction (PMID 29067403, DOI 10.1001/jama.2017.11827) changes Table 2, LAMA row, usual dosing from “1 puff daily” to “2 inhalations once daily” in the [July 2017 review](https://pubmed.ncbi.nlm.nih.gov/28719697/) (DOI 10.1001/jama.2017.8372). The review has no study endpoint. This describes a historical correction. |
| [B250-P1-024](https://pmc.ncbi.nlm.nih.gov/articles/PMC5501593/) | Anaphylaxis, primary outcome | Correcting Jext 0.15 mg needle length from 15.7 to 13 mm changed the estimated intra-osseous risk from 38% to 11% in children weighing 15–30 kg. The [study](https://pubmed.ncbi.nlm.nih.gov/26949403/) used ultrasound measurements to estimate injection depth. |
| [B250-P1-021](https://pmc.ncbi.nlm.nih.gov/articles/PMC5790681/) | Severe asthma, cross-sectional association | In the abstract and Table 4, the odds ratio relating quality of life to asthma control changed from 0.38 to 0.038. The notice retained the interval 0.004–0.341. No independent verification of the reported significance test was performed here. |
| [B250-P1-027](https://pmc.ncbi.nlm.nih.gov/articles/PMC6892269/) | COPD and asthma, interpretation | The revised GBD Discussion gives declines in age-standardised DALY rates of 43.7% for COPD and 42.8% for asthma between 1990 and 2015. The notice also adds authors and updates an affiliation. It does not describe a reanalysis. |
| [B250-P1-044](https://pmc.ncbi.nlm.nih.gov/articles/PMC6429721/) | Multiple diseases, Table 1 headings | Column headings naming four diseases were replaced with income quartiles. The [target](https://pubmed.ncbi.nlm.nih.gov/29780025/) measured incident asthma in 66,627 people among several outcomes. The notice describes no change to an asthma estimate. |
| [B250-P1-048](https://pmc.ncbi.nlm.nih.gov/articles/PMC7390508/) | Child anxiety, score coding | Reanalysis of Spence Children’s Anxiety Scale scores changed estimates in Table 2, supplementary Table 3 and Figure 1. Previously significant associations remained significant according to the authors. |
| [B250P2-024](https://pmc.ncbi.nlm.nih.gov/articles/PMC7665177/) | COPD, secondary result | The RESCUE abstract now reports 18 vs 34 exacerbation events. The [trial](https://pubmed.ncbi.nlm.nih.gov/33145441/) identified symptom recovery measured by the COPD Assessment Test as the primary efficacy outcome. |
| [B250P2-009](https://pmc.ncbi.nlm.nih.gov/articles/PMC7267784/) | COPD, subgroup figure | The pooled GOLDEN 3/4 Figure 4 placebo Q2 label changed from −0.012 to 0.012. |
| [B250P2-004](https://pmc.ncbi.nlm.nih.gov/articles/PMC7007496/) | COPD, survival plots | The authors replaced Figure 3 Kaplan–Meier plots on page 63. The notice does not specify a change to mortality estimates. |
| [B250-P3-044](https://pmc.ncbi.nlm.nih.gov/articles/PMC9044745/) | Vaccine hesitancy, incidental asthma mention | Removing five duplicate survey preassessments changed counts and percentages. Two effects lost significance in Figure 3 and Table 3. The authors reported unchanged main conclusions. Asthma appears in a survey example. |

---

## 4. Notable Asthma-in-Outcome, Integrity, & Retraction Findings

- **Asthma embedded in multi-disease outcome definitions (no `"asthma"` in title):**
  - `B250-P1-050` (`MED:31484516`, `PMC6724375`, *BMC Med Inform Decis Mak* 2019): corrects Table 1 claims-based algorithms for 30 morbidities including **Asthma (`ICD-9 493 / ICD-10 J45`)**.
  - `B250-P4-17` (`MED:36382154`, `PMC9635325`, *Global Heart* 2022): WHF COVID-19 erratum updates Table 2b including **asthma (`n=219`, `4.1%`)** and removes `"or MACE outcomes"` wording.
  - `B250-P4-29` (`MED:37387729`, `PMC10302119`, *Prev Med Rep* 2023): target abstract (`PMID:35855927`) explicitly includes **asthma** among BRFSS chronic outcomes (corrigendum body absent from XML).
  - `B250P2-006` (`PMC7190388`, SPIROMICS) and `B250P2-023` (`PMC7685596`, Rescue2-monitor): minor grant/sponsor errata with asthma as subgroup/covariate.
- **Additional key substantive & integrity items:**
  - `B250P2-008` (`MED:32554775`, *ERJ* 2020): IMPACT COPD trial Methods typo corrected CAT range **`0–400` → `0–40`**.
  - `B250P2-014` (`PMC7422234`, *Respir Res* 2020): Discussion revised after authors noted **references 26 and 27 were retracted in 2016**.
  - `B250-P1-002` (`MED:24069158`, `PMC3777958`, *PLoS One* 2013): airway inflammation study retracted **`2022-05-19`** (`PMID:35587925`, `10.1371/journal.pone.0268929`; prior 2013 erratum annotation).
  - `B250P2-012` (`PMC7385586`, *Biosci Rep* 2020): **EoC** on rat COPD autophagy study (later retracted `BSR-20170803_RET`).
  - `B250P2-044` (`PMC8385973`, *Respir Res* 2021): **retraction notice** for COPD ASM H2S study over duplicated blots in Figs 3a and 5a.
  - `B250-P4-52` (`PPR:PPR804342`, bioRxiv 2024): IL-17C tonsillitis preprint withdrawn over blot data selection/analysis error.
  - `B250-P1-012` (`PMC5266121`): HDM SLIT allergen potency Table 1 (p. 125). `B250-P1-008` (`PMC5088668`): cow's milk allergy OIT Table 3 & Fig 1. `B250-P1-047` (`PMC6660688`): replaced Fig 1 flow-cytometry panels sourced from different datasets. `B250-P4-16` (`PMC9641768`): *Respir Res* 2022 COPD bronchodilator timing Table 1 & Cox covariates.
- **Broad-query retraction profile:** All **101** newly uncovered `retraction` records (`1` in Part 1, `100` across Parts 2–4) are dominated by off-topic/incidental broad-query matches (`0` `direct_asthma` retractions across Parts 2–4).
- **21 false positives (`not_a_notice`):** Includes *Boswellia serrata* suffix collisions (`errat(?:um|a)\b`), albumin-corrected anion gap, and clinical/physiological uses of `"correction"` / `"corrected"` in titles.

---

## 5. Quality Notes & Caveats

- **Verification audit adjustments applied before final merge:**
  - Part 1 `B250-P1-048` (`PMC7390508`) classified as `other_substantive_health_outcome_or_figure`. ECAT represents environmental exposure.
  - Part 1 `B250-P1-010` (`PMC5125982`, 4 `"assumption"` → `"consumption"` typos) and `B250-P1-028` (`PMC5602938`, BM4SIT funding acknowledgment omission) downgraded `substantive_erratum` → `minor_erratum` / `none_or_minor`.
  - Part 1 `B250-P1-002` linked to `PMID:35587925` (`10.1371/journal.pone.0268929`).
  - Generic display-item boilerplate replaced on `B250-P1-008`, `012`, `044`, `047`, `050` with XML-grounded descriptions (`050` retained at `yes_primary_or_secondary_outcome` for Asthma `ICD-9 493 / J45`).
  - All 22 initially flagged Part 1 `asthma_in_outcome_definition = yes_*` rows were re-audited against target title/abstract/notice body (excluding journal names and references), removing **9** false positives (`B250-P1-001`, `002`, `008`, `009`, `010`, `012`, `024`, `031`, `041`); the adult asthma review was separately classified as `not_applicable_review`. The remaining **16** `yes_*` rows across the merged dataset (`11` primary/secondary, `5` subgroup/covariate) were verified against target metadata or notice body.
- **Ordinary-explanation benchmark:** All **30** `minor_erratum` entries reflect routine typographical, wording, author/affiliation, reference, or funding-attribution corrections.

---

## 6. Reproducible Scripts

- [`scripts/screen_broad_0250.py`](scripts/screen_broad_0250.py) — repeatable shard screening & manifest CLI (`--broad-from 0250 --broad-to 0275`; next checkpoint `--broad-from 0300`)
- [`scripts/audit_broad_0250_p1.py`](scripts/audit_broad_0250_p1.py) (indices `0..51`)
- [`scripts/audit_broad_0250_p2.py`](scripts/audit_broad_0250_p2.py) (indices `52..103`)
- [`scripts/audit_broad_0250_p3.py`](scripts/audit_broad_0250_p3.py) (indices `104..155`)
- [`scripts/audit_broad_0250_p4.py`](scripts/audit_broad_0250_p4.py) (indices `156..207`)
- [`scripts/merge_and_verify_broad_0250.py`](scripts/merge_and_verify_broad_0250.py) — validates schema, exact `276/276` closure, `concise_summary <= 160` chars, and merges all deliverable tables
