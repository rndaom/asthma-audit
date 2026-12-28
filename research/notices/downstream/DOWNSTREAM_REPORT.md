# Downstream Post-Retraction Citation Audit Report

Check date: `2026-12-28`
Scope: **153** raw candidate non-seed records from `research/notices/master_notices_audit.csv` (excluding the 5 original baseline seeds already inventoried in `research/citations/inventory.csv`: `IDX-067`, `IDX-096`, `IDX-099`, `IDX-100`, `IDX-130`), partitioned into **135 actual retracted-article seeds**, **17 pure retraction-notice / replacement-notice seeds**, and **1 dual-tagged in-place French retraction record** (`EXT-045`, `PMID:31010753`, tagged both `Retraction Notice` and `Retracted Publication` in PubMed with empty `CommentsCorrections`, all 18 excluded from the primary confirmed set), **plus** all **24** previously unresolved citing records (`20` `reference_only` + `4` `index_only`) in `research/citations/inventory.csv`.
Master seeds table: [`downstream_master_seeds.csv`](downstream_master_seeds.csv) (153 rows, 26 columns including `cohort`, `seed_record_type`)
Master citations table: [`downstream_master_citations.csv`](downstream_master_citations.csv) (1,069 raw candidate link rows, 33 columns including `seed_record_type`, `is_self_notice`, `is_other_retraction_notice`, `is_explicit_exclusion_mention`, `effective_timing`, `is_primary_confirmed`, `citing_work_key`; 0 cross-cohort duplicates)
24-record resolution table: [`unresolved_24_resolution.csv`](unresolved_24_resolution.csv) (24 rows; narrative notes in [`unresolved_24_notes.md`](unresolved_24_notes.md))
Validation & merge script: [`scripts/verify_and_merge_downstream.py`](scripts/verify_and_merge_downstream.py)

---

## 1. Executive Summary & Corrected Primary Denominators

Raw candidate links must not be conflated with confirmed post-retraction citations of actual retracted articles. Starting from **1,069 raw candidate link rows** across **153 candidate seeds** (`1,047` distinct citing works), removing non-article notice/replacement seeds, exact self-notices, uncertain-timing links, and disputed bibliographic edges yields the **primary confirmed denominator**:

> **Primary timing-confirmed non-disputed candidate set:** **1,008 candidate links** (**989 distinct citing works**, deduplicated by normalized DOI, else PMID, else OpenAlex ID, else title) targeting **109 of 135 (80.7%) actual retracted-article seeds** (`26` had `0`), partitioned cleanly into:
> - **766 links in 752 works have reference or text evidence**, spanning 103 of the 135 original articles. The first pass grouped 206 as text checks and 560 as reference-only. The context review below found two more bibliography-only links. Three citing papers reference a retraction notice DOI for article content. Removing these three leaves 763 links in 749 works. Excluding other-paper retraction notices as citing documents as well leaves 761 in 747 works. These are sensitivity counts.
> - **Unverified timing-confirmed index candidates** (`index_only`, NOT counted as verified citations): **`242` edges / `237` distinct citing works**

*(A separate manual/scripted context-review layer covering all `201` primary `supporting_text` rows lives in [`supporting_text_context_review.csv`](supporting_text_context_review.csv); see §2.1 below.)*

| Filtering Stage | Link Edges | Distinct Citing Works | Seeds With ≥1 Link | Excluded at This Step |
| --- | ---: | ---: | ---: | --- |
| Raw candidate links (all 153 seeds) | 1,069 | 1,047 | 115 / 153 | — |
| To **actual retracted-article seeds** (135 seeds) | 1,059 | 1,040 | 112 / 135 | **10** links to 3 notice/replacement seeds (`EXT-045`: 2, `EXT-054`: 4, `EXT-057`: 4; 15 other notice seeds had 0 links) |
| Excluding **exact self-notices** | 1,051 | 1,032 | 110 / 135 | **8** self-notices (`PREC-0281`, `EXC-003`, `EXC-017`, `EXC-035`, `EXC-040`, `EXC-052`, `EXC-068`, `EXC-140`) |
| **Timing-confirmed** (`strict_post_year` + `same_year_post_notice`) | 1,010 | 991 | 109 / 135 | **41** uncertain-timing links (`33` `unknown_notice_date` from `EXT-051` + `8` `same_year_date_uncertain`) |
| **PRIMARY: Non-disputed, timing-confirmed, non-self, actual articles** | **1,008** | **989** | **109 / 135** | **2** `link_disputed` edges (`IDX-013-C011`, `IDX-105-C005`) |
| *Sensitivity: also excluding 5 other-paper retraction notices* | *1,003* | *986* | *109 / 135* | *5* other-paper retraction notices (`PREC-0089`, `0090`, `0119`, `0122`, `0128`) |

### Timing-screened candidates by cohort

| Cohort | Actual Retracted-Article Seeds | Seeds With ≥1 Candidate Link | Candidate Links | Distinct Citing Works | `quantitatively_pooled` | `supporting_text` | `critical_mention` | `methods_only` | `reference_only` | `index_only` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Clinical (`primary_asthma_clinical`) | 37 | 30 | 394 | 390 | **1** | 87 | 0 | 0 | 226 | 80 |
| Epi / Review (`primary_asthma_epi_or_review`) | 21 | 19 | 229 | 227 | 0 | 50 | 1 | 1 | 134 | 43 |
| Preclinical (`primary_asthma_preclinical`) | 48 | 43 | 302 | 295 | 0 | 40 | 1 | 0 | 155 | 106 |
| External non-index (actual articles only)* | 29 | 17 | 83 | 83 | 0 | 24 | 1 | 0 | 45 | 13 |
| **Timing-screened total** | **135** | **109** | **1,008** | **989** | **1** | **201** | **3** | **1** | **560** | **242** |

\*The 47 external rows comprise **29 actual retracted articles**, **17 pure retraction-notice / replacement-notice records** (`EXT-001`, `002`, `003`, `018`, `019`, `025`, `026`, `028`, `029`, `030`, `031`, `035`, `036`, `050`, `054`, `055`, `057`), and **1 dual-tagged in-place French retraction** (`EXT-045`, `PMID:31010753`, PubMed `Retraction Notice; Journal Article; Retracted Publication`).

### Initial classifications before reviewing citation contexts

| Initial classification | Links | Share of 1,008 candidates | Share of 206 initially assigned text checks |
| --- | ---: | ---: | ---: |
| `quantitatively_pooled` | **1** | 0.1% | **0.5%** |
| `supporting_text` (provisional, see context review) | **201** | 19.9% | **97.6%** |
| `critical_mention` | **3** | 0.3% | **1.5%** |
| `methods_only` | **1** | 0.1% | **0.5%** |
| *Subtotal for initial text classifications* | ***206*** | *20.4%* | *100.0%* |
| `reference_only` (paywalled / restricted body — acknowledgment **unascertainable**) | 560 | 55.6% | — |
| `index_only` *(unverified candidate — NOT a verified citation; acknowledgment **unascertainable**)* | 242 | 24.0% | — |

### 2.1 Separate Context-Review Layer for Primary `supporting_text` Rows (`n = 201`)

Because automated XML parsers defaulted non-critical full-text mentions to `supporting_text`, all **201** primary confirmed `supporting_text` rows were re-reviewed individually against cached PMC XMLs using a 6-label taxonomy (merged table: [`supporting_text_context_review.csv`](supporting_text_context_review.csv); all summaries non-verbatim and ≤127 characters; original heuristic labels preserved in `downstream_master_citations.csv`).

| Context-Review Label | Clinical (`n=87`) | Epi/Review (`n=50`) | Preclinical (`n=40`) | External (`n=24`) | Total (`n=201`) | % of 201 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `positive_affirmative_use` | 27 | 16 | 23 | 11 | **77** | 38.3% |
| `ambiguous_or_joint_unattributable` | 30 | 13 | 11 | 9 | **63** | 31.3% |
| `neutral_background_or_non_assertive` | 23 | 15 | 6 | 1 | **45** | 22.4% |
| `explicit_exclusion_or_methods` | 7 | 6 | 0 | 1 | **14** | 7.0% |
| `citation_not_located_or_bib_only` | 0 | 0 | 0 | 2 | **2** | 1.0% |
| `critical_or_retraction_noted` | 0 | 0 | 0 | 0 | **0** | 0.0% |

SR/MA subset inside the 201 reviewed rows (`n=17` edges, `16` distinct DOIs): `positive_affirmative_use` = **8**, `ambiguous_or_joint_unattributable` = **5**, `explicit_exclusion_or_methods` = **2**, `neutral_background_or_non_assertive` = **2**. Key findings surfaced by this layer:
- **`IDX-140-C088` (`PMC4155393`, clinical):** Uses the retracted Erin 2006 infliximab trial for a clinical trial **sample-size calculation**.
- **`PREC-0234` (`PMC10921897`), `PREC-0238` (`PMC10052637`), `PREC-0241` (`PMC9204041`, preclinical):** Cite the **2016 retraction notice DOI (`10.1172/jci87742`)** directly as affirmative scientific support without disclosing the retraction.
- **`EPI-C0160`–`EPI-C0164` (`epi_review`):** Five additional methods/questionnaire uses of the retracted PCAQ instrument (`IDX-147`, Sherman Smith ORI `66 FR 54999`).
- **`EXC-031` (`PMC6867319`, external):** Cites two retracted ORI-linked Potts-Kant papers together without disclosing either retraction.

**What can be counted.** Of the 206 initial text classifications, two have a reference but no attributable text. The remaining 204 links span 201 works. Three links were classified as explicitly critical. This search cannot establish that every other citing paper failed to mention retraction. Of 77 links with affirmative context, three cite the notice DOI. A 74-link subset excludes these three. This classification describes what a paper said, without judging whether its conclusions depend on that statement.
**Systematic reviews / meta-analyses / position papers (primary confirmed `n = 38` review-citation edges, `37` distinct citing review works; raw `42` edges):** `quantitatively_pooled` = **1**, `supporting_text` = **17** (16 affirmative + 1 explicit exclusion `IDX-112-C010`; note `10.7759/cureus.71052` / `PMC11541161` accounts for **2** edges across `IDX-145` and `IDX-148`, so distinct citing review works = **37**), `critical_mention` = **1**, `reference_only` = **14**, `index_only` = **5**.
**Same-year / same-month timing audit (`effective_timing` across 1,069 raw candidate links):** Of `146` rows initially tagged `same_year_post_notice`, **143** are strictly confirmed after the notice date (`strict_post_year` = **882**, total timing-confirmed raw = **1,025**), while **3** self-notice rows are reclassified `same_month_date_uncertain` (`EXC-003`: `2017-12` vs `2017-12-01`; `EXC-017`: `2016-04-01` vs `2016-04-01`; `EXC-035`: `2016-03-01` vs `2016-03-01`), joining `33` `unknown_notice_date` (`EXT-051`) and `8` `same_year_date_uncertain` (`44` total uncertain-timing raw rows; zero impact on the `1,008` primary confirmed set because those 3 were already excluded as exact self-notices).
**Overlap with 5-seed baseline (`research/citations/inventory.csv`):** Three `IDX-112` citing works overlap with earlier 5-seed baseline rows (`IDX-112-C008` = `H4`, `10.1002/14651858.cd010391.pub2`, Cochrane `retraction_recognized`; `IDX-112-C035` = `H6`, `10.29262/ram.v65i1.306`, newly resolved `supporting_text`; `IDX-112-C055` = `H8`, `10.14238/sp16.6.2015.416-20`, `supporting_text`). Do not double-count these 3 citing works when aggregating across phases.

---

## 2. Classification Definitions & Key Distinctions

- **`supporting_text`** is a first-pass text match. For the 201 included links use the separate [context review](supporting_text_context_review.csv) to distinguish specific support, grouped citations, neutral descriptions, methods and exclusions.
- **`supporting_text` (`n=201` confirmed; `206` raw):** Public full text uses the retracted paper affirmatively to support a scientific, clinical, or narrative claim (including unpooled Table 1 inclusions) without mentioning retraction.
- **`methods_only` (`n=1` confirmed):** Retracted paper cited solely to adopt a questionnaire, assay, or methodological protocol without reporting its retraction.
- **`critical_mention` (`n=3` confirmed; `5` raw):** Explicitly acknowledges retraction, compromised validity, or bias correction (`EPI-C0166`, `PREC-0206`, `EXC-119`). Of the other 2 raw rows, `EXC-040` is excluded as `EXT-032`'s own Hindawi retraction notice (`IDX-172`), and `EXC-115` cites the 2021 replacement notice (`EXT-057`) rather than the retracted 2019 article.
- **`reference_only` (`n=560` confirmed; `576` raw):** Exact seed DOI/citation verified in the citing article's Crossref or PMC reference list, but body-text context could not be retrieved due to paywalls or restricted PMC stubs. Does **not** establish affirmative citation or non-acknowledgment (unascertainable).
- **`index_only` (`n=242` confirmed; `278` raw):** Reported as a citing edge by a bibliographic index (OpenAlex, Semantic Scholar, OpenCitations, or PubMed `elink`), without open full text or Crossref reference-array confirmation.
- **`link_disputed` (`n=2` raw, excluded from primary confirmed):** Seed DOI/PMID/author+year absent from the citing article's full PMC reference list despite an upstream index citation edge (`IDX-013-C011` `PMC12525747`, `IDX-105-C005` `PMC10626048`).

---

## 3. Highest-Impact Verified Findings

### 3.1 Quantitative Pooling Post-Retraction (`n=1`)
- **`IDX-102-C007` (`PMC11999425`, *Medicine* 2025-04-11, `10.1097/md.0000000000041918`):** Retracted seed `IDX-102` (Guven et al. 2014, *Asian Pac J Allergy Immunol* 32:153–9, `10.12932/AP0360.32.2.2013`, **retracted `2015-12-29`**) is quantitatively pooled **9.3 years post-retraction** as 1 of 12 prevalence studies in a meta-analysis of obstructive sleep apnea (OSA) in asthma (Table 1, ref `R22 [22]`, Turkey, `n=47`, OSA prevalence **74.5%**; pooled estimate printed in text *"35.25 [19.92, 50.57] %"*). Zero mentions of retraction appear in the full text. *Table 1 vs. prose discrepancy:* Although the *Medicine* 2025 text states *"varies from 0.75 to 74.5%"*, its own Table 1 lists **Dixit 2020 (`[29]`, India, `n=53`) at `84.21%`** as the largest prevalence estimate (Guven `74.5%` is second-highest; minimum is Tsou 2021 `[31]` at `0.75%`). *Equal-weight arithmetic sensitivity check (NOT random-effects re-pooling):* the 12-study Table 1 equal-weight arithmetic mean is **`35.2467%`** (matching the printed `35.25%`); dropping Guven (`n=11`) yields **`31.6782%`**. *Editors' validity caveat:* The *Asian Pac J Allergy Immunol* retraction notice (`2015-12-29`, `PMID:26708400`) retracted `IDX-102` because the analysis inadvertently included one patient who had not provided informed consent, while **explicitly stating verbatim: `"this error does not affect the validity of the study."`** This finding therefore documents an **ethics/retraction-tracking failure** (pooling a retracted study 9.3 years after notice without disclosure), **not** distortion by fabricated data.

### 3.2 Systematic Reviews / Guidelines / Protocol Use Without Pooling
- **`EPI-C0006` (`PMC13381332`, *Int J Chron Obstruct Pulmon Dis* 2026-07-01, `10.2147/copd.s582740`):** Includes retracted `IDX-015` (Dirisanala et al. 2023, retracted `2026-05-27`) in Table 1 (`n=178,300`, 2015–2018 NHANES, rated "Fair") without mentioning retraction. Classified `supporting_text` (not pooled) because the review states *"Meta-analysis was not conducted due to substantial heterogeneity across studies."* Ordinary timing explanation: the review's search cutoff (`2025-10-07`) preceded the `2026-05-27` retraction.
- **`PREC-0228` (`PMC9714269`, *Front Pediatr* 2022, `10.3389/fped.2022.1000532`) & `PREC-0231` / `EPI-C0196` (`PMC11541161`, *Cureus* 2024-10, `10.7759/cureus.71052`):** Positive `supporting_text` citations in systematic reviews/meta-analyses with no retraction disclosure. Notably, the single *Cureus* 2024 systematic review (`PMC11541161`) cites **two** separate retracted asthma papers (`IDX-145` Hollingsworth 2008 ORI-linked AND `IDX-148` *Eur J Pharmacol* 2006) positively without mentioning either retraction.
- **`EPI-C0165` (`PMC8710219`, 2021-02, `methods_only`):** Cross-sectional study of 221 patients administered the Perceived Control of Asthma Questionnaire (PCAQ) from `IDX-147` (Katz et al. *AJRCCM* 1997, Sherman Smith ORI `66 FR 54999`, retracted `2000-09-16`) without disclosing retraction.
- **`IDX-105-C006` (`PMC8066118`, *Diagnostics* 2021) & `IDX-112-C031` (`PMC8223044`, *Caspian J Intern Med* 2021):** Verified as narrative `supporting_text` (not pooled).
- **`IDX-112-C010` (`PMC4556859`, *Biomed Res Int* 2015) — explicit non-inclusion / exclusion mention (`is_explicit_exclusion_mention=true`):** Explicitly **excluded** `IDX-112` from quantitative meta-analysis pooling due to co-supplementation (*"not logical in this case either. Thus, we excluded..."*), not retraction. Separated from the 200 unqualified affirmative `supporting_text` rows; scanning all 206 raw `supporting_text` rows confirmed `IDX-112-C010` is the sole explicit exclusion context.
- **`EXC-122` (*Allergy*, `10.1111/all.70091`, EAACI Position Paper):** *"Antibiotics for Acute Wheezing and Asthma Exacerbations: An EAACI Position Paper"* cites the **retracted 2019 Stefan et al. DOI** (`10.1001/jamainternmed.2018.5394`) in its reference list (paywalled full text; held as `reference_only`).

### 3.3 Retraction-and-Replacement Lag (Stefan et al. *JAMA Intern Med*)
- **`EXT-058` (retracted 2019 original, `10.1001/jamainternmed.2018.5394`)** accumulated **24 post-notice citations** after `2021-01-19` (**8 `supporting_text`**, 1 `critical_mention`, 13 `reference_only`, 2 `index_only`; including 5 SR/MA or position-paper citations) versus only **4 post-notice citations** to **`EXT-057` (2021 replacement notice, `10.1001/jamainternmed.2020.7599`)** — a **6:1 lag** directing readers to the superseded DOI.

### 3.4 U.S. ORI-Linked Airway & Asthma Literature Propagation
- **Duke / Erin N. Potts Kant (`84 FR 60097`):** `IDX-145` (*JCI* 2008) has **89** post-retraction citations (34 `supporting_text`, 1 `critical_mention`), `IDX-118` (*AJRCCM* 2012) has **24** (4 `supporting_text`, 18 `reference_only`), `IDX-142` (*AJRCMB* 2012) has **21**, and the **external non-index ORI airway papers (`EXT-004`–`EXT-011`)** add **36** post-retraction citations (**14 `supporting_text`**, **0 `critical_mention`**).
- **UCSF / Sherman Smith (`66 FR 54999`):** `IDX-146` (*AJRCCM* 1998) has **59** post-retraction citations (6 `supporting_text`, 41 `reference_only`) and `IDX-147` (*AJRCCM* 1997) has **41** (6 `supporting_text`, 1 `methods_only`, 1 `critical_mention`).

### 3.5 Verified `critical_mention` Cases (`n=3` confirmed; `5` raw)
1. **`EPI-C0166` (`PMC12433639`, *Patient Prefer Adherence* 2025 — primary confirmed):** Notes PCAQ (`IDX-147`) *"later had its validity potentially compromised and was retracted by its authors."*
2. **`PREC-0206` (`PMC5823746`, *Clin Pediatr* 2018 — primary confirmed):** Notes `IDX-145` *"has since been retracted due to issues with the airway hyperresponsiveness data, though other data were not affected."*
3. **`EXC-119` (`PMC13824618`, 2026 — primary confirmed):** Cites Stefan et al. (`EXT-058`) explicitly as a methodological cautionary example of bias-driven retraction.
4. *Excluded from primary confirmed — `EXC-115` (`PMC9627261`, 2022):* Cites the 2021 Stefan et al. **replacement notice** (`EXT-057`, non-article seed) explicitly regarding immortal time bias and retraction-and-replacement.
5. *Excluded from primary confirmed — `EXC-040` (`PMC10631906`, `IDX-172`):* Exact self-notice — Hindawi's own retraction notice (`10.1155/2023/9806582`) for `EXT-032` (`10.1155/2022/5800155`) indexed as a citing edge.

### 3.6 Top 10 Actual Retracted-Article Seeds by Raw Post-Retraction Link Volume

*(Raw candidate counts shown; note `EXT-051` carries `unknown_notice_date` for all 33 links and is excluded from the primary timing-confirmed set of 1,008 edges. See `is_primary_confirmed` in `downstream_master_citations.csv`.)*

| Seed ID | Cohort | Journal (Year) | Post-Retraction Citations | All-Time Total | `qp` | `st` | `cm` | `mo` | `ref` | `idx` |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `IDX-140` | Clinical | *AJRCCM* (2006) | 119 | 280 | 0 | 22 | 0 | 0 | 85 | 12 |
| `IDX-145` | Preclinical | *J Clin Invest* (2008) | 89 | 425 | 0 | 34 | 1 | 0 | 10 | 44 |
| `IDX-112` | Clinical | *Acta Paediatrica* (2009) | 60 | 88 | 0 | 16 | 0 | 0 | 28 | 16 |
| `IDX-146` | Epi/Review | *AJRCCM* (1998) | 59 | 102 | 0 | 6 | 0 | 0 | 41 | 12 |
| `IDX-147` | Epi/Review | *AJRCCM* (1997) | 41 | 59 | 0 | 6 | 1 | 1 | 26 | 7 |
| `IDX-148` | Epi/Review | *Eur J Pharmacol* (2006) | 34 | 132 | 0 | 6 | 0 | 0 | 25 | 3 |
| `EXT-051` | External | *Int J Signal Process Syst* (2014) | 33 | 36 | 0 | 2 | 0 | 0 | 5 | 26 |
| `IDX-019` | Clinical | *J Healthc Eng* (2021) | 29 | 45 | 0 | 0 | 0 | 0 | 16 | 13 |
| `IDX-087` | Epi/Review | *Pediatrics* (2017) | 26 | 29 | 0 | 6 | 0 | 0 | 13 | 7 |
| `IDX-118` | Clinical | *AJRCCM* (2012) | 24 | 87 | 0 | 4 | 0 | 0 | 18 | 2 |

Eighteen distinct citing works referenced **≥2** retracted asthma seeds (led by 3-seed citers `10.22074/cellj.2022.8067` and `10.2174/2211536611666220428134324`, plus `PMC3608646` citing both Erin papers `IDX-128` and `IDX-140` as `supporting_text`, and `PMC11541161` citing `IDX-145` and `IDX-148`). Note that `10.1002/j.1875-9114.2012.01100.x` (*"Retracted Publications in the Drug Literature"*) and `10.18632/oncotarget.28841` (a retraction notice) represent ordinary meta-science/editorial edges.

### 3.7 Complete Audit of `Retract*` / `Notice of Retraction` Citing Titles (`n=15`) & Non-Article Seeds (`n=18`)

- **Citing rows whose title begins with `Retract*` or `Notice of Retraction` (`n=15`):**
  - **8 exact self-notices** (excluded from `is_primary_confirmed`): `PREC-0281` (`10.1165/rcmb.691retraction` → `IDX-149`), `EXC-003` (`10.1016/j.freeradbiomed.2017.06.007` → `EXT-005`), `EXC-017` (`10.1289/ehp.1003339ret` → `EXT-007`), `EXC-035` (`10.1164/rccm.1934retraction` → `EXT-010`), `EXC-040` (`10.1155/2023/9806582` = `IDX-172` → `EXT-032`), `EXC-052` (`10.1155/2023/9864582` → `EXT-034`), `EXC-068` (`10.5812/jjcdc.122443` → `EXT-044`), `EXC-140` (`10.1001/jamainternmed.2020.7599` → `EXT-058`).
  - **5 other-paper retraction notices** (kept in primary confirmed, excluded in `n=1,003` sensitivity): `PREC-0089` (`10.18632/oncotarget.28689`), `PREC-0090` / `PREC-0119` / `PREC-0122` (`10.18632/oncotarget.28841`), `PREC-0128` (`10.1007/s11010-023-04911-z`).
  - **2 meta-science article links** (ordinary scholarly work discussing retracted drug literature, NOT notices or retracted papers): `IDX-140-C116` and `EPI-C0081` (`10.1002/j.1875-9114.2012.01100.x`, *"Retracted Publications in the Drug Literature"*).
  - **0** confirmed citing papers were subsequently retracted with a `RETRACTED:` title prefix.
- **18 external seeds excluded from the `135` actual retracted-article seeds (`17` pure notices/replacements + `1` dual-tagged `EXT-045`):** `EXT-001` (`10.1038/s41390-019-0529-y`), `EXT-002` (`10.1016/j.freeradbiomed.2017.06.007`), `EXT-003` (`10.1289/ehp.1003339ret`), `EXT-018` (`10.1620/tjem.2026.j111`), `EXT-019` (`10.54308/tjfp.2026.1076`), `EXT-025` (`10.1080/20479700.2024.2338012`), `EXT-026` (`10.1007/s10876-024-02550-y`), `EXT-028` (`10.1007/s12652-022-04121-3`), `EXT-029` (`10.1155/2023/9807538`), `EXT-030` (`10.1155/2023/9864582`), `EXT-031` (`10.1080/24701556.2024.2307251`), `EXT-035` (`10.5937/mgiszm2285007u`), `EXT-036` (`10.5812/jjcdc.122443`), `EXT-045` (`10.1016/j.rmr.2019.02.004`, `PMID:31010753`, dual-tagged `Retraction Notice; Journal Article; Retracted Publication`, 2 links), `EXT-050` (`10.1016/j.ejcdt.2014.11.003`), `EXT-054` (`10.1183/09031936.00029109`, 4 links), `EXT-055` (`10.1016/j.jaci.2010.12.1089`), `EXT-057` (`10.1001/jamainternmed.2020.7599`, replacement notice, 4 links).

---

## 4. Resolution of the 24 Previously Unresolved `inventory.csv` Records

All 24 unresolved baseline records (`20` `reference_only` + `4` `index_only`) in `research/citations/inventory.csv` were probed across OpenAlex, Unpaywall, Semantic Scholar, PMC E-utilities, institutional repositories, and publisher OA pages (full table: [`unresolved_24_resolution.csv`](unresolved_24_resolution.csv); notes: [`unresolved_24_notes.md`](unresolved_24_notes.md)).

| Prior Status | New Status | Count | IDs & Access Summary |
| --- | --- | ---: | --- |
| `index_only` | `supporting_text` | **1** | **`Z16`** — PUCRS 2016 PhD thesis PDF (191 pp., `tede2.pucrs.br`); cites retracted Zhou et al. (*PNAS* 2011) 3× positively in body (pp. 27, 50, 92) and 2× in bibliographies with no mention of retraction. |
| `reference_only` | `supporting_text` | **1** | **`H6`** — *Rev Alerg Mex* 2018 PDF (SciELO Mexico); cites retracted Hemilä et al. (*Clin Transl Allergy* 2011) as ref 75 in summary evidence table (PDF p. 12 / journal p. 72; `200 mg/día`, 60 children, Tanta, Egypt) with no mention of retraction. |
| `reference_only` | `reference_only` | **19** | 17 confirmed closed-access across OpenAlex/Unpaywall/S2 + 2 blocked OA (`Z9` SAGE PDF `HTTP 403`; `Z12` `PMC6533884` front-only XML + RSC PDF `HTTP 403`). |
| `index_only` | `index_only` | **3** | `L11` (Authorea PDF `HTTP 403`), `Z15` (UFRGS LUME `HTTP 502` / unreachable), `Z18` (UNMC DigitalCommons landing `HTTP 200`, PDF `HTTP 403`). |

---

## 5. Ordinary-Explanation Benchmarks & Access Limits

- **Timing lag before retraction:** Pre-retraction search cutoffs explain inclusions such as `EPI-C0006` (`PMC13381332`, search cutoff `2025-10-07` vs retraction `2026-05-27`). Same-year citations (`n=146`) often reflect manuscript acceptance or typesetting prior to retraction notice indexing.
- **Database citation-edge noise:** Two `link_disputed` edges (`IDX-013-C011`, `IDX-105-C005`) and eight exact self-notices (`PREC-0281`, `EXC-003`, `EXC-017`, `EXC-035`, `EXC-040` / `IDX-172`, `EXC-052`, `EXC-068`, `EXC-140`) illustrate why bibliographic citation counts overstate uncritical scientific reuse unless verified in full text and separated from notice links.
- **OpenAlex anonymous daily quota (`2026-12-28`):** OpenAlex returned `HTTP 429` (`Retry-After: 80341`) partway through discovery (affecting 8 clinical, 8 epi/review, 10 preclinical, and all 47 external seeds). Audits failed fast to the public union of **OpenCitations v2**, **PubMed `elink` (`pubmed_pubmed_citedin`)**, and **Semantic Scholar** (note `IDX-039` and `IDX-144` also hit S2 `HTTP 429` and rely on PubMed `elink` only). Exact fallback endpoints are logged per row in `query_url` and `caveats_or_limits`.
- **Paywall / non-PMC limitation:** 79.6% of primary confirmed edges (`560` `reference_only` + `242` `index_only` = `802 / 1,008`; raw `854 / 1,069` = 79.9%) lacked open full text in PMC or public repositories. No paywalls or anti-bot gates were bypassed; exact HTTP status codes and repository checks are logged in `access_methods_tried` and `access_limit_detail`.
- **Minor upstream metadata note:** Baseline seed `IDX-067` (`10.1042/bsr20190397`, excluded from Phase 2 as part of the original 5 seeds) carries `notice_date` `2023-06-05` in `research/citations/inventory.csv` vs `2023-06-28` in `research/notices/master_notices_audit.csv`.

---

## 6. Reproducible Scripts

- [`scripts/verify_and_merge_downstream.py`](scripts/verify_and_merge_downstream.py) — schema, seed-coverage, count-reconciliation, and merge validator (`downstream_master_seeds.csv`, `downstream_master_citations.csv`)
- [`scripts/audit_downstream_clinical.py`](scripts/audit_downstream_clinical.py) — 37 clinical seeds (`downstream_clinical_seeds.csv`, `downstream_clinical_citations.csv`)
- [`scripts/audit_downstream_epi_review.py`](scripts/audit_downstream_epi_review.py) — 21 epi/review seeds (`downstream_epi_review_seeds.csv`, `downstream_epi_review_citations.csv`)
- [`scripts/audit_downstream_preclinical.py`](scripts/audit_downstream_preclinical.py) — 48 preclinical seeds (`downstream_preclinical_seeds.csv`, `downstream_preclinical_citations.csv`)
- [`scripts/audit_downstream_external.py`](scripts/audit_downstream_external.py) — 47 external seeds (`downstream_external_seeds.csv`, `downstream_external_citations.csv`)
- [`scripts/resolve_24_unresolved.py`](scripts/resolve_24_unresolved.py) — 24 unresolved inventory records (`unresolved_24_resolution.csv`, `unresolved_24_notes.md`)
