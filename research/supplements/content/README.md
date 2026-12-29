# Aggregate supplements, first 100 candidates

On December 28, 2026, the first 100 table candidates in local PMC listing order covered 36 articles. Four attachments from three papers could be verified as group summaries or published study assessments before opening. The clearest issue was a likely switch between a category and its complement in an asthma subgroup comparison. No inference about intent or a treatment effect is supported.

Follow-up checks for the severe asthma paper cover [annual event counts in item 23](event-counts/README.md) and [regression rounding in item 24](regression/README.md). The [inventory totals](../README.md) include these checks. The original pilot results below are unchanged.

## Group labels change the result in a severe asthma paper

A [2022 paper on subsequent use of biologics or bronchial thermoplasty](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/) compared 92 people receiving neither treatment against a combined group of 15. [Supplementary Table 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9066086.1/apa-12-e13-s001.xls) splits the latter into nine receiving biologics and six receiving bronchial thermoplasty. The methods specify Fisher's exact test for categorical comparisons. The [October 2022 erratum](https://pmc.ncbi.nlm.nih.gov/articles/PMC9669461/) addresses the name of a professional society. It leaves the following counts unresolved.

**Nonatopic status, cells B3:G3.** [Article Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/#T1) reports 27 of 92 in the untreated comparison group and 7 of 15 overall in the treated group. The supplement instead has 8 of 9 and 0 of 6 in the two treatment subgroups, totaling eight. The following reconstruction changes only those two subgroup labels from one category to its complement.

| Reading | Neither vs biologics | Neither vs thermoplasty | Biologics vs thermoplasty |
|---|---:|---:|---:|
| Published p | 0.44 | 0.001 | 0.001 |
| Printed counts 27, 8, 0 | 0.000778 | 0.183218 | 0.001399 |
| Candidate counts 27, 1, 6 | 0.438032 | 0.001052 | 0.001399 |

The candidate counts reconcile both the total and all three p-values at displayed precision. They would also reverse which subgroup had the higher proportion of nonatopic patients. The last comparison is unchanged when both subgroup labels are inverted. The aggregate evidence favors a coding or transcription explanation, but the original coding key and analysis output are needed to confirm it.

**High eosinophil count, cells B16:G16.** The supplement shows 5 of 9 as 66.7%. Five of nine is 55.6%. The [article’s Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/#T2) gives 6 of 15, and the thermoplasty group has zero. Six of nine resolves both discrepancies and gives p = 0.01282 against 22 of 92, compared with 0.05490 using five. The printed p = 0.012 remains slightly below the usual rounding of 0.01282 to 0.013. The biologics versus thermoplasty p-value becomes 0.02777, consistent with the printed 0.028. This is a sensitivity analysis, not a correction to the underlying data.

**Exacerbations, cell F13.** For at least two exacerbations per year, the reported comparison of 6 of 92 against 3 of 6 gives p = 0.00954 instead of 0.001. Both are below 0.05. [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/#T3) supports the three cases. The analysis concerns baseline characteristics of treatment groups and cannot show that either treatment improved asthma.

Across the nine categorical rows, 22 of 27 two-sided Fisher comparisons match the displayed precision or inequality. [All checks](subgroup-checks.csv) give denominators in the order 92, 9 and 6. Comparisons A, B and C follow the column order above. A second implementation using a recurrence for conditional probabilities agreed with the combinatorial method for every comparison. Individual observations were unavailable and were not sought.

## Scope and negative checks

[Candidate list](candidates.csv) and [file dispositions](triage.csv) join by one-based candidate row, excluding the header. Candidates came from the [metadata inventory](../README.md), which prioritizes linked corrections and attachments. The sample cannot estimate error prevalence.

- Fifty-one candidates were outside scope due to genetic or related molecular data concerns, ten had possible raw or case-level data, two described reagents or code lists, and 33 lacked positive confirmation of aggregate scope. Those 96 files were not opened.
- The four reviewed workbooks were [subgroup comparisons](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/#S1), [regression models](https://pmc.ncbi.nlm.nih.gov/articles/PMC9066086/#S2), [study quality assessments](https://pmc.ncbi.nlm.nih.gov/articles/PMC11811667/) and [food frequencies by pollen sensitization](https://pmc.ncbi.nlm.nih.gov/articles/PMC6182195/#S1). In the food table all 25 directly displayed count and percentage pairs in rows 4–10 agree within 0.05 percentage points. Tied foods in footnotes were excluded.
- For each sheet, the first of rows 1–3 containing at least three text cells provided a header signature using column positions and normalized text. No such signature repeated. Eleven horizontal or vertical windows of eight adjacent literal numbers with six or more distinct values had no exact repeats. Text-formatted summaries, formulas and empty cells break numeric runs.
- No eligible run reached 30 values. The planned six-seed comparison could not assess these workbooks. It would compare the first 30 draws of Python random seeds 42, 99, 77, 55, 23 and 31 against each eligible window using absolute Pearson correlation above 0.95. Any future match needs a check for simulation, demonstration or resampling before interpretation. Short aggregate tables have too little information to rule out constructed data.

## Reproduction

Use Python 3.10 or newer from this directory. The frozen CSV is the input. To recreate the candidate selection in a fresh directory, `snapshot.py` requires the parent inventory checkpoint and existing index metadata pages. Its order depends on the live checkpoint. The optional `captions.py` reads selected supplementary captions from PMC article XML. No new Europe PMC search is required.

```sh
python download.py
python check.py
python test_check.py
```

The download allowlist contains four versioned public object keys. Only those attachments are fetched into ignored local scratch storage. The check verifies file digests and reads literal cells with a limited static parser. It never launches office software, follows workbook links, runs formulas, uses formula caches or executes macros. The parser is intended only for these pinned files. Four tests cover formula exclusion, broken numeric runs and a positive seed control, the independent recurrence for the 27 comparisons, and a subgroup sensitivity calculation.
