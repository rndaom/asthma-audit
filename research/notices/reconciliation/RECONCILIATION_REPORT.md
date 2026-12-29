# Phase 3 Snapshot Reconciliation Report (`data/direct` & `data/broad` vs. `master_notices_audit.csv`)

**Update, 29 December 2026.** For what changed in the 440 baseline errata, use the [notice-by-notice recheck](../errata-recheck/README.md). It identifies 41 changes to reported results or counts, including 18 outside the original data and statistics tier. The available evidence leaves 204 notices unresolved. The original matching and classification counts below are preserved.

Check date: `2026-12-28`
Master baseline reconciled against: `research/notices/master_notices_audit.csv` (`747` rows = `645` `data/asthma-index.csv` + `102` external records)
Master unmatched table: [`reconciliation_master.csv`](reconciliation_master.csv) (`397` rows, 29 columns; `0` cross-slice duplicates)
True omissions table: [`true_omissions_audited.csv`](true_omissions_audited.csv) (`253` rows, 29 columns)
Matched reconciliation table: [`matched_notice_reconciliation.csv`](matched_notice_reconciliation.csv) (`615` rows)
Reverse master coverage table: [`master_reverse_coverage.csv`](master_reverse_coverage.csv) (`747` rows)
`notice==0` & `screen.py` flag analysis: [`notice_zero_master_audit.csv`](notice_zero_master_audit.csv) (`409` rows) and [`screen_flag_analysis.md`](screen_flag_analysis.md)
Validation & merge script: [`scripts/merge_and_verify_reconciliation.py`](scripts/merge_and_verify_reconciliation.py)

---

## 1. Frozen Snapshot Cutoff & Exact SHA-256 Manifest

All slices reconciled against the same 9 snapshot CSV files under `data/direct/` and `data/broad/`. During the Phase 3 run, `data/broad/index-0100.csv` reached `25,000` data rows (`124,997` unique rows in the 5-file cutoff vs. `121,997` in the earlier `summary.json` timestamped `2026-12-28T19:17:17Z`). Consequently, Slice 2 of `broad_only` unmatched rows covered indices `134..275` (`142` rows instead of `133`), leaving **zero gap** at the tail. On-disk SHA-256 prefixes and row counts verified at synthesis time:

| File | Data Rows | SHA-256 (first 12 hex) | Note |
| --- | ---: | --- | --- |
| `data/direct/index-0000.csv` | 25,000 | `bf10671d7573` | Frozen page 0 |
| `data/direct/index-0025.csv` | 25,000 | `9563047228ad` | Frozen page 1 |
| `data/direct/index-0050.csv` | 25,000 | `a32627a53bbb` | Frozen page 2 |
| `data/direct/index-0075.csv` | 25,000 | `25573f4e01b9` | Frozen page 3 (`100,000` unique rows in cutoff) |
| `data/broad/index-0000.csv` | 24,999 | `5cd83e81a954` | Frozen page 0 |
| `data/broad/index-0025.csv` | 25,000 | `e73276f090fa` | Frozen page 1 |
| `data/broad/index-0050.csv` | 24,999 | `0d4d40e1e67b` | Frozen page 2 |
| `data/broad/index-0075.csv` | 24,999 | `2b76ec4495a1` | Frozen page 3 |
| `data/broad/index-0100.csv` | 25,000 | `ea1997520731` | Reached `25,000` rows during run; Slice 2 extended to 142 rows |

*Live `summary.json` status at synthesis time (not frozen; feed paging continued independently):* `data/direct/summary.json` (`latest_page_utc=2026-12-28T19:22:38.637270+00:00`, `unique=125,000`, `cursor_exhausted=false`); `data/broad/summary.json` (`latest_page_utc=2026-12-28T19:22:39.808770+00:00`, `unique=148,997`, `cursor_exhausted=false`).

**Exact set-closure check across the 9 on-disk snapshot CSVs:** Unique `notice==1` keys on disk = **`1,009`**; covered union (`direct_unmatched` `121` ∪ `broad_only_part1` `134` ∪ `broad_only_part2` `142` ∪ `matched_notice_reconciliation` `615`) = **`1,009`** (`0` missing, `0` extra, `0` overlap between `broad_only_part1` / `broad_only_part2` / `direct_unmatched`). The sole pairwise overlap is **`3`** records appearing in both `direct_unmatched` (`linked_or_duplicate_of_master`) and `matched_notice_reconciliation` (`linked_only_match`): `MED:22970440` (`DIR-U002` → `IDX-112`), `MED:26708400` (`DIR-U020` → `IDX-102`), and `MED:28387917` (`DIR-U024` → `IDX-091`) — so `121 + 134 + 142 + 615 − 3 = 1,009` exactly.

---

## 2. Notice classifications within this snapshot

Across all **397** unmatched `notice==1` rows (`121` `direct` + `134` `broad`-only Part 1 + `142` `broad`-only Part 2; `0` errors, `0` warnings, `0` cross-slice duplicates):

- **253** true omissions (`112` substantive errata, `82` minor errata, `37` retractions/withdrawals, `10` preprint withdrawals/notices, `9` retraction notices, `3` EoCs).
- **108** false-positive `notice==1` flags from `scripts/screen.py` regex behavior.
- **32** access-limited/unresolved records (`23` in `direct`, `9` in `broad`-only Part 1; paywalled or empty PubMed stubs).
- **4** linked/duplicate notices whose targets are already in `master_notices_audit.csv`.

**Direct/primary asthma retractions & EoCs among the 253 true omissions:**
- None of these 253 additional records was classified as a misconduct retraction or active expression of concern for a primary asthma paper. This finding covers the title and publication-type screen only. Journal relationships on original articles can reveal further notices, including [PMID 41231741](https://pubmed.ncbi.nlm.nih.gov/41231741/) and [PMID 42152602](https://pubmed.ncbi.nlm.nih.gov/42152602/).
- The **only 4** `primary_asthma_*` rows classified `true_omission_retraction` are all in `direct_unmatched`:
  1. `DIR-U009` (`MED:25017767`, `10.1016/j.rppneu.2014.05.004`): *Rev Port Pneumol* Portuguese→English journal-transition withdrawal (replaced by `10.1016/j.rppnen.2014.05.004`).
  2. `DIR-U012` (`MED:25445252`, `10.1016/j.rppneu.2014.08.003`): *Rev Port Pneumol* Portuguese→English journal-transition withdrawal (replaced by `10.1016/j.rppnen.2014.08.002`).
  3. `DIR-U026` (`MED:28542713`, `10.1002/14651858.cd003664.pub5`): routine Cochrane superseded version (`.pub6`, `PMID:30338526`).
  4. `DIR-U055` (`MED:35511755`, `10.1164/rccm.202203-0439up`): *AJRCCM* `"WITHDRAWN: Update in Asthma 2021"` (ahead-of-print withdrawal; no reason disclosed).
- All **33** remaining `true_omission_retraction` rows, all **9** `true_omission_retraction_notice` rows, and all **3** `true_omission_eoc` rows come from `broad`-only non-asthma, adjacent respiratory/allergy, or incidental mentions (e.g., `BRD1-055` `MED:38745138` COPD doxofylline EoC; `BRD1-074` `MED:39367923` *Mol Biol Rep* EoC; `BRD1-133` `MED:40668782` lung-injury EoC; `MED:42019625` atopic dermatitis withdrawal).

---

## 3. Exact Reconciliation Matrix (`reconciliation_master.csv`, `n=397`)

| Reconciliation Status | `direct_unmatched` (`n=121`) | `broad_only_part1` (`n=134`) | `broad_only_part2` (`n=142`) | Total (`n=397`) |
| --- | ---: | ---: | ---: | ---: |
| `true_omission_substantive_erratum` | 16 | 53 | 43 | **112** |
| `true_omission_minor_erratum` | 19 | 22 | 41 | **82** |
| `true_omission_retraction` | 4 | 25 | 8 | **37** |
| `true_omission_preprint_withdrawal_or_notice` | 8 | 0 | 2 | **10** |
| `true_omission_retraction_notice` | 0 | 5 | 4 | **9** |
| `true_omission_eoc` | 0 | 3 | 0 | **3** |
| *Subtotal: true omissions* | ***47*** | ***108*** | ***98*** | ***253*** |
| `false_positive_notice_flag` | 47 | 17 | 44 | **108** |
| `access_limited_unresolved` | 23 | 9 | 0 | **32** |
| `linked_or_duplicate_of_master` | 4 | 0 | 0 | **4** |

*Note on relevance labels across slices:* Slice 1 (`broad_only_part1`) and `direct_unmatched` used slightly different `asthma_relevance` taxonomies (`direct_asthma` vs `primary_asthma_*`, `non_asthma_broad_hit` vs `non_asthma_broad_match` vs `non_asthma_false_positive`). All verbatim source values are preserved in `reconciliation_master.csv`.

---

## 4. Notable True Omissions & Linked-Notice Recoveries

### 4.1 High-Value `direct_unmatched` Substantive Errata (`n=16`) & Preprint Withdrawals (`n=8`)
- **`DIR-U098` (`PMC3966895`, *PLOS One* 2014):** Residential dampness/molds asthma meta-analysis — *"numerous errors throughout this article"* including wrong abstract summary effect estimates, 95% CIs, and heterogeneity stats.
- **`DIR-U091` (`PMC3692717`, *PLOS One* 2013):** Mepolizumab FEV1 meta-analysis with Figure 4 axis labels (`favours mepolizumab` / `favours control`) **reversed**.
- **`DIR-U076` (`PMC12340254`, *J Thorac Dis* 2025):** Errors across Figures 3, 5, 7, 8, and S2 including unintentionally duplicated TLR4 IHC control staining.
- **`DIR-U074` (`PMC11899343`, *Cells* 2025) & `DIR-U082` (`PMC13510801`, *Cells* 2026):** Two corrections to Zeng et al. (*Cells* 2022) for unauthorized use/adaptation of Figure 1 from Wang et al.
- **`DIR-U103` (`PMC4201577`, *PLOS One* 2014):** Incorrect Figures 3 and 4 in RANTES asthma meta-analysis.
- **`DIR-U105` (`PMC4256805`, *BMJ* 2014):** Statistical methods wording error in nationwide sibling asthma cohort study.
- **Preprint withdrawals (`DIR-U113`–`U118`, `U120`, `U121`):** 8 Research Square `PPR` withdrawals (7 asthma-relevant, 1 pneumonia).

### 4.2 Five `direct_asthma` Generic `"Correction."` Notices (`broad_only_part2`)
All 5 Taylor & Francis notices carried only the generic title `"Correction."` (missing title/abstract `asthma` matching), linked via PubMed `ErratumFor` to asthma papers:
- `RECON-B2-030` (`MED:41221155`, `10.1080/20018525.2025.2580853`, *Eur Clin Respir J* 2025) — verified substantive erratum (`target MED:40860456`, mannitol AHR in asthma/COPD/smokers).
- `RECON-B2-027` (`MED:41160136`), `RECON-B2-044` (`MED:41441729`), `RECON-B2-121` (`MED:42834770`), `RECON-B2-123` (`MED:42885388`) — *J Asthma* 2025–2026 generic `"Correction."` metadata-only records. *(Caveat: classified `true_omission_minor_erratum` in the slice table, though full publisher text is paywalled/unavailable.)*

### 4.3 Four Linked/Duplicate Notices Missing Cross-Links in `direct_unmatched`
- **`DIR-U020` (`MED:26708400`)** — primary PubMed retraction notice for Guven et al. 2014 (`IDX-102`, `PMID:25003729`), confirming lack of consent for one patient while stating scientific validity was unaffected.
- **`DIR-U002` (`MED:22970440` → `IDX-112`)**, **`DIR-U024` (`MED:28387917` → `IDX-091`, `PMID:27049250`)**, **`DIR-U085` (`PMC13890128` → `IDX-002`)**.

---

## 5. Matched Reconciliation (`n=615`), Reverse Master Coverage (`n=747`), & `screen.py` Audit (`n=409`)

- **Matched `notice==1` records (`matched_notice_reconciliation.csv`, `n=615`):** `598` direct master-row matches + **`17` linked-only matches** (all 17 verified via PubMed `efetch` XML as formal `Retraction Notice` records whose `RetractionOf` PMID matches `IDX-002`, `005`, `008`, `009`, `036`, `065`, `074`, `089`, `091`, `094`, `102`, `103`, `105`, `112`, `113`, `130`, `134`). Feed presence: `356` both, `255` direct-only, `4` broad-only.
- **Reverse master coverage (`master_reverse_coverage.csv`, `n=747`):**
  - Baseline index (`n=645`): `in_both_notice1` = **343**, `in_direct_only_notice1` = **243**, `in_broad_only_notice1` = **4**, `absent_from_both_frozen_snapshots` = **55** (due to `cursor_exhausted=false`), **`0 / 645` with `notice==0`**.
  - External additions (`n=102`): `absent_from_both_frozen_snapshots` = **91** (incl. 2 ORI Federal Register notices & 31 false positives), `in_both_notice1` = **4**, `in_direct_only_notice1` = **3**, `in_direct_only_notice0` = **2** (`EXT-058`, `EXT-086`), `in_both_mixed_notice_flag` = **1** (`EXT-017` `PMID:29634828`, `d=1, b=0`), `in_both_notice0` = **1** (`EXT-039`).
- **`notice==0` & `scripts/screen.py` flag behavior (`notice_zero_master_audit.csv`, `n=409`):** `404` expected `notice==0` (`402` ordinary erratum targets, `1` routine republication original `MED:29485975`, `1` superseded Cochrane review `EXT-086`) + **5 genuine false negatives of `screen.py`**:
  1. `MED:33550651` (`EXT-039`, `10.1111/ijcp.14077`): PubMed/Europe PMC indexing lag vs Crossref (`10.1155/ijcp/9893825`, `2026-12-15`).
  2. `MED:30688986` (`EXT-058`, Stefan et al. 2019): `RetractedandRepublishedIn` lives solely in `CommentsCorrectionsList`, which `screen.py` does not inspect.
  3. Three active EoC targets (`MED:32065213` / `IDX-156`, `MED:24988374` / `IDX-157`, `MED:23251336` / `IDX-155`): `ExpressionOfConcernIn` lives solely in `CommentsCorrectionsList`.
  - Root cause (detailed in [`screen_flag_analysis.md`](screen_flag_analysis.md)): `scripts/screen.py` `classify(r)` checks only `pubTypeList.pubType + ' ' + title` with unbounded regex fragments (`retract`, `corrigend`, `withdrawn`, `correct(?:ed|ion)\b`), producing both the `108` false-positive flags (e.g., `clot retraction`, `serrata`, `corrected`) and the `4` uninspected-relation false negatives.

---

## 6. Reproducible Scripts

- [`scripts/merge_and_verify_reconciliation.py`](scripts/merge_and_verify_reconciliation.py) — validates all slices, builds `reconciliation_master.csv` (`397`) and `true_omissions_audited.csv` (`253`)
- [`scripts/reconcile_direct_unmatched.py`](scripts/reconcile_direct_unmatched.py) — `121` `data/direct` unmatched rows
- [`scripts/reconcile_broad_part1.py`](scripts/reconcile_broad_part1.py) — `134` `broad`-only unmatched rows (indices `0..133`)
- [`scripts/reconcile_broad_part2.py`](scripts/reconcile_broad_part2.py) — `142` `broad`-only unmatched rows (indices `134..275`)
- [`scripts/reconcile_matched_and_reverse.py`](scripts/reconcile_matched_and_reverse.py) — `615` matched rows + `747` reverse coverage rows
- [`scripts/audit_screen_flag_behavior.py`](scripts/audit_screen_flag_behavior.py) — `409` `notice==0` rows + `scripts/screen.py` audit
