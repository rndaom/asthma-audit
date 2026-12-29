# Antibody counts in a mepolizumab review

[Table 2 of the review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9293125/#all15056-tbl-0002) gives **1/346 (8%)** for COLUMBA, an asthma extension study. The [trial registry, result 13](https://clinicaltrials.gov/study/NCT01691859?tab=results), reports **27 of 346** positive for binding antibodies, or 7.80%. The percentage in the review agrees with that result. The printed numerator understates the count by 26.

The [trial report](https://doi.org/10.1016/j.jaci.2018.09.033) separates one positive result among 341 people at baseline from 27 among 346 after baseline (Results, immunogenicity, PDF page 7). The review may have combined the baseline count with the later denominator and percentage. A transcription error could also account for the cell. The registry lists 347 participants overall and separately reports zero positive neutralizing antibody results among 27 tested. These are different denominators and endpoints.

## Checking the rest of the row

Two [initial flags](../../fulltext/review-17500/adjudications.csv) concerned COLUMBA and METREX (REV17500-59 and 60). Checking all 14 treatment columns in XML row 12 identified two more percentage conflicts. Neither additional cell prints a tested denominator. Even if everyone in the arm was tested, the percentage would exceed the stated limit. Any smaller tested group would increase it.

| Trial and column | Review | Comparison |
|---|---|---|
| 200622, active treatment, column 7 | 1 (under 1%) | At least 1/54 = 1.85%. The [EMA assessment, page 117](https://www.ema.europa.eu/en/documents/variation-report/nucala-h-c-003860-ii-0037-epar-assessment-report-variation_en.pdf#page=117) reports 1/53 (1.89%) after baseline and 1/54 positive only at baseline. |
| SYNAPSE, placebo, column 10 | 3 (under 1%) | At least 3/201 = 1.49%. [EMA Table 45, page 111](https://www.ema.europa.eu/en/documents/variation-report/nucala-h-c-003860-ii-0035-epar-assessment-report-variation_en.pdf#page=111) lists 4/187 (2.14%) for the highest post-baseline result in study 205687. The reason for the count difference remains unresolved. |
| METREX, placebo, column 12 | 2/395 (2%) | 0.51%. The [trial report, Safety](https://doi.org/10.1056/NEJMoa1708208) gives the same fraction and less than 1%. It also reports 14/395 in the active arm, consistent with the review's 4%. |

For SYNAPSE the EMA table gives 6/196 in the active arm, consistent with 3%. The combined totals across two studies on that page do not describe SYNAPSE alone. A different visit or definition of positivity could explain the placebo count of three. The [primary SYNAPSE report](https://doi.org/10.1016/S2213-2600(21)00097-7) and its supplement were not verified for that distinction.

The METREX heading restricts the population to the eosinophilic subgroup (233 and 229 participants). Both antibody denominators of 395 exceed those subgroup sizes. The original report describes larger overall groups of 417 and 419. Its 395 per arm can fit the larger groups. Those rates cannot be assigned to the subgroup from this table. METREX and METREO concern COPD. Study 200622 and SYNAPSE also concern other indications. These comparisons address the accuracy of the summary row and do not estimate clinical effects.

## Scope and reproduction

Checked 29 December 2026 UTC. The [version inventory](../../discovery/pmc/versions.csv) lists version 1 for PMC9293125. Crossref searches using the updates filter for the review, COLUMBA and METREX report DOIs returned no linked notices on that date. Unlinked changes remain possible. The journal sites returned HTTP 403 on direct retrieval of the two trial reports. The specific published passages were available in indexed publisher extracts. The registry and both EMA reports were accessible directly.

[All 14 calculations](cells.csv) use the printed fraction where present. Otherwise the column total supplies a maximum denominator and a minimum percentage. Whole percentages use nearest-integer rounding. A zero without a printed percentage has no percentage comparison. Seven cells were compatible under this check, three gave counts alone and four conflicted. Compatibility with a header denominator does not establish how many people were tested. Comparator columns are separate transcriptions from the sources above, including the three METREO fractions in the same Safety section. Blank comparators indicate no external count used.

Run `python -B research/replications/mepolizumab-antibodies/check.py --out cells.csv` from the repository root and compare with the linked CSV. Add `--online` to verify the [review XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC9293125.1/PMC9293125.1.xml) against the recorded hash, column totals and row cells, and to verify both COLUMBA outcome 13 counts. The article passages and EMA tables require manual comparison.
