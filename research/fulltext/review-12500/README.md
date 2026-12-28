# Full-Text Numerical Audit Review (Rows `12501..15000`: `28` Articles, `76` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`12501..15000`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **28** unique flagged documents containing **76** exact candidates (**72** `flags` + **4** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**76** rows, exact **25** columns matching `review-2500`–`review-10000`; `28/28` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `76/76` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`76` Items across `28` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **46** | `33` `direct_asthma`, `11` `adjacent_respiratory_or_allergy`, `2` `incidental_mention` |
| `parser_false_positive_column_or_unit_mismatch` | **18** | `11` `adjacent_respiratory_or_allergy`, `7` `non_asthma_broad` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **6** | `6` `direct_asthma` |
| `indeterminate_requires_raw_data_or_source` | **6** | `5` `adjacent_respiratory_or_allergy`, `1` `direct_asthma` |
| **Total** | **76** | Exact `76 / 76` closure (`72` `flags` + `4` `pairs`) |

**Document, version, notice & overlap status (`28 / 28` articles):**
- Unique documents by relevance: `20` `direct_asthma`, `5` `adjacent_respiratory_or_allergy`, `2` `incidental_mention`, `1` `non_asthma_broad`; **25 / 28** documents carry at least one `confirmed_numerical_or_table_error`.
- **PMC version inventory:** All **28 / 28** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) (`0` unlisted `.1` omissions): **27 / 28** are sole `versions = 1` (absent from [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv); sole `v1` is not separate proof against unindexed publisher updates). **`1 / 28` is multi-version:** **`PMC10115382`** (`versions = 1|2`, `current = 2`). Direct XML table diff confirms **`PMC10115382.2.xml` Table 3 is identical to `.1`** (`Hospitalization | 2.92 | 3.46 | 5.69 | -3.86 to 9.71 | 0.39` unchanged; no PubMed/Crossref notice).
- **PubMed / Crossref notices:**
  - **`PMC9957635.1` (`PMID:36845635`) is RETRACTED:** `RetractionIn PMID:37388334` (`10.1155/2023/9830847`, `2023-06-21`, also Crossref/Retraction Watch).
  - **`PMC10285109.1`** (`CommentIn:37348899`) and **`PMC9982823.1`** (`CommentIn:36841557`) carry editorial commentary notices (not corrections).
  - **0 / 28** others carry notices in this snapshot.
- **Cross-track overlaps:** `0` deliverable overlaps with `research/abstracts/` or `research/replications/`.

---

## 2. Highlighted Verified Discrepancies (`46` Confirmed Items)

- **Retracted paper (`3` items, `affects_conclusion = yes`):**
  - **`PMC9957635.1`** (`REV12500-66..68`, `direct_asthma`, Table 6): all 3 rows pair positive `B` (`1.434`, `1.719`, `1.553`) with `OR < 1` (`0.117`, `0.082`, `0.089`, `95% CI < 1`).
- **Additional notable `direct_asthma` errors (`30` items):**
  - **`PMC9911831.1`** (`REV12500-72`, `affects_conclusion = yes`): Table 4 `O3` prints `P=0.039` despite `t=-1.191` (expected two-sided `p >= 0.233`).
  - **`PMC10009986.1`** (`REV12500-47..58`, Table 4, `12` rows, `affects_conclusion = no`): printed `Coefficient` falls outside the printed `95% CI` on all 12 rows (signs and `p`-values remain consistent). Table 4's footnote and Methods do not state whether `Coefficient` is standardized `beta` or unstandardized `B` (Results prose writes `beta` without specifying standardization). As a hypothesis, pairing standardized `beta` with unstandardized `B` `95% CI`s aligns quantitatively with Table 1 pooled predictor SDs (implied AQLQ-overall `SD_Y = 0.98` from Age `SD_X = 14.71`, `0.97` from ICS duration `SD_X = 4.75`, `0.97` from FEV1% predicted `SD_X = 24.80`, and `0.94`/`0.91` from MARS-A `SD_X = 1.05` univariate/multivariate); AQLQ-overall SD and BIP-1..8 SDs are absent from the XML, so the hypothesis cannot be definitively verified.
  - Other `OR`/`CI`/`p`/proportion errors (`17` items across `16` articles): `PMC10436788.1` (`0.99 [0.17–0.57]`), `PMC10422996.1` (`1135/4823 [25%]` vs `24%`, col sum `102%`), `PMC10354942.1` (`1.56 [0.9849–1.2801]`), `PMC10294341.1` (`18/46 [32.1%]` vs `39.1%`), `PMC10285109.1` (`2.04 [1.71–1.44]`), `PMC10297620.1` (`1.313 [1.313, 1.086]`), `PMC10795248.1` (`p=0657`), `PMC10252725.1` (`-0.17 [0.76, 0.43]`), `PMC10163641.1` (Constant `p=10.49`), `PMC10026007.1` (`2`: `3/8 [13%]`, `17/40 [39%]`), `PMC10267941.1` (`3193/7421 [43.9%]`), `PMC10093826.1` (`2.71 [2.22–2.31]`), `PMC9964183.1` (`1.79 [0.27–1.19]`), `PMC9916010.1` (`1.600 [1.000–1.123]`), `PMC9869023.1` (`2/40 [5.6%]`), and `PMC9936195.1` (`t=0.15, p=0.821`).
- **`adjacent_respiratory_or_allergy` (`11`) & `incidental_mention` (`2`) confirmed errors (`13` items):**
  - **`PMC9849224.1`** (*Nat Commun* 2023, `REV12500-74..75`, `adjacent_respiratory_or_allergy`, `affects_conclusion = unclear`): Table 2 prints `EMSY` (`rs11236795-T`) `OR=0.93` opposite `95% CI (1.06–1.14)` and `IL18RAP` (`rs56117144-C`) `OR=1.15` opposite `95% CI (0.76–0.87)`.
  - **`PMC9982823.1`** (*Lancet Public Health*, `incidental_mention`): Table 1 prints `1173/4282 (274%)` (missing middot for `27·4%`).
  - **`PMC10115382.1`** (`v=1|2`, unchanged in `.2`, `incidental_mention`): `Z=5.69` disagrees with `2.92/3.46=0.844`.
  - **`PMC10359970.1`** (`7` items in Table 3, incl. `71/84 [77.2%]`, `1/55 [6.7%]`, `RR=1.85 [1.87–2.7]`), **`PMC10304741.1`** (`1.019 [1.03–1.035]`), and **`PMC10288398.1`** (`8/32 [20%]`).

---

## 3. Parser False Positives (`18`), Benign (`6`), & Indeterminate (`6`) Findings

- **Parser false positives (`18`):** `PMC10532781.1` (`11` rows: PAH symbol `'P'` = phenanthrene concentration in `ng/mL` misread as `p`-value in Tables 5–6) and `PMC10413553.1` (`7` rows: Table 3 `95% CI` bounds misread as `p`-values; `R7` `0.201/0.0634=3.17` matches `t=3.17, p=0.002`).
- **Benign (`6`, all `direct_asthma`):** `PMC9990608.1` (`REV12500-59..64`): Tables 2 and 4 consistently apply whole-percent ceiling / double rounding (`247/270=91.48%→92%`, `2/31=6.45%→7%`, `36/267=13.48%→14%`, `116/267=43.45%→44%`, `22/142=15.49%→16%`, `11/97=11.34%→12%`, where `12+8+80=100%`).
- **Indeterminate (`6`):** `PMC10359970.1` (`4` rows with `+0.05 pp` plausible double rounding: `18.147%→18.2%`, `42.248%→42.3%`, `48.148%→48.2%`, `4.247%→4.3%`), `PMC10288398.1` (`12/65=18.46%` vs `19%`), and `PMC9936195.1` (`t=0.258`, `p~0.797` vs `0.794`).
