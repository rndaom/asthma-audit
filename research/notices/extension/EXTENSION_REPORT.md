# Phase 4 Incremental Extension Notice Audit Report (`direct 0100..0150`, `broad 0125..0175`)

Check date: `2026-12-28`
Repeatable screening command (run from repository root):
```bash
python3 research/notices/extension/scripts/incremental_notice_screen.py \
  --direct-from 0100 --direct-to 0150 \
  --broad-from 0125 --broad-to 0175
```
Snapshot manifest: [`extension_snapshot_manifest.json`](extension_snapshot_manifest.json)
Already-covered table: [`extension_already_covered.csv`](extension_already_covered.csv) (`191` rows)
Merged truly new dispositions: [`extension_dispositions.csv`](extension_dispositions.csv) (`277` rows, 28 columns)
Verified genuine missed actions: [`extension_genuine_missed.csv`](extension_genuine_missed.csv) (`164` rows, 28 columns)
Validation & merge script: [`scripts/merge_and_verify_extension.py`](scripts/merge_and_verify_extension.py)

---

## 1. Exact 6-Shard Cutoff, SHA-256 Manifest, & Set Closure

| Shard Path | Data Rows | `notice==1` Rows | SHA-256 (first 12 hex) |
| --- | ---: | ---: | --- |
| `data/direct/index-0100.csv` | 25,000 | 65 | `725290b49f2c` |
| `data/direct/index-0125.csv` | 25,000 | 30 | `db75d9e24406` |
| `data/direct/index-0150.csv` | 25,000 | 36 | `1ec68c6f2fc8` |
| `data/broad/index-0125.csv` | 25,000 | 126 | `2f89e5715d41` |
| `data/broad/index-0150.csv` | 24,995 | 98 | `c3e0c3f63b9d` |
| `data/broad/index-0175.csv` | 24,997 | 119 | `fad770258fad` |

- **Exact set closure:** On-disk 6-shard unique `notice==1` keys = **`468`** (`131` in `direct 0100..0150`, `343` in `broad 0125..0175`, `6` shared) = **`191` already covered** (`175` `master_direct`, `4` `master_linked`, `12` `reconciliation_frozen`) + **`277` truly new** (`77` `direct_new` + `67` `broad_p1` + `67` `broad_p2` + `66` `broad_p3`). **`MISSING = 0`**, **`EXTRA = 0`**, **`0` duplicates** across the merged tables.
- **Deduplication note:** `ext_direct_audit.csv` (`79` raw rows) included two historical retraction notices (`EXTD-026` `MED:19209403` → `IDX-131` `MED:17237576`; `EXTD-034` `MED:21360846` → `EXT-055`/`056` `MED:19215781`) that the normalized `linked_pmid`/`linked_doi` screen already placed in `extension_already_covered.csv` (`master_linked`). Both were deduplicated cleanly from `extension_dispositions.csv` and `extension_genuine_missed.csv` so no already-covered record is double-counted.

---

## 2. Disposition Summary (`extension_dispositions.csv`, `n = 277`)

| Disposition Group | `direct_new` (`n=77`) | `broad_p1` (`n=67`) | `broad_p2` (`n=67`) | `broad_p3` (`n=66`) | Total (`n=277`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `genuine_previously_missed_action` | 12 | 55 | 57 | 40 | **164** |
| `unknown_or_access_limited` | 43 | 8 | 5 | 0 | **56** |
| `false_positive_notice_flag` | 22 | 4 | 4 | 26 | **56** |
| `linked_or_duplicate_of_covered` | 0 | 0 | 1 | 0 | **1** |

- **`linked_or_duplicate_of_covered` (`n=1`):** `EXTB2-038` (`MED:37502518`), Hindawi retraction notice linked to baseline-covered target `MED:36072633` (`10.1155/2022/8382295`).
- **`false_positive_notice_flag` (`n=56`):** Includes `2` patent records (`PAT:US2011159120`, `PAT:WO2010029578`), **`4` `Boswellia serrata` titles** matching `errat(?:um|a)\b` on the suffix **`s`errata** (missing leading `\b`), `6` albumin-corrected anion gap / calcium / flow / BRINDA titles, and `MED:9038914` (`"correction by Cu,Zn-SOD"`).
- **`unknown_or_access_limited` (`n=56`):** predominantly older paywalled or PMC-stub-only errata lacking public body text or abstracts.

---

## 3. Genuine Previously Missed Actions (`extension_genuine_missed.csv`, `n = 164`)

| Notice Subtype | `direct_asthma` | `adjacent_respiratory_or_allergy` | `incidental_mention` | `non_asthma_broad_hit` | Total (`n=164`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `retraction` | 0 | 34 | 30 | 25 | **89** |
| `substantive_erratum` | 6 | 19 | 10 | 9 | **44** |
| `minor_erratum` | 3 | 7 | 2 | 2 | **14** |
| `unknown_erratum_or_notice` | 1 | 6 | 0 | 4 | **11** |
| `retraction_notice` | 1 | 2 | 0 | 0 | **3** |
| `preprint_withdrawal_or_notice` | 0 | 1 | 0 | 1 | **2** |
| `eoc` | 0 | 1 | 0 | 0 | **1** |
| **Total** | **11** | **70** | **42** | **41** | **164** |

### 3.1 All `11` `direct_asthma` Genuine Previously Missed Actions
1. **Sole newly discovered `direct_asthma` retraction notice (`n=1`):**
   - **`EXTD-028` (`MED:19553283`, *Ther Adv Respir Dis* 2009, `10.1177/1753465809339327`):** Retraction notice for hyaluronic acid / exercise-induced bronchoconstriction study (verified absent from `master_notices_audit.csv`).
2. **Substantive `direct_asthma` errata (`n=6`):**
   - **`EXTD-037` (`MED:27385580`, `10.1080/09168451.1999.10808161`):** The [erratum](https://pubmed.ncbi.nlm.nih.gov/27385580/) changes mg/ml to μg/ml in two lines and Table 1. It also corrects the spelling of thiosulfinates. The indexed text does not identify the substance in those table entries.
   - **`EXTD-058` (`PMC2713211`, `10.1186/1465-9921-10-64`):** The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC2713211/) reports slightly better diagnostic accuracy at ≤16 ppb than ≤12 ppb in this study and includes revised tables. This is a comparison of study thresholds, not a change to a general diagnostic guideline.
   - **`EXTD-059` (`PMC2738648`, *PLoS One* 2009):** Figure 3 replaced in ACSL3 DNA methylation asthma study.
   - **`EXTD-069` (`PMC3388664`, *Crit Care* 2012):** Table 2 incorrect values corrected (`N=218`).
   - **`EXTD-071` (`PMC3677271`, *Clin Drug Investig* 2012):** Budesonide/formoterol pMDI table values corrected.
   - **`EXTD-072` (`PMC3944982`, *Environ Health Perspect* 2010):** Air-pollution estimates converted from percentages to RRs and 95% CIs.
3. **Minor `direct_asthma` errata (`n=3`):** `EXTD-061` (`PMC2791685`, author spelling), `EXTD-068` (`PMC3321056`, ERC funding), `EXTD-070` (`PMC3390119`, author spelling).
4. **Front-only `direct_asthma` erratum (`n=1`):** **`PMC8593551` (*Lancet* 2021, "Department of Error")** — linked to the Global Asthma Network Phase I study (`10.1016/S0140-6736(21)01450-1`, `PMID:34755626`, `PMC8573635`); PMC XML carries front/related-article metadata only.

### 3.2 Notable `adjacent_respiratory_or_allergy` & Airway-Model Items
- **`EXTB1-002` (`MED:28051147`, *Sci Rep* 2017, `10.1038/srep39905`):** Retracted β2-adrenoreceptor inverse agonist airway study.
- **`EXTB1-010` (`MED:32436213`, *Br J Pharmacol* 2020, `10.1111/bph.15133`):** Withdrawn TRPA1 antagonist BI01305834 ovalbumin-induced bronchoconstriction study (tagged `non_asthma_broad_hit` by title rule because `"asthma"` is absent from title; flagged for airway-model review).
- **`PMC9749646` (*Biol Bull Rev* 2022, `eoc`):** Linked Expression of Concern (`PMID:37057320`); mentions asthma alongside pneumonia.
- **`PMC8078559` (*Cochrane Database Syst Rev* 2021, `retraction_notice`):** Routine withdrawal of preschool acute wheeze systemic steroids protocol (`10.1002/14651858.cd010865`).
- **`EXTD-021` (`MED:17636737`, Cochrane 2007):** Routine withdrawn cow's milk protein avoidance / childhood wheeze review.
- **`PPR664977` (`10.21203/rs.3.rs-919289/v2`):** Author-withdrawn COPD glucocorticoid preprint.
- **Hindawi bulk cluster:** Heavy concentration of 2021–2023 COPD/pneumonia/nursing/TCM retractions across `broad_p1` (`22/27`) and `broad_p2` (predominantly `adjacent_respiratory_or_allergy`, `incidental_mention`, or `non_asthma_broad_hit`).

---

## 4. Scope Boundary With `research/relations/`

Read-only inspection confirms `research/relations/` (`relations.py`, `actions.csv`, `watch.csv`, `markers.csv`, `versions.csv`, `unresolved.csv`, `types.csv`, `snapshot.json`) separately extracts cached Europe PMC `commentCorrectionList` relations — covering `concern`, `retraction`, `retraction_republication`, and `erratum` target links (including the 4 `watch.csv` records overlapping Phase 3 `NZ-002`–`NZ-005`: `MED:30688986`, `32065213`, `24988374`, `23251336`). Phase 4 `research/notices/extension/` does **not** duplicate EoC target-link tracking and complements `research/relations/` with record-level dispositions on newly paged `notice==1` shards.

---

## 5. Reproducible Scripts

- [`scripts/incremental_notice_screen.py`](scripts/incremental_notice_screen.py) — repeatable shard screener & manifest generator
- [`scripts/merge_and_verify_extension.py`](scripts/merge_and_verify_extension.py) — schema, paraphrase-length, closure validator & merger
- [`scripts/audit_ext_direct.py`](scripts/audit_ext_direct.py) — `79` raw `direct` extension records (`77` unique after `master_linked` dedup)
- [`scripts/audit_ext_broad_part1.py`](scripts/audit_ext_broad_part1.py) — `67` `broad`-only records (indices `0..66`)
- [`scripts/audit_ext_broad_part2.py`](scripts/audit_ext_broad_part2.py) — `67` `broad`-only records (indices `67..133`)
- [`scripts/audit_ext_broad_part3.py`](scripts/audit_ext_broad_part3.py) — `66` `broad`-only records (indices `134..199`)
