# External Sources Expansion & Deduplication Report

Check date: `2026-12-28`<br>
Baseline index: `data/asthma-index.csv` (645 rows; 632 unique normalized DOIs; 1,197 unique PMIDs across `Record` and `Related records as indexed`)<br>
Script: [`scripts/audit_external_sources.py`](scripts/audit_external_sources.py)<br>
Output table: [`external_additions.csv`](external_additions.csv) (102 deduplicated non-index candidate rows, 26 columns)

## 1. Sources Queried and Counts (Screened vs. Deduplicated vs. Added)

| Source | Exact Query / Endpoint | Returned | Already in Index | Non-Index Candidates | Notes |
| --- | --- | ---: | ---: | ---: | --- |
| PubMed E-utilities | `asthma[Title/Abstract] AND "Retracted Publication"[Publication Type]` | 149 | 147 (PMID) | 2 | `PMID:30212709` (Biomed Pharmacother, genuine) and `PMID:32969470` (Gerontologist COVID-19, incidental) |
| PubMed E-utilities | `asthma[Title/Abstract] AND "Expression of Concern"[Publication Type]` | 5 | 5 (PMID) | 0 | Fully covered by baseline index |
| PubMed E-utilities | `asthma[Title/Abstract] AND "Corrected and Republished Article"[Publication Type]` | 5 | 0 (PMID) | 5 | 3 direct asthma republications, 1 JAMA/Medical Letter synopsis republication (`PMID:29634828`), 1 incidental (`PMID:8924321`) |
| PubMed E-utilities | `(retraction[Title] OR retracted[Title] OR "expression of concern"[Title]) AND asthma[Title]` | 65 | 56 (PMID) | 9 | 3 genuine notices (`PMID:20562121`, `33464281`, `42844169`) + 6 clot/bronchial/lung retraction homonym false positives |
| **PubMed union (4 queries)** | — | **218** | **202** | **16** | Full XML fetched via `efetch db=pubmed` |
| OpenAlex API | `https://api.openalex.org/works?filter=is_retracted:true,title_and_abstract.search:asthma&per-page=200` | 200 | 144 (140 DOI, 4 PMID) | 56 | Includes 9 superseded/withdrawn Cochrane reviews and several incidental non-asthma retractions |
| Crossref API (retraction) | `https://api.crossref.org/works?filter=update-type:retraction&query.title=asthma&rows=200` | 81 | 55 (47 DOI, 8 target DOI) | 26 | Includes 2 Cochrane updates, 4 *Thorax* withdrawn abstracts, 1 `Erratum to` withdrawal notice, and non-PubMed journals |
| Crossref API (EoC, hyphen) | `https://api.crossref.org/works?filter=update-type:expression-of-concern&query.title=asthma&rows=200` | 0 | 0 | 0 | Crossref uses underscore in `expression_of_concern` |
| Crossref API (EoC, underscore) | `https://api.crossref.org/works?filter=update-type:expression_of_concern&query.title=asthma&rows=100` | 4 | 4 | 0 | All 4 already present in baseline index |
| U.S. Federal Register / HHS ORI | `https://www.federalregister.gov/api/v1/documents/2019-24291.json` (`84 FR 60097`) & `66 FR 54999` (`01-27365.htm`) | 2 | 0 | 2 | Formal federal misconduct findings affecting asthma/airway literature |
| PubMed (ORI `84 FR 60097` / Potts-Kant) | `(Potts-Kant[Author] OR "Potts EN"[Author])` | 52 | 8 flagged in index | 13 flagged non-index | 11 explicitly linked to `84 FR 60097` + 2 author-linked pulmonary fibrosis records (`PMID:22815821`, `27158821`) |
| Retraction Watch GitLab CSV | `https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv` | Not downloaded | — | — | `HTTP 200`, `content-length: 69,224,835` bytes (~69 MB); skipped to avoid heavy download |

Note: Deduplication across PubMed, OpenAlex, Crossref, and ORI-linked PubMed records is performed by normalized DOI (with PMID fallback when DOI is absent), producing **102 unique rows** in `external_additions.csv`.

## 2. Disposition Breakdown (`external_additions.csv`)

| Disposition | Count | Interpretation |
| --- | ---: | --- |
| `external_verified_retraction` | 39 | Retracted publications or retraction notices absent from `data/asthma-index.csv` (includes `10.1155/2022/5800155` target of orphan index row 172, `10.1111/ijcp.14077` confirmed retracted via Crossref `10.1155/ijcp/9893825`, 2 Potts-Kant pulmonary fibrosis records outside `84 FR 60097`, plus `PMID:30212709`, `20562121`, `42844169`, `31010753`, `10.1016/j.jaci.2008.12.643`/`2010.12.1089`, and non-PubMed journals) |
| `external_regulatory_ori_linked_retraction` | 11 | Retracted pulmonary/airway papers or retraction notices explicitly linked to Erin N. Potts-Kant (`84 FR 60097`) and missed by Europe PMC `asthma` search |
| `external_verified_withdrawal` | 13 | Withdrawn articles-in-press and *Thorax* BTS withdrawn conference abstracts |
| `external_verified_corrected_republished` | 3 | Historical PubMed `Corrected and Republished Article` entries (`PMID:10464829`, `2131236`, `7629007`) |
| `external_regulatory_ori_notice` | 2 | Primary Federal Register ORI findings (`84 FR 60097`, `66 FR 54999` / FR Doc `01-27365`) |
| `external_verified_retraction_and_replacement` | 2 | *JAMA Internal Medicine* Stefan et al. original (`10.1001/jamainternmed.2018.5394`) and replacement notice (`10.1001/jamainternmed.2020.7599`, `PMID:33464281`) |
| `external_verified_republication_not_error` | 1 | Routine *JAMA* / *Medical Letter* synopsis republication (`PMID:29634828`) |
| `false_positive_non_asthma_or_incidental` | 13 | Incidental mention of asthma in non-asthma retractions/republications (includes Springer chapter `10.1007/978-3-031-28780-0_28`, 0 abstract) |
| `false_positive_openalex_cochrane_superseded` | 11 | Superseded/withdrawn Cochrane reviews flagged `is_retracted:true` in OpenAlex or `update-type:retraction` in Crossref |
| `false_positive_pubmed_clot_or_lung_retraction` | 6 | Physiological homonyms: platelet "clot retraction", lung "coefficient of retraction", or "retraction of bronchi" |
| `false_positive_erratum_not_retraction` | 1 | Crossref `10.1016/j.yrmex.2019.100012` titled `Erratum to` a withdrawn article |
| **Total** | **102** | **70 genuine external additions/notices (including 13 explicit ORI records)**, **1 routine republication**, and **31 false positives** |

## 3. High-Value Genuine Additions Missed by `data/asthma-index.csv`

### Clinical & Major Respiratory Journals
- **JAMA Internal Medicine (Retraction and Replacement):** Stefan et al., *"Association of antibiotic treatment with outcomes in patients hospitalized for an asthma exacerbation..."*, original `10.1001/jamainternmed.2018.5394` (`PMID:30688986`) and replacement notice `10.1001/jamainternmed.2020.7599` (`PMID:33464281`). Resolved via JAMA's retraction-and-replacement mechanism (ordinary analytic/data error, not misconduct).
- **European Respiratory Journal:** Firoozi et al., retraction notice `10.1183/09031936.00029109` (`PMID:20562121`, 2011) for *"Impact of maternal asthma on perinatal outcomes."*
- **Journal of Allergy and Clinical Immunology (JACI):** Retracted abstract `10.1016/j.jaci.2008.12.643` + retraction notice `10.1016/j.jaci.2010.12.1089`, and withdrawn article-in-press `10.1016/j.jaci.2007.03.052` (`PMID:17531306`).
- **Biomedicine & Pharmacotherapy:** `10.1016/j.biopha.2018.09.030` (`PMID:30212709`), retracted in 2023 (`PMID:37183050`, `10.1016/j.biopha.2023.114805`).
- **Tohoku J Exp Med (2026):** `10.1620/tjem.2026.j111` (`PMID:42844169`), retraction notice for Isovitexin / OVA-induced asthma in mice.
- **Revue des Maladies Respiratoires:** `10.1016/j.rmr.2019.02.004` (`PMID:31010753`), French-language retraction (*RETRAIT : Contrôle de l'asthme chez l'adulte en Algérie*).
- **Respiratory Medicine: X / Cellular Immunology / Value in Health / Egyptian J Chest Dis Tuberc:** Withdrawn or retracted articles absent from the Europe PMC baseline index.
- **Thorax:** 4 withdrawn BTS conference abstracts (`10.1136/thorax-2018-212555.426`, `10.1136/thoraxjnl-2017-210983.212`, `.370`, `.371` and their withdrawal DOIs).

### Regulatory / Institutional Primary Notices (U.S. ORI)
- **Erin N. Potts Kant — `84 FR 60097` (Nov 7, 2019, FR Doc `2019-24291`):** Formal ORI finding of intentional fabrication/falsification of mouse *flexiVent* lung-function and bronchoalveolar lavage multiplex cytokine data across **39 published papers** (117 figures, 2 tables), 3 manuscripts, and 2 research records at Duke University. While 4 asthma-titled papers/errata (`10.1073/pnas.1014792108`, `10.1152/japplphysiol.01293.2011`, `10.1172/jci34378`, `10.1002/nbm.3365`) and 5 EoC/retraction PMIDs (`28920926`, `27135881`, `22773729`, `22052876`, `21784966`) are in `data/asthma-index.csv`, **11 additional retracted pulmonary/airway papers and retraction notices explicitly linked to `84 FR 60097`** (`PMID:17993584`, `19762564`, `20386143`, `20543006`, `21684833`, `22198263`, `23010656`, `23563192`, `27035681`, `29162264`, `31481720`) are absent from the baseline index. Note on `PMID:20543006` (*AJP Lung* 2010;299(3):L345-52): although `84 FR 60097` refers to `309(7):L750` as a "Correction", PubMed verifies `PMID:26429905` (`10.1152/ajplung.zh5-6863-retr.2015`) is a formal `Retraction Notice` (`RetractionOf 20543006`). Two additional Potts-Kant *PLoS One* pulmonary fibrosis records (`PMID:22815821`, `27158821`) are not explicitly enumerated in `84 FR 60097` and are classified under `external_verified_retraction`.
- **Sherman Smith — `66 FR 54999` (Oct 31, 2001, FR Doc `01-27365`):** Formal ORI finding of fabricated/falsified patient interview data for 107 patients in the PHS-funded *UCSF Asthma Disability Study*, affecting **10 publications** requiring retractions or corrections. Verified directly against the GovInfo Federal Register notice (`https://www.govinfo.gov/content/pkg/FR-2001-10-31/html/01-27365.htm`). Two *AJRCCM* retraction notices (`PMID:10988082`, `10988083`) are already in `data/asthma-index.csv`, while the Federal Register notice itself is an essential external regulatory record.
- **Cross-index linkage & indexing lag confirmations:**
  - `10.1155/2022/5800155` (*Comput Math Methods Med*, Hindawi) is the retracted target article for orphan/unlinked baseline index row 172 (`MED:37946964`, `10.1155/2023/9806582`).
  - `10.1111/ijcp.14077` (`PMID:33550651`, inhaler verbal counselling meta-analysis) is confirmed retracted in Crossref publisher `updated-by` metadata (`10.1155/ijcp/9893825`, updated `2026-12-15`) despite PubMed still listing `['Journal Article', 'Meta-Analysis']`.

## 4. Ordinary-Explanation Benchmarks & False Positives

- **OpenAlex `is_retracted:true` Cochrane artifact (11 rows across OpenAlex + Crossref):** Older versions of Cochrane reviews (`cd000993`, `cd002171`, `cd003664`, `cd004724.pub2`) are flagged as retracted solely because they were superseded by newer `.pubN` versions or withdrawn as outdated protocols. None are misconduct retractions.
- **PubMed title homonyms (6 rows):** Searching `retraction[Title]` captures *clot retraction*, *coefficient of retraction*, and *retraction of bronchi* (`PMID:27145190`, `27659252`, `42079629`, `4831852`, `5722663`, `6057605`).
- **Incidental asthma mentions (12 rows):** Broad title/abstract searches catch unrelated retracted studies (e.g., complement C3b structure in *Nature*, multimorbidity, COVID-19 inequalities, CFTR in bronchiectasis, gut microbiota reviews).
- **Crossref update-type taxonomy:** `expression-of-concern` (hyphen) returns 0 results while `expression_of_concern` (underscore) returns 4 (all already in baseline index).

## 5. Caveats and Access Limits

- Full publisher HTML/PDF retraction notice text was not scraped for the 38 OpenAlex/Crossref/PubMed non-index retractions; therefore, unless linked to an ORI Federal Register finding (`84 FR 60097` or `66 FR 54999`), each record is classified as unresolved anomaly/retraction rather than misconduct.
- Crossref's `query.title=asthma` misses retracted papers whose titles refer to *airway inflammation*, *bronchial hyperreactivity*, or *wheezing* without the word `asthma`.
- Retraction Watch public GitLab CSV (69.2 MB) was verified reachable via `HTTP HEAD` (`200 OK`) but not downloaded to keep the run lightweight.
