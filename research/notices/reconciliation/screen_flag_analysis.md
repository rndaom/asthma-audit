# Audit of `notice == '0'` Master Matches & `scripts/screen.py` Flag Behavior

Check date: `2026-12-28`
Script: [`scripts/audit_screen_flag_behavior.py`](scripts/audit_screen_flag_behavior.py)
Output table: [`notice_zero_master_audit.csv`](notice_zero_master_audit.csv) (409 unique `(source, id)` rows matching `research/notices/master_notices_audit.csv` with `notice == '0'` in at least one feed)

## 1. Frozen Input Snapshots and SHA-256 Checksums

| Feed | File | Rows | `notice==0` | `notice==1` | SHA-256 |
| --- | --- | ---: | ---: | ---: | --- |
| `direct` | `data/direct/index-0000.csv` | 25,000 | 24,805 | 195 | `bf10671d7573b63f8da6c9d46e3079444c1a747518c64660b18247c2ce6e601d` |
| `direct` | `data/direct/index-0025.csv` | 25,000 | 24,772 | 228 | `9563047228ada05a26028a84c84dfd71a3c1466a09184187983239c50440fb3a` |
| `direct` | `data/direct/index-0050.csv` | 25,000 | 24,804 | 196 | `a32627a53bbb4a4370f784fd28e364314748a3d00cdea57220b8cfab3ad18fba` |
| `direct` | `data/direct/index-0075.csv` | 25,000 | 24,890 | 110 | `25573f4e01b9e8843f24b707c6a73cda6484d80a042efe6403f3485415950ce6` |
| `broad` | `data/broad/index-0000.csv` | 24,999 | 24,843 | 156 | `5cd83e81a954e86899cf253aed7aaadac5bf65281c0d4b9d23ab32cc0973ca38` |
| `broad` | `data/broad/index-0025.csv` | 25,000 | 24,835 | 165 | `e73276f090faa59ee68a290e12e25d060999d1545f1826b75b1b07db4df4e27a` |
| `broad` | `data/broad/index-0050.csv` | 24,999 | 24,853 | 146 | `0d4d40e1e67b5f2d077828c3d2caaa9331cac1738f8d171aac5a18a5ec299195` |
| `broad` | `data/broad/index-0075.csv` | 24,999 | 24,875 | 124 | `2b76ec4495a1bd53b6bc11ff9eeeebff8303d2093d8ac483476e249bb7cb862d` |
| `broad` | `data/broad/index-0100.csv` | 25,000 | 24,895 | 105 | `ea19975207313fedbd5a90e4b28c943e7447a9ea93f37ef2ddc9ddae88552d0c` |

Note: `data/broad/index-0100.csv` reached 25,000 rows on disk during inspection (total unique `broad` rows = `124,997`, vs. `121,997` recorded in `data/broad/summary.json` at `2026-12-28T19:17:17.895874+00:00`; `data/direct` remains `100,000` unique rows at `2026-12-28T19:17:29.277612+00:00`). Both feeds have `cursor_exhausted=false`.

## 2. Exact `notice` Flag Rule in `scripts/screen.py`

In `scripts/screen.py` (`classify(r)`, lines 25–30):

```python
typ=' '.join(r.get('pubTypeList',{}).get('pubType',[])) or r.get('pubType','')
notice=bool(re.search(r'retract|corrigend|errat(?:um|a)\b|expressions? of concern|withdrawn|correct(?:ed|ion)\b',typ+' '+title,re.I))
```

Structural properties and edge cases:
- **Fields inspected:** Only `pubTypeList.pubType` (falling back to `pubType`) concatenated with `title`.
- **Fields NOT inspected:** `commentCorrectionList` (`ExpressionOfConcernIn`, `RetractedandRepublishedIn`, `RetractionIn`, `ErratumIn`), `abstractText`, external registries (Crossref `updated-by`, OpenAlex `is_retracted`, ORI Federal Register notices).
- **Language / keyword gaps:** Non-English retraction prefixes such as French `RETRAIT` (`10.1016/j.rmr.2019.02.004`), German `Zurückgezogen`, or Spanish/Portuguese `Retirado` are not matched.
- **Unbounded prefix false positives:** `retract`, `corrigend`, and `withdrawn` lack word boundaries, so biomedical homonyms such as *"clot retraction"*, *"coefficient of retraction"*, and *"retraction of bronchi"* trigger `notice == '1'`.

## 3. Classification of All 409 Unique `notice == '0'` Master Matches

Across the 409 unique `(source, id)` matches (`289` in both feeds, `111` `direct_only`, `9` `broad_only`; **`0` cross-feed `notice` flag mismatches**):

| Classification | Count | Interpretation |
| --- | ---: | --- |
| `false_negative_indexing_lag` | **1** | `MED:33550651` (`10.1111/ijcp.14077`, `EXT-039`, both feeds): confirmed retracted in Crossref (`10.1155/ijcp/9893825`, `2026-12-15`) and OpenAlex, but PubMed/Europe PMC still reports `['Journal Article', 'Meta-Analysis']` with no `CommentsCorrections` entry or title marker. |
| `false_negative_uninspected_relation` | **1** | `MED:30688986` (`10.1001/jamainternmed.2018.5394`, `EXT-058`, `direct_only`): *JAMA Internal Medicine* Stefan et al. retraction and replacement. PubMed lists `ptypes=['Journal Article']` and links `RetractedandRepublishedIn PMID:33464281` (`10.1001/jamainternmed.2020.7599`) solely inside `CommentsCorrectionsList`, which `screen.py` does not inspect. |
| `false_negative_uninspected_eoc_relation` | **3** | Active Expression of Concern target articles receiving `notice == '0'` because `ExpressionOfConcernIn` lives solely inside `CommentsCorrectionsList`: `MED:32065213` (`IDX-156`, both feeds), `MED:24988374` (`IDX-157`, `direct_only`), `MED:23251336` (`IDX-155`, both feeds). |
| `expected_notice_zero_republication_original` | 1 | `MED:29485975` (`EXT-017`, both feeds): *Medical Letter* original later republished in *JAMA* (`RepublishedIn PMID:29634828`); not an error, retraction, or EoC. |
| `expected_notice_zero_superseded_cochrane` | 1 | `MED:28293923` (`EXT-086`, `direct_only`): superseded Cochrane review (`UpdateIn PMID:28542713`), falsely flagged `is_retracted=true` in OpenAlex. |
| `expected_notice_zero_erratum_target` | 402 | Ordinary target articles linked only to a separate `Published erratum` notice in `master_notices_audit.csv`; `notice == '0'` on the target paper itself is expected under `screen.py`'s design. |
| **Total** | **409** | **5 genuine false negatives** (`2` direct master + `3` active EoC targets) vs. **404 expected `notice == '0'`** |

## 4. Practical Implications

1. **Zero internal regex misses among standard retracted/erratum titles in this slice:** Every matched record carrying standard `Retracted Publication`, `Retraction Notice`, `Expression of Concern`, or `Published Erratum` metadata in `pubTypeList`/`title` was flagged `notice == '1'` consistently across both feeds (`0` cross-feed mismatches).
2. **All 5 false negatives stem from metadata external to `pubType + title`:**
   - **Relation-only flags (4/5):** `RetractedandRepublishedIn` (`MED:30688986`) and `ExpressionOfConcernIn` (`MED:32065213`, `24988374`, `23251336`). Adding Europe PMC `commentCorrectionList` / PubMed `CommentsCorrectionsList` inspection eliminates 4 of the 5 misses.
   - **Upstream indexing lag (1/5):** `MED:33550651` (`10.1111/ijcp.14077`) requires cross-checking Crossref `updated-by` metadata to detect retractions before PubMed/Europe PMC updates.
