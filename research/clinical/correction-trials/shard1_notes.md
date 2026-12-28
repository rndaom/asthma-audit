# Correction Trials Audit — Shard 1 Notes

Access date for all checks: `2026-12-28`. Public sources only: NCBI PubMed/PMC E-utilities XML, CrossRef API, OpenAlex API, and open publisher pages. All 29 Shard 1 rows carry PubMed `CommentsCorrectionsList` `ErratumIn` citations (0/29 had linked `ErratumIn` PMIDs in PubMed metadata; 3/29 had CrossRef `updated-by` DOIs). Publication-type breakdown: `25` `RCT_only`, `1` `CCT_only` (`CT-063`), `2` `MA_only`, `1` `SR_only`.

## 1. Disposition Counts (`n = 29`)

### By `material_category`

- `access_limited_content_unverified`: **22**
- `conflict_of_interest_or_disclosure`: **1** (`CT-113`)
- `indexed_abstract_discrepancy_notice_unverified`: **1** (`CT-080`)
- `minor_author_affiliation_funding_or_typo`: **2** (`CT-037`, `CT-057`)
- `numerical_outcome_or_table_error`: **2** (`CT-045`, `CT-058`)
- `sample_size_or_arm_attribution`: **1** (`CT-100`)

### By `clinical_impact_priority`

- `low`: **2** (`CT-057`, `CT-113`)
- `moderate`: **3** (`CT-045`, `CT-058`, `CT-100`)
- `non_material`: **1** (`CT-037`)
- `unverified`: **23** (`22` access-limited + `CT-080`, whose published corrigendum returned HTTP 403)

### By `access_status`

- `access_limited_doi_resolved_erj_403_cloudflare`: **2**
- `access_limited_doi_resolved_host_403_cloudflare`: **4**
- `access_limited_doi_resolved_nejm_403_cloudflare`: **1**
- `access_limited_doi_resolved_redirect_to_homepage`: **1**
- `access_limited_doi_resolved_wiley_403_cloudflare`: **1**
- `access_limited_no_erratum_doi_erj_403_cloudflare`: **1**
- `access_limited_no_erratum_doi_host_403_cloudflare`: **6**
- `access_limited_no_erratum_doi_no_archive_page`: **1**
- `access_limited_no_erratum_doi_sd_403`: **1**
- `access_limited_no_erratum_doi_wiley_403_cloudflare`: **2**
- `access_limited_pubmed_no_abstract_erj_403_cloudflare`: **1**
- `access_limited_scanned_pdf_and_host_403`: **1**
- `full_text_verified_direct_http_200`: **2** (`CT-037`, `CT-100`)
- `openalex_abstract_reconstruction_http_200`: **1** (`CT-113`)
- `pubmed_corrected_tag_verified_erratum_page_unlocated`: **1** (`CT-057`)
- `pubmed_corrected_tag_verified_publisher_403`: **3** (`CT-045`, `CT-058`, `CT-080`)

CSV SHA-256: `0562a928c52e7869fc767e5e544e8d4c5da2d1cd9561c6c2a12308210dc044ac` (`18` columns x `29` data rows).

## 2. Evidenced Records (`n = 7`: `2` notice full texts, `1` OpenAlex reconstruction, `4` PubMed abstract markers)

### Material / Moderate Priority (`n = 3`)

1. **`CT-100` (`MED:20874458`, `PMC2993043`, Maspero et al. 2010; *J Asthma* 2011;48(1):114; `PMC3462503`, `10.3109/02770903.2010.550726`)** — `sample_size_or_arm_attribution` (`moderate`). Direct HTTP 200 openly available NCBI PMC XML (both original and corrigendum). **Results cortisol biomarker arm swap only** (*Results > Plasma Cortisol AUC 0–24 h*, *n* = 57 substudy — **NOT an adverse event and NOT in Discussion**): original text stated *"there were sustained statistically significant reductions in plasma cortisol AUC 0–24h in all treatment groups (p < .043) at weeks 26 and 52, with the exception of a nonsignificant reduction for FP/S 250/50 μg at week 52 (p = .076)."* The corrigendum swaps the nonsignificant week-52 arm from `FP/S 250/50 μg` (16.7% decrease) to **`MF/F 200/10 µg`** (2.2% decrease) and updates `p < .043` to **`p ≤ .043`**, matching Figure 2 and the accompanying percentage decreases (week 52: 2.2% MF/F 200/10, 16.7% FP/S 250/50, 29.6% MF/F 400/10, 32.2% FP/S 500/50). Discussion referred to `'three of the four treatment groups at week 52'` without repeating the swapped arm label.
2. **`CT-058` (`MED:16002955`, Blitz et al. 2005 SR/MA; *Chest* 2005;128(5):3779; `10.1378/chest.128.5.3779`)** — `numerical_outcome_or_table_error` (`moderate`). Direct HTTP 200 NCBI PubMed XML carries four `[corrected]` markers on the primary pooled pulmonary function and hospitalization sentence: *"There was a non-significant increase [corrected] in pulmonary function between patients whose treatments included nebulized MgSO(4) and those whose treatments [corrected] did not (SMD, 0.22; 95% CI, -0.02 to 0.47 [corrected] five studies); there was also a trend toward reduced [corrected] hospitalizations in patients whose treatments included nebulized MgSO(4) (RR, 0.67; 95% CI, 0.41 to 1.09; four studies)."* Full erratum page (`journal.chestnet.org`) returned HTTP 403 (Cloudflare); pre-correction text and whether conclusions changed remain unverified. Adjacent `CommentIn` `PMID 16840424` (no abstract) is titled *"There is no evidence to support the use of aerosolized magnesium for acute asthma."*
3. **`CT-045` (`MED:12475833`, Nayak et al. 2002; *Chest* 2003;123(6):2164; `10.1016/s0012-3692(16)34865-6`)** — `numerical_outcome_or_table_error` (`moderate`). Direct HTTP 200 NCBI PubMed XML carries a `[correction]` marker on an efficacy-direction phrase in Results: *"and increase [correction] in the percentage of days free from asthma symptoms (p < or = 0.05 for HFA-BDP, 160 micro g/d, vs placebo at weeks 11 to 12)."* Full erratum page (`journal.chestnet.org`) returned HTTP 403 (Cloudflare); pre-correction wording and whether conclusions changed remain unverified.

### Indexed Abstract Discrepancy — Notice Unverified (`n = 1`)

4. **`CT-080` (`MED:18387797`, Selroos 2008; *Respir Med* 2008;102(12):1845; `10.1016/j.rmed.2008.10.021`)** — `indexed_abstract_discrepancy_notice_unverified` (`unverified`). Direct HTTP 200 NCBI PubMed XML carries three `[corrected]` markers in Results: *"In patients with established symptoms, 800 mg/day [corrected] improved mPEF significantly more than 200 mg/day [corrected] The 200 mg/day [corrected] dose in the early treatment group improved mPEF significantly more than in the delayed treatment group."* Methods in the same indexed abstract states `100 or 400microg twice daily` (200 or 800 µg/day), so the indexed PubMed record contains a 1,000-fold unit discrepancy (`mg/day` vs `µg/day`). Because the published corrigendum (`resmedjournal.com`) returned HTTP 403 (Cloudflare) and remains unverified, **neither an actual dosing correction nor which specific field the erratum corrected is inferred**.

### Low / Transparency-Impact or Non-Material (`n = 3`)

5. **`CT-113` (`MED:23662595`, Clarke et al. 2014; *Child Care Health Dev* 2015;41(3):503; `10.1111/cch.12234`)** — `conflict_of_interest_or_disclosure` (`low`). Direct HTTP 200 OpenAlex `abstract_inverted_index` reconstruction (1,215 chars, `oa=True`; Wiley HTTP 403) provides the omitted Triple P intellectual-property/royalty and consultancy disclosure (University of Queensland, UniQuest Pty Ltd, Triple P International Pty Ltd, Matthew Sanders, Alina Morawska). **Material for transparency and governance even though reported methods, sample size, and clinical outcomes are not listed as changed** (classified `low` transparency-impact priority, NOT `non_material`).
6. **`CT-057` (`MED:15945502`, Carbone et al. 2005; *Eur Rev Med Pharmacol Sci* 2005;9(4):226)** — `minor_author_affiliation_funding_or_typo` (`low`). Direct HTTP 200 NCBI PubMed XML marks `'(c) mild non-allergic [corrected] asthma (19/70)'`. Open-access original PDF (`europeanreview.org/wp/wp-content/uploads/164.pdf`, HTTP 200) reads `'mild non-allergic asthma (19/70)'`. Separate p. 226 erratum notice was not indexed under `/topic/erratum` on `europeanreview.org`; pre-correction wording and any unflagged edits remain unverified.
7. **`CT-037` (`MED:10731173`, `PMC27319`, Stenius-Aarniala et al. 2000; *BMJ* 2000;320(7240):984; `PMC56373`)** — `minor_author_affiliation_funding_or_typo` (`non_material`). Direct HTTP 200 `bmj.com/content/320/7240/984.1` verbatim text: removes stray reference to error bars from Figure 1 caption (graphs correct; no error bars) and corrects Pertti Mustajoki's specialty to endocrinology (not pulmonary medicine).

## 3. Access-Limited Records (`n = 22`) and Unverified Search-Index Leads

All 22 remaining records are classified `access_limited_content_unverified` (`unverified`) due to HTTP 403/Cloudflare blocks, scanned PDF interstitials, empty OpenAlex abstracts, or inactive hosts as of `2026-12-28`. Eleven have confirmed standalone erratum DOIs (`CT-007`, `CT-009`, `CT-016`, `CT-024`, `CT-053`, `CT-083`, `CT-091`, `CT-095`, `CT-101`, `CT-107`, `CT-109`), and eleven have confirmed PubMed `ErratumIn` citations without resolved standalone DOIs (`CT-003`, `CT-021`, `CT-028`, `CT-031`, `CT-041`, `CT-049`, `CT-063`, `CT-067`, `CT-071`, `CT-075`, `CT-087`).

Notable manual follow-up priorities:
- **`CT-091`** (Haldar et al. 2009, *NEJM* 2011;364(6):588, `10.1056/nejmx110005`): landmark mepolizumab RCT; `PMC3992367` XML carries only a stub `related-article` pointer, NEJM HTTP 403 (Cloudflare).
- **`CT-041`** (Soler et al. 2001, *ERJ* 2001;18(4):739–740): landmark omalizumab RCT; two-page erratum, ERJ HTTP 403 (Cloudflare).
- **`CT-009`** (`PMC1661868`, `10.1136/bmj.300.6716.24-a`): scanned 225.5 KB BMJ 1990 PDF; PDF fetch returned HTML interstitial (`europepmc` and `bmj.com` HTTP 403).
- **`CT-016`** (`PMID 7489814`, `10.1183/09031936.95.08081435`): PubMed tags notice as `Comment; Comparative Study; Letter` (`CommentOn` `7744189`), no abstract; ERJ HTTP 403.

Unverified search-index leads (kept strictly out of verified counts; direct publisher fetches returned HTTP 403/Cloudflare on `2026-12-28`):
- **`CT-075`** (`Pediatr Allergy Immunol` 2007;18(3):272): Ovid snippet states *"In (1), the formula used to calculate peak flow variability (PFV) was stated incorrectly."* PubMed `17338790` confirms PFV is the study's reported primary positive outcome (`-17.4% [14.2]` vs `2.2% [22.5]`, `p = 0.034`).
- **`CT-101`** (`10.1183/09031936.50186510`, *ERJ* 2012;39(5):1280): CrossRef title confirms `: Figure 4`; ERS snippet notes `'Reported cold'` arrow in panels b and d aligned to `'Day 0'`.
- **`CT-071`** (*J Pediatr* 2007;150(5):565): `jpeds.com`/Ovid snippet notes p. 668 col. 2 statistical symbol typo `'X^2'` -> `'r^2'` for value `0.00928`.
- **`CT-087`** (*AJRCCM* 2009;179(4):330–331): OUP snippet notes p. 1 funding footnote spelling `'Molton'` -> `'Supported by the Moulton Trust'`.

## 4. Disambiguation Traps Excluded

- `CT-003`: excluded unrelated `PMID 2066854` (colchicine) and CrossRef `10.1126/science.119-c`.
- `CT-009`: excluded unrelated same-page `PMID 2105119` (lingual cellulitis).
- `CT-021`: excluded unrelated CrossRef `10.1017/s0003055400130382` (APSR).
- `CT-024`: excluded unrelated CrossRef `10.1016/s0987-7983(97)83802-9`.
- `CT-071`: excluded unrelated CrossRef `10.1159/000319802` (*Pediatric Neurosurgery*).
- `CT-075`: excluded journal-issue stub `10.1111/pai.0.0.issue-0`.
- `CT-087`: excluded unrelated same-page `PMID 19201932` (ex-preterm subjects) and CrossRef `10.1055/s-0029-1222447`.

## 5. Public Endpoint Access Summary (`2026-12-28`)

- `eutils.ncbi.nlm.nih.gov` (PubMed/PMC XML): HTTP 200 (authoritative source for `CT-100`, `CT-080`, `CT-058`, `CT-045`, `CT-057`, `CT-016`, `CT-009` metadata).
- `www.bmj.com/content/320/7240/984.1`: HTTP 200 (`CT-037`). `www.bmj.com/content/300/6716/24.2`: HTTP 403 Cloudflare (`CT-009`).
- `api.openalex.org`: single-DOI lookups HTTP 200 (`CT-113` full 1,215-char abstract); anonymous `search=` endpoint returned HTTP 429.
- `api.crossref.org`: intermittent HTTP 429; resolved 15/29 standalone erratum DOIs across Shard 1 (plus `CT-016` via PubMed `PMID 7489814`, for 16/29 total: 11 access-limited + 5 verified).
- `www.europeanreview.org`: HTTP 200 (`164.pdf` verified for `CT-057`).
- `www.futuremedicine.com`: HTTP 200 homepage redirect (`CT-109`). `www.mdedge.com/familymedicine/`: HTTP 200 landing shell (`CT-031`).
- Hosts returning HTTP 403 / Cloudflare / interstitial on `2026-12-28` (stopped immediately): `publications.ersnet.org`, `erj.ersjournals.com`, `www.nejm.org`, `academic.oup.com`, `journal.chestnet.org`, `www.jacionline.org`, `www.resmedjournal.com`, `www.annallergy.org`, `www.jpeds.com`, `www.clinicaltherapeutics.com`, `onlinelibrary.wiley.com`, `www.tandfonline.com`, `www.sciencedirect.com`, `europepmc.org` PDF render, and `pmc.ncbi.nlm.nih.gov` HTML/PDF challenge pages.
