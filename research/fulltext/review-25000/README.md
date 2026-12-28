# Full-Text Numerical Audit Review (Rows `25001..27500`: `26` Articles, `98` Items)

Check date: `2026-12-28`
Input: 1-based data rows **`25001..27500`** of committed [`../direct/files.csv`](../direct/files.csv) matched against [`../direct/candidates.csv`](../direct/candidates.csv) → **26** unique flagged documents containing **98** exact candidates (**97** `flags` + **1** `pairs`).
Deliverables: [`adjudications.csv`](adjudications.csv) (**98** rows, `REV25000-001`..`REV25000-098`, exact **25** columns matching `review-2500`–`review-22500`; `26/26` S3 OA `.1` XMLs **`sha256_verified = true`**; exact `98/98` closure; `0` scripts or raw XMLs outside local cache; `0` patient-identifying data).

---

## 1. Verdict Summary (`98` Items across `26` Articles)

| Verdict | Items | Asthma Relevance Breakdown |
| --- | ---: | --- |
| `confirmed_numerical_or_table_error` | **47** | `28` `direct_asthma`, `13` `adjacent_respiratory_or_allergy`, `6` `non_asthma_broad` |
| `parser_false_positive_column_or_unit_mismatch` | **27** | `24` `direct_asthma`, `3` `adjacent_respiratory_or_allergy` |
| `benign_explanation_weighted_or_denominator_or_rounding` | **24** | `24` `direct_asthma` |
| `indeterminate_requires_raw_data_or_source` | **0** | `0` |
| **Total** | **98** | Exact `98 / 98` closure (`97` `flags` + `1` `pairs`) |

**Document, version, notice & overlap status (`26 / 26` articles):**
- Unique documents by relevance: `17` `direct_asthma`, `5` `non_asthma_broad`, `4` `adjacent_respiratory_or_allergy`; **17 / 26** documents carry at least one `confirmed_numerical_or_table_error`.
- **PMC version inventory (`26 / 26`):** All **26 / 26** appear in [`../../discovery/pmc/versions.csv`](../../discovery/pmc/versions.csv) as **`versions = 1`** (`0` unlisted `.1` omissions) and **0 / 26** appear in [`../../discovery/pmc/current.csv`](../../discovery/pmc/current.csv). *(Sole `v1` in PMC discovery is not separate proof against unindexed publisher updates.)*
- **PubMed / Crossref notices:** **1 / 26** carries a linked notice: **`PMC7034048.1`** (`ErratumIn PMID:33385075`, `10.1016/j.fawpar.2020.e00105`, `2020-12-15`, COI statement only; does not address Table 2). **0 / 26** others carry notices in this snapshot.
- **Cross-track overlaps:** `0` prior overlaps in `research/{abstracts,replications,clinical,notices}/`.

---

## 2. Highlighted Confirmed Errors (`47` Items across `17` Articles)

- **High-impact (`affects_conclusion = yes`, `5` items in `PMC7027329.1`, `direct_asthma`, Table V):**
  - `Course of disease` (`B=2.543, SE=0.043`): `exp(B)=12.718` vs printed `Exp(B)=12.621`; `(B/SE)^2=3,497.48` vs printed `Wald=12.542, p=0.012`.
  - `Inflammatory phenotype` (`B=3.684, SE=0.097`): `exp(B)=39.805` vs printed `Exp(B)=35.242`; `(B/SE)^2=1,442.43` vs printed `Wald=14.684, p=0.011`.
  - `MEG3` (`B=1.492, SE=0.687`): `Wald=4.732, p=0.030` agree, but `exp(B)=4.446` (and CI geometric mean `4.373`) disagrees with printed `Exp(B)=7.862`. All `12` flagged cells in Table V fail standard logistic identities.
- **Additional multi-flag confirmed errors:**
  - **`PMC6769027.1`** (`10`, `adjacent_respiratory_or_allergy`): Tables 1 and 3 print `/374` (`187/374 [49.87%]`) and `/227` (all `8` CXR rows), matching `/375` and `/228` to `<= 0.004 pp` without missing-case footnotes, plus `7/160 (2.38%)` vs `4.38%`.
  - **`PMC7035747.1`** (`6`, `direct_asthma`, Tables 5–6): all `6` lower `95% CI` bounds exceed the point estimate (`0.294 [0.43–2.599]`, `0.877 [.95–8.098]`, `0.308 [0.87–1.095]`, `0.501 [0.63–3.959]`, `0.751 [0.92–6.104]`, `0.168 [0.41–0.687]*`).
  - **`PMC6875483.1`** (`3`), **`PMC6784440.1`** (`2`: `94.0 [0.64–1.38]`, `26.1 [0.43–3.70]`), **`PMC6796779.1`** (`2`), **`PMC6688117.1`** (`2`).
- **Single-item errors (`10`):** `PMC6857318.1` (`OR=1.443` vs `exp(0.360)=1.433`, CI midpoint `1.4335`), `PMC6875481.1` (`9/19 [52.6%]` complement of `47.4%`), `PMC6879037.1` (`B=1.568, SE=0.267` vs `t=2.132, p=0.037*`), `PMC6896598.1` (`174/327 [53.3%]` vs `53.21%`), `PMC6909259.1` (`0.02 [0.18–0.3]`), `PMC6937028.1` (`8/176 [4.3%]`), `PMC6971247.1` (`0.89 [0.86–0.83]`), `PMC7034048.1` (`17/63 [29%]`, COI-only erratum `PMID:33385075`), `PMC7062758.1` (`27/48 [56.63%]`), and `PMC7196936.1` (`15 [76; 106]`, omitted minus sign on `-76`).

---

## 3. Claims Requiring Alternative Interpretations (Conditional Hypotheses)

Without raw datasets or original software output, the following explanations remain plausible **hypotheses** rather than established causes:

- **`PMC7035747.1` (`6` rows):** Computing `OR^2 / UCL` yields `0.033`, `0.095`, `0.087`, `0.063`, `0.092`, and `0.041` — consistent with a dropped leading `'0'` after the decimal in the lower `95% CI` bounds (`0.43→0.043`, `.95→0.095`, `0.87→0.087`, `0.63→0.063`, `0.92→0.092`, `0.41→0.041`).
- **`PMC6784440.1` (`2` rows):** `94.0` and `26.1` match CI geometric means `0.940` and `1.261`, consistent with bidirectional/digit-order reversal in the `aOR` column.
- **`PMC6769027.1` (`10` rows):** Footnotes list abbreviations only; off-by-1 denominator printing (`/374` vs `/375`, `/227` vs `/228`) could reflect either an unstated single missing observation in the denominator or a transcription error.
- **`PMC6879037.1` (`1` row):** `t=2.132` agrees with `P=0.037*` (`df=60..68`), so the discrepancy with `1.568 / 0.267 = 5.873` could reflect a misprinted `SE`, misprinted coefficient, or an unstated alternative model.
- **`PMC6857318.1` (`1` row) & `PMC6896598.1` (`1` row):** `1.443` vs `exp(0.360)=1.433` lies outside rounding half-ULP (plausible digit transposition); `174/327=53.21%` vs `53.3%` matches `174/326=53.37%` (unconfirmed missing observation vs rounding error).
- **`PMC6688117.1` (`2` rows):** Minor `B` vs `OR`/`Wald` gaps (`exp(-0.37)=0.691` vs `0.71`; `exp(0.48)=1.616` vs `1.64`) could reflect unrounded coefficients or transcription errors.

---

## 4. Parser False Positives (`27`) & Benign Findings (`24`)

- **Parser false positives (`27`):** **`PMC6390374.1`** (`12` binary `a/(a+b)` / `b/(a+b)` splits, some integer-truncated), **`PMC6926362.1`** (`10` AMAZES Table 4 `events / n (%) people` matching `/96` or `/115`), **`PMC6774003.1`** (`3` combined `Asthma/COPD` counts `(a+b)/N`), **`PMC7014554.1`** (`1` dual-count `38/29` matching `38/176=21.6%`), and **`PMC6815992.1`** (`1` `t_pairs`: Pearson `χ²(1)=0.077`, exact `p=0.7814`, under a `t` column header).
- **Benign (`24`, all `direct_asthma`):** **`PMC6983494.1`** (`12` complete-case denominators `/17` and `/51` matching every `%` to `1` dp despite headers `/22` and `/54`), **`PMC6458613.1`** (`10` Tables 5–6 upper-to-lower CI ordering centered on exact point estimates), **`PMC6756272.1`** (`1/22=4.5455%→4.55%→4.6%` double-round), and **`PMC7073380.1`** (`36/880 [3.9%]` matching total cohort `36/916=3.93%`).
