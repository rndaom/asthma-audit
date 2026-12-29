# Rechecking the network totals and estimates

29 December 2026 · [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13813792/) · [Workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13813792.1/12890_2026_4675_MOESM4_ESM.xls) · [Inputs](inputs.csv) · [Calculation](check.py)

The [first check](../README.md#checks-that-resolved-apparent-discrepancies) covered log rate ratios and standard errors on sheet 9 of item 447. We independently fitted the network from the reported ratios and interval limits. The results reproduce all seven [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13813792/#Tab4) rows and all 42 off-diagonal entries in [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC13813792/#Tab5) at the printed precision.

## Which total?

Summing the analysis counts marked for primary inclusion on sheet 10 gives 11,050. Rows 46 and 48 list the same 158-person control group and differ only in the source row number. Counting it once gives **10,892**, including 4,874 controls, as reported. Rows 10 and 12 stay separate because the article describes distinct matched control groups. Using randomized counts instead gives 11,019. The repeated row is a risk for reuse. These totals give no indication that the published result counted it twice.

## What reproduces?

The 20 primary contrasts have 19 study labels. Each compares one of six nodes with the common reference. Treating the contrasts as independent, we pooled log ratios by node with inverse-variance weights and a common between-study variance estimated by restricted maximum likelihood. We used normal limits for confidence intervals and a t multiplier with 14 degrees of freedom for prediction intervals.

- Sheet 4 gives Q = 48.1875 on 14 degrees of freedom and τ² = 0.062199. Cell B7, labelled `I_squared_percent`, stores 0.709468 as a fraction. This agrees with 70.9% in the article.
- The random-effects summaries and both fixed and random P-scores on sheets 1–3 agree within 0.000000003. All seven fitted scenarios on sheet 5 reproduce, including the fixed-effect fit and two substitutions. Replacing five contrasts using sheet 7 row 10 or 12 for the two alternatives to row 11 gives 10,893 or 10,892 participants respectively. The other three subsets lack two, three and four nodes respectively.
- Sheet 6 column G uses full normal quantiles. Sheet 9 column G uses 1.96 for 95% limits and the full quantile for 90% limits. The Methods give 1.96 and 1.645. Only the full quantiles reproduce Q to the stored precision apart from floating-point noise. All three choices give the same printed table entries.

One input deserves care. Sheet 9 H17:J17 gives 0.57 (0.32–0.92). Even allowing half a hundredth for rounding, the geometric midpoint is at most √(0.325 × 0.925) ≈ 0.5483, below 0.565. A log-symmetric interval cannot explain that triple. The workbook uses the reported point estimate and derives the standard error from interval width. An asymmetric source interval is possible. This check does not verify extraction from each trial, establish the interval method or evaluate treatment effects.

## Offline check

Run `python3 -IB check.py` here. Add `--workbook PATH` to check the frozen workbook using the repository's static reader. The file has an XLSX container despite the .xls suffix. No spreadsheet code runs.

Input rows refer to sheet 7. Study codes give the first matching row. Reference node 0 and alphabetically numbered nodes 1–6 keep the calculations independent of labels. Arm and control columns refer to sheet 10. Age codes A and P identify adult-only and pediatric subsets. The subgroup indicator comes from sheet 7 column Q.

The script compares table fingerprints without redistributing the tables. For Table 4, join the node code and printed fields after the treatment name with `|`. For Table 5, join row code, column code and printed cell the same way, omitting the diagonal. Preserve internal spaces, commas and dashes, sort lines within each table, join with LF without a final newline and take SHA-256 of the UTF-8 bytes.
