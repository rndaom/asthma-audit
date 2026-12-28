# Correction-Trials Audit Notes — Shard 4 (`n = 29`)

**Access date:** 2026-12-28
**Input:** `research/clinical/correction-trials/candidates.csv` filtered to `shard_assignment == "4"` (`29` records: `25` `RCT_only`, `1` `CCT_only` [`CT-013`], `1` `MA_only`, `1` `SR_only`, `1` `SR+MA`; `0` OA=Y; `1` with PMCID `PMC2935914`; years `1987–2015`).
**Output:** [shard4_audit.csv](shard4_audit.csv) (`29` data rows, `18` columns, verified with Python `csv.reader`; SHA-256 `bd568e48bf5e737553f2309eee55172780ce1185c160b15089a1dbcc227496f5`).
**Scope:** Targeted public-source content verification of actual erratum/correction notices (PubMed E-utilities XML + `esearch`, CrossRef REST API, OpenAlex works API, NCBI PMC `efetch` XML for `PMC2935914`, and single-pass publisher URL checks stopping immediately on HTTP `403`/Cloudflare/paywall redirects). No bulk scans; no paywall bypass; no inferred erratum content.

## Summary Counts

| Dimension | Category | Count |
|---|---|---:|
| `material_category` | `multiple_material_issues` | 1 |
| `material_category` | `minor_author_affiliation_funding_or_typo` | 2 |
| `material_category` | `access_limited_content_unverified` | 19 |
| `material_category` | `erratum_not_located_publicly` | 7 |
| `clinical_impact_priority` | `moderate` | 1 |
| `clinical_impact_priority` | `non_material` | 2 |
| `clinical_impact_priority` | `unverified` | 26 |

## Evidenced Erratum Findings (`3 / 29`: `2` OpenAlex reconstructions, `1` title-only)

### 1. `CT-070` (`MED:16925692`) — `multiple_material_issues` (`moderate`)
- **Original:** Pohunek P, Kuna P, Jorup C, De Boeck KD. *Budesonide/formoterol improves lung function compared with budesonide alone in children with asthma.* *Pediatr Allergy Immunol.* 2006;17(6):458–465. `DOI:10.1111/j.1399-3038.2006.00425.x`.
- **Erratum:** *Pediatr Allergy Immunol.* 2006 Nov;17(7):551. `DOI:10.1111/j.1399-3038.2006.00482.x`.
- **Source retrieved:** 3,974-character OpenAlex `abstract_inverted_index` reconstruction retrieved on 2026-12-28 (**not clean verbatim publisher erratum text** — contains scraped Wiley Online Library site chrome header and footer strings: navigation/tools/share links, Terms of Use text, and citation links).
- **Content shown in the reconstruction:**
  1. **Table 2 reprinted** with 12-week clinical outcomes across `Budesonide (n=213)`, `Budesonide + formoterol (n=201)`, and `Budesonide/formoterol (n=216)`: morning/evening PEF (`216->235`, `216->250**`, `212->241**`; `224->240`, `225->253**`, `220->245**`), FEV1 (`1.68->1.76`, `1.71->1.84*`, `1.66->1.82**`), PAQLQ(S), asthma-symptom score, reliever use, symptom-free days, reliever-free days, and nighttime awakenings.
  2. **Safety/cortisol statement reprinted** (`p. 5, paragraph 6`): *"Of the 593 patients for whom an assessment of plasma cortisol was performed, 83% of the budesonide/formoterol group and 87% of both the budesonide and budesonide + formoterol groups had plasma cortisol levels >=150 nmol/l at the end of treatment."*
  3. **References corrected:** Refs 14 and 16 (`Griffith LE`), Ref 28 (`Rabe et al., Chest 2006;129:246–56`), and Ref 31 (`Balang et al., Pulm Pharmacol Ther 2006;19:139–47`).
- **Caveat:** Both the scraped Wiley site chrome and the omission of prior erroneous Table 2 values / prior cortisol wording mean **no numerical change is confirmed** and **neither discrepancy magnitude nor unchanged conclusions can be established from this reconstruction alone**. Notably, the erratum text itself misspells `"Pohunek"` as `"Pohnunek"`.

### 2. `CT-094` (`MED:19619101`) — `minor_author_affiliation_funding_or_typo` (`non_material`)
- **Original:** *Improving general practice consultations for older people with asthma: a cluster randomised control trial.* *Med J Aust.* 2009;191(2):113–117. `DOI:10.5694/j.1326-5377.2009.tb02708.x`.
- **Erratum:** *Med J Aust.* 2009 Sep 7;191(5):296. `DOI:10.5694/j.1326-5377.2009.tb02805.x`.
- **Source retrieved:** OpenAlex `abstract_inverted_index` reconstruction retrieved on 2026-12-28 (direct MJA DOI returned HTTP `403`).
- **Content shown:** Omission of funding details in Acknowledgements (`Australian Government Department of Health and Ageing` Asthma Targeted Intervention Grant + `Cooperative Research Centre for Asthma and Airways`). Online HTML and PDF updated 10 Aug 2009; no dosing, outcome, or safety text is listed as modified.

### 3. `CT-090` (`MED:19255389`) — `minor_author_affiliation_funding_or_typo` (`non_material`)
- **Original:** Fisher EB, Strunk RC, Highstein GR, et al. *A randomized controlled evaluation of the effect of community health workers on hospitalization for asthma: the Asthma Coach.* *Arch Pediatr Adolesc Med.* 2009;163(3):225–232. `DOI:10.1001/archpediatrics.2008.577`.
- **Erratum:** *Arch Pediatr Adolesc Med.* 2009 May;163(5):493. `DOI:10.1001/archpediatrics.2009.85`.
- **Source verified (title-only):** Publisher-deposited CrossRef and OpenAlex title: *"Errors in Correspondence and Additional Information in: A Randomized Controlled Evaluation of the Effect of Community Health Workers on Hospitalization for Asthma"* (full notice HTML returned HTTP `403`).
- **Caveat:** Classification rests strictly on the descriptive erratum title naming only Correspondence and Additional Information (no dosing, table, outcome, or safety section named). Because the full notice text was not read directly, we cannot guarantee that no other text or conclusions were affected.

## Access-Limited & Unlocated Records (`26 / 29`)

- **`access_limited_content_unverified` (`19`):**
  - `11` confirmed erratum DOIs blocked by HTTP `403` / Cloudflare on publisher hosts (`CT-020`, `CT-027` FACET NEJM, `CT-044` Silverman IV MgSO4, `CT-062`, `CT-066`, `CT-074` PACT, `CT-078` Bousquet/Kuna, `CT-082` GA2LEN selenium, `CT-099` Rabinovitch 3-page correction pp.959–961, `CT-105` Murphy, `CT-119` Lee IJTLD `10.5588/ijtld.14.0275-e`). Note that OpenAlex flagged `is_oa=true` on `CT-044`, `CT-062`, `CT-074`, `CT-078`, and `CT-082`, yet direct retrieval returned HTTP `403` on 2026-12-28.
  - `5` confirmed erratum DOIs returning HTTP `200` Elsevier `linkinghub` paywall redirect pages without abstract text (`CT-013`, `CT-030`, `CT-048`, `CT-052`, `CT-056`).
  - `1` confirmed PubMed erratum record (`CT-086`, `PMID:29165189`, `10.2500/108854112787226134`) with empty PubMed abstract and HTTP `403` publisher DOI.
  - `2` known journal hosts without resolved CrossRef erratum DOI returning HTTP `403` (`CT-104` `scielosp.org`; `CT-121` `jiaci.org`).
- **`erratum_not_located_publicly` (`7`):** `CT-006`, `CT-008`, `CT-015`, `CT-023`, `CT-036`, `CT-040`, `CT-117` (MAGNETIC). Neither PubMed nor CrossRef resolved a standalone erratum record; OpenAlex anonymous search returned HTTP `429` on 2026-12-28.
- **Metadata traps avoided:**
  - `CT-027` (`10.1056/nejm199801083380222`): OpenAlex returned an unrelated 48-char abstract (`"Naming the Shadows..."`), ignored.
  - `CT-015` (`Eur Respir J 1993;6(10):1578`): CrossRef hit `10.1183/09031936.93.06101577` is an unrelated transfer-factor letter sharing p.1578.
  - `CT-121` (`JIACI 2016;26(2):144`): PubMed page query matched `26(3):144` contrast media guideline (`PMID:27326981`), not the `26(2)` erratum.
  - `CT-099` (`PMC2935914`): Europe PMC returned HTTP `500`; NCBI `efetch` XML (`104 KB`) contains no embedded correction note. Its 3-page correction span (`pp. 959–961`, `10.1016/j.jaci.2010.09.009`), plus `CT-027` (FACET), `CT-044` (Silverman MgSO4), `CT-074` (PACT), `CT-078` (SMART), and `CT-117` (MAGNETIC), are the top library-follow-up priorities.

## Ordinary Explanations & Caveats

All Shard 4 items are pre-2016 clinical trials and reviews whose errata were rarely deposited with full abstracts in PubMed or CrossRef. Access limits reflect publisher paywalls and anti-bot HTTP `403` challenges, not missing or suppressed notices. No unverified search-engine snippets were promoted to verified dispositions.
