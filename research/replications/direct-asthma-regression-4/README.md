# direct-asthma-regression-4

Independent numerical replication of five sole-`v1` PMC asthma articles flagged in the direct full-text regression screen (`PMC1936296.1`, `PMC11140317.1`, `PMC12606916.1`, `PMC5872241.1`, `PMC5541452.1`). All five records had `0` overlap in `research/abstracts/` and `research/datasets/` at selection time.

## Files

- [check_direct_asthma_regression_4.py](check_direct_asthma_regression_4.py): standalone Python 3 standard-library script (`--out DIR`) that regenerates all three CSV outputs with no external file dependencies.
- [table_checks.csv](table_checks.csv): 117 row-level checks covering every flagged regression table plus adjacent contingency, correlation, and summary tables.
- [alternative_explanations.csv](alternative_explanations.csv): 11 tests of ordinary explanations (rounding, decimal shifts, sign drops, digit transpositions, repeated-measures clustering, and production typesetting).
- [notices_and_citations.csv](notices_and_citations.csv): PubMed `CommentsCorrections`, CrossRef `updated-by`/`update-to`, OpenAlex batch status, citing PMC XML retrieval counts, and downstream systematic-review/meta-analysis inspection.

## Reproduce

```bash
python3 -B check_direct_asthma_regression_4.py --out .
```

## Access date and sources

- Cached target `.1.xml` files verified against SHA-256 hashes in `research/fulltext/direct/files.csv`; `PMC5541452.1` archived peer-review PDFs (`reviewer_comments.pdf`, `132,391` bytes; `draft_revisions.pdf`, `1,032,510` bytes) retrieved from the PMC Open Access S3 bucket on 2026-12-28.
- PubMed E-utilities (`efetch`, `elink` `pubmed_pubmed_citedin`), CrossRef works API, and PMC OA S3 citing XMLs queried on 2026-12-28. No errata, expressions of concern, or retractions were present in PubMed or CrossRef for any of the five targets. OpenAlex single-batch DOI lookup returned HTTP `429` and was not retried.
- Across 32 unique citing PMIDs returned by PubMed `elink` (`2 + 2 + 0 + 14 + 14`), 31 carried PMCIDs; 29 citing `.1.xml` files returned HTTP `200`, 2 returned HTTP `404` (`PMC11288245`, `PMC7944353`; no conclusion drawn about availability outside `.1.xml`), and 1 had no PMCID (`PMID:36809416`, abstract inspected).

## Summary of findings

Across 117 checks: 67 `consistent_rounding`, 7 `consistent_n120`, 1 `inconsistent_se_p`, 35 `confirmed_discrepancy`, 4 `confirmed_discrepancy_typesetting`, and 3 `confirmed_discrepancy_author_manuscript`. Discrepancies are reported separately from intent; raw participant-level data and software logs were not archived for any of the five articles.

| Target | Queue flag | Checks | Discrepancies | Primary and additional findings |
| --- | --- | ---: | ---: | --- |
| `PMC1936296.1` (`PMID:18360623`, *Ther Clin Risk Manag* 2007) | `REV37500-017` (`beta_stat`) | 15 | 3 | Table 6 `CONSTANT` prints `SE = 0.03134`, yielding `coeff/SE = -16.796` vs printed `z = -1.68, P = 0.093`; `0.3134` yields `-1.680` (decimal-place shift). Additional: Table 2 `FREEDAYS` decrease to 160 prints value label `180`; Table 4 physician severity percents sum to `100.9%` (`19.9%` vs remaining `19.0%`). Table 5 (5 rows) and Table 7 WTP values (3 rows) are consistent within rounding. |
| `PMC11140317.1` (`PMID:38827874`, *Pak J Med Sci* 2024) | `REV10000-03` (`beta_exp`) | 43 | 2 | Table-II `Any serious allergic reactions` prints `B = 0.420`, `Exp(B) = 0.657 (0.193-2.235)`; `exp(-0.420) = 0.657 (0.193-2.237)` matches both printed OR/CI and Table-I direction (dropped minus sign). Additional: Table-I `Do doctors recommend` prints `chi2 = 130.747` vs recomputed `130.476` (digit transposition; `P < 0.0001` unchanged). Remaining 17 Table-II rows, 19 Table-I rows, and 5 Table-III rows are consistent. |
| `PMC12606916.1` (`PMID:41219993`, *Ital J Pediatr* 2025) | `REV2500-74` (`beta_exp`) | 21 | 15 | Table 6 `Age` prints `B = 0.383`, `OR = 0.612 [0.320, 6.719]`; `exp(0.383) = 1.467` and CI geometric mean `= 1.466` (`1/exp(0.383) = 0.682`, so `0.612` is not a simple reciprocal). Additional discrepancies across Tables 1, 2, 3, 5, 7, and 8 include `858` vs `875` row sum, duplicated percent `56.3%`, `p`-values pasted into 3 Table 2 CI point estimates, `280(445.1%)`, negative SD `-1.59`, dropped minus/decimal in Table 3, `12(0.65%)` repeated in Results prose (vs `12/153 = 7.84%`), Table 3 denominator `164`, Table 5 `0.213` repeated in 3 rows (vs `T4` difference `-2.81`), `Gamma = 0.125` in prose vs `0.186` in Table 7, and Table 8 footnote `OR = -.142, p = -0.114 p < 0.003`. |
| `PMC5872241.1` (`PMID:29599679`, *Postepy Dermatol Alergol* 2018) | `REV27500-023` (`ci_excludes_null`) | 23 | 15 | Table 3 `Absolute Treg count` (`beta = 0.41, 95% CI 0.23-0.50, P = 0.14`) and `PC20` (`beta = 0.28, 95% CI 0.12-0.32, P = 0.07`) both exclude `0` despite `P > 0.05`; 6 of 7 Table 3 CIs are asymmetric around `beta` (offset up to `-0.120`). In Table 2 (`n = 120` pooled repeated measures from 30 participants), 7 of 16 rows match naive Pearson `t`-test `p`-values at `n = 120`, while 9 rows diverge — including `Daily dietary vitamin D` (`r = 0.134, P = 0.043` vs `p(120) = 0.1445`, more significant than naive `n = 120` allows), `IFN-gamma` duplicating `TGF-beta` (`0.064`), and `PC20` (`r = 0.346, P = 0.453` vs `p(120) = 0.00011`). |
| `PMC5541452.1` (`PMID:28698345`, *BMJ Open* 2017) | `REV30000-043` (`ci_includes_null`) | 15 | 7 | Table 3 drops the minus sign on the upper CI bound in 4 rows (`Female`, `Urban`, `BMI`, `November-March`); archived `draft_revisions.pdf` (both R0 and R1) retains all 4 minus signs (`-0.91`, `-0.14`, `-0.03`, `-2.79`), indicating post-acceptance typesetting origin. By contrast, Table 1 `Deficiency Female 929 (37.45%)` (sum `88.65%`) and Table 6 inverted `Yes`/`No` labels for both atopic dermatitis and asthma (unadjusted and adjusted, with SEs labeled `mean±SD`) were already present in R0 and R1 of `draft_revisions.pdf`. Table 4 ordinal logistic ORs (5 rows) are internally consistent. |

## Downstream systematic reviews and meta-analyses

Five citing systematic reviews/meta-analyses were found in the fetched PMC XML set:

- `PMC8738458` (`PMID:34250574`, 2022 *Patient*) cites `PMC1936296.1` without reproducing Table 6 `CONSTANT` values.
- Four systematic reviews/meta-analyses cite `PMC5872241.1` (Batmaz et al. 2018):
  - `PMC12947299` (`PMID:41757663`, 2026 *Pediatr Pulmonol*) lists `n = 30`, transcribes Table 2 `P`-values verbatim (`0.031`, `0.038`, `0.041`, `0.034`, `0.072`, `0.064`), and includes the study in four meta-analyses (`FEV1%`, total IgE, eosinophils, IL-10). Forest plots are image-only in the XML, so the exact sample size/weight passed to each pooled estimate was not verified here.
  - `PMC10553772` (`PMID:37787360`, 2023 *Lung India*) extracts `r = 0.483, P = 0.031` with `n = 30`.
  - `PMC6781357` (`PMID:31590675`, 2019 *Respir Res*) extracts `r = 0.483` (FEV1%) and `r = 0.498` (ACT) alongside `n = 30`.
  - `PMC11423515` (`PMID:39322954`, 2024 *Respir Res*) extracts directional findings and assigns low risk of bias.

No flagged values from `PMC11140317.1` or `PMC5541452.1` appeared in their fetched citing XMLs, and `PMC12606916.1` had `0` PubMed `elink` citing records at lookup time.

## Limitations

- Published aggregate tables and archived peer-review PDFs (available only for `PMC5541452.1`) cannot establish why an undocumented software/data discrepancy occurred (e.g., `PMC12606916.1` Table 6 `Age OR = 0.612`, `PMC5872241.1` Table 2 and Table 3 mismatches).
- OpenAlex returned HTTP `429` on the single batch DOI request; citation checks rely on PubMed `elink` and CrossRef counts.
- `PMC11288245` and `PMC7944353` (citing `PMC5872241.1`) returned HTTP `404` on `.1.xml` S3 lookup, and `PMID:36809416` had no PMCID; only PubMed abstracts were checked for those three citing papers.
- Forest plot images in `PMC12947299` were not extracted from XML, so exact pooling weights for Batmaz et al. 2018 remain unchecked.
