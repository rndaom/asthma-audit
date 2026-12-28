# Follow-Up Verification of 50 Uncovered Retraction Watch Links

Check date: `2026-12-28`
Scope: All **`50`** Retraction Watch rows from [`../complete/matches.csv`](../complete/matches.csv) with both `original_history` and `notice_history` empty and absent from [`../matches.csv`](../matches.csv) (`20` Expression of Concern, `17` Retraction, `10` Correction, `3` Reinstatement).
Sources: PubMed public records, PMC public XML, and open primary publisher pages only (no Crossref Retraction Watch corroboration used; stopped cleanly on HTTP 403/503 or JS redirect pages).
Deliverable: [`followup.csv`](followup.csv) (**50** rows, exact **23** columns separating original article metadata from notice metadata; exact `50/50` closure, `0` missing, `0` extra, `0` duplicates).

---

## 1. Summary Counts (`50` Links)

| Dimension | Category | Count |
| --- | --- | ---: |
| `verified_primary_action` | `confirmed_expression_of_concern` | **19** |
| | `unverified_access_limited` | **10** |
| | `confirmed_correction` | **9** |
| | `confirmed_retraction` | **6** |
| | `confirmed_cochrane_withdrawal` | **5** |
| | `discrepancy_with_rw_label` | **1** |
| `update_or_reinstatement_status` | `active_unchanged` | **28** |
| | `unknown_access_limited` | **7** |
| | `replaced_or_superseded` | **7** |
| | `subsequently_corrected_or_resolved` | **5** |
| | `reinstated_active` | **3** |
| `verification_status` | `pubmed_record_verified_publisher_limited` | **23** |
| | `primary_notice_verified` | **20** |
| | `metadata_only_access_limited` | **7** |
| `original_asthma_relevance` | `non_asthma_broad_hit` | **32** |
| | `adjacent_respiratory_or_allergy` | **18** |
| | `direct_asthma` | **0** |

---

## 2. Key Verified Findings (Original vs Notice Separated)

- **Label discrepancy (`1`):** `rw=23296` — original [*J Immunol* 2010](https://pubmed.ncbi.nlm.nih.gov/19995902/) (`adjacent_respiratory_or_allergy`, antigen aggregation); labeled `Correction` in Retraction Watch, while PubMed `Published Erratum` [`PMID:23682384`](https://pubmed.ncbi.nlm.nih.gov/23682384/) / [`PMC4527151`](https://pmc.ncbi.nlm.nih.gov/articles/PMC4527151/) records a partial retraction.
- **Confirmed open-publisher retractions lacking PubMed `RetractionIn` links (`2`):**
  - `rw=69125` — original [`PMID:27246196`](https://pubmed.ncbi.nlm.nih.gov/27246196/) (*Int J Mol Med*, `non_asthma_broad_hit`); notice confirmed on [Spandidos open HTML](https://www.spandidos-publications.com/10.3892/ijmm.2024.5476) (lack of confidence in presented data; no author response received).
  - `rw=19389` — original [`PMID:24453632`](https://pubmed.ncbi.nlm.nih.gov/24453632/) (*Acta Ortop Bras*, `non_asthma_broad_hit`); notice banner confirmed on [SciELO Brazil](https://doi.org/10.1590/s1413-78522012000600009) (`[ARTIGO RETRATADO]`).
- **Additional confirmed retractions (`4`):** `rw=24832` ([`PMID:32628931`](https://pubmed.ncbi.nlm.nih.gov/32628931/) → [`PMID:32650002`](https://pubmed.ncbi.nlm.nih.gov/32650002/), accidental duplication), `rw=19101` ([`PMID:29075781`](https://pubmed.ncbi.nlm.nih.gov/29075781/) → [`PMID:30352119`](https://pubmed.ncbi.nlm.nih.gov/30352119/), retracted & replaced), `rw=14628` ([`PMC4304121`](https://pmc.ncbi.nlm.nih.gov/articles/PMC4304121/) → [`PMC4399747`](https://pmc.ncbi.nlm.nih.gov/articles/PMC4399747/), duplicate meeting abstract), and `rw=6447` ([`PMID:27759640`](https://pubmed.ncbi.nlm.nih.gov/27759640/) / [`PMC5079324`](https://pmc.ncbi.nlm.nih.gov/articles/PMC5079324/) → [`PMC5279117`](https://pmc.ncbi.nlm.nih.gov/articles/PMC5279117/), non-CF bronchiectasis methodological inconsistencies).
- **ORI Federal Register-linked records (`6`, all `adjacent_respiratory_or_allergy`):** `rw=12838` ([`PMID:19324975`](https://pubmed.ncbi.nlm.nih.gov/19324975/)), `rw=12616` ([`PMID:21930959`](https://pubmed.ncbi.nlm.nih.gov/21930959/)), `rw=12599` ([`PMID:19494306`](https://pubmed.ncbi.nlm.nih.gov/19494306/)), `rw=9549` ([`PMID:21037098`](https://pubmed.ncbi.nlm.nih.gov/21037098/)), and `rw=9100` ([`PMID:21471107`](https://pubmed.ncbi.nlm.nih.gov/21471107/)) link to `Fed Regist 84(216):60097` ([`PMID:37547121`](https://pubmed.ncbi.nlm.nih.gov/37547121/)); `rw=21542` links to `Fed Regist 84(220):61916` ([`PMID:31749507`](https://pubmed.ncbi.nlm.nih.gov/31749507/)). None define asthma as a primary study outcome.
- **Subsequently resolved/updated EoCs (`5`):** `rw=45210` ([`PMID:20386604`](https://pubmed.ncbi.nlm.nih.gov/20386604/) → EoC [`PMC9746929`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9746929/) → Correction [`PMID:41980019`](https://pubmed.ncbi.nlm.nih.gov/41980019/)), `rw=21405` (`PMC6788677` → [`PMID:32271753`](https://pubmed.ncbi.nlm.nih.gov/32271753/)), `rw=18206` (`PMC6303668` → paired `rw=21365` [`PMC6783133`](https://pmc.ncbi.nlm.nih.gov/articles/PMC6783133/)), `rw=18205` (→ [`PMID:31586361`](https://pubmed.ncbi.nlm.nih.gov/31586361/)), and `rw=12838` (→ [`PMID:31074951`](https://pubmed.ncbi.nlm.nih.gov/31074951/)).
- **Routine Cochrane withdrawals (`5`):** `rw=33514`, `32856`, `32716`, `30943`, and `30918` (all `confirmed_cochrane_withdrawal` / `replaced_or_superseded`, not misconduct).
- **Paired originals:** `rw=37230` & `37219` (share EoC [`PMC8679517`](https://pmc.ncbi.nlm.nih.gov/articles/PMC8679517/)); `rw=21365` & `18206` (share [`PMID:29170148`](https://pubmed.ncbi.nlm.nih.gov/29170148/)); `rw=28182` & `28181` (share [`PMID:28628009`](https://pubmed.ncbi.nlm.nih.gov/28628009/), unlinked).
- **Reinstatements harmonized (`3`):** `rw=24991` ([`PMID:33388478`](https://pubmed.ncbi.nlm.nih.gov/33388478/), [`PMC7948517`](https://pmc.ncbi.nlm.nih.gov/articles/PMC7948517/)), `rw=21037` ([`PMID:30954512`](https://pubmed.ncbi.nlm.nih.gov/30954512/), [`PMC9494711`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9494711/)), and `rw=1186` ([`PMID:27102342`](https://pubmed.ncbi.nlm.nih.gov/27102342/)) are all live in PubMed without retraction flags (`update_or_reinstatement_status=reinstated_active`), while removal/reinstatement reasons and dates remain unlinked (`verified_primary_action=unverified_access_limited`, `verification_status=pubmed_record_verified_publisher_limited`).

---

## 3. Access-Limited Records (`7` `metadata_only_access_limited`)

- `rw=70494` (`10.1016/j.heliyon.2026.e44775`) & `rw=70065` (`10.1016/j.heliyon.2026.e44875`): Elsevier `linkinghub` returned a 3 KB JS redirect wrapper; stopped cleanly without bypass.
- `rw=26407` (`10.1155/2012/501041`, Hindawi) & `rw=17930` (`10.1002/eji.200737952`, Wiley): `HTTP 403` to direct request; stopped cleanly.
- `rw=13804` (`10.1186/1472-6874-10-26`, BMC): `HTTP 503` to direct request; stopped cleanly.
- `rw=28182` & `28181` ([`PMID:28628009`](https://pubmed.ncbi.nlm.nih.gov/28628009/), *Georgian Med News* 2017): no notice DOI or PubMed link.
