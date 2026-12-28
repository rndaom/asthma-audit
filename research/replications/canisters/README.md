# Annual reliever inhaler prescriptions in Korea

**The published averages fall below the minimum possible in all 11 years.** This holds both for everyone in the annual asthma sample and for those prescribed at least one canister. The values line up with the numbers assigned to six categories. We cannot tell how the authors calculated them without the analysis code.

[Check a year interactively](canisters.html) · [Annual counts](reported.csv) · [All 22 comparisons](bounds.csv) · [Later citations](../canister-citations/README.md)

[Lee et al., 2021](https://doi.org/10.4168/aair.2021.13.6.945) studied short-acting beta agonist (SABA) prescriptions using Korean insurance records. The [abstract](https://pubmed.ncbi.nlm.nih.gov/34734512/) reports 0.15–0.22 canisters per person per year overall and 1.93–2.05 among people prescribed SABA. The [Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8569021/) and [supplementary Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8569021.1/aair-13-945-s001.xls) extend that second range to 2.07 in 2007. Both versions conflict with the counts.

## One year by hand

The row for 2002 places 15,661 people into six groups. Excluding 14,497 people with zero prescriptions leaves 1,164 users. Assign everyone the smallest count permitted in their group.

| Canisters per person | People | Minimum canisters | Points if groups are numbered 0 to 5 |
|---|---:|---:|---:|
| 0 | 14,497 | 0 | 0 |
| 1 | 615 | 615 | 615 |
| 2 | 171 | 342 | 342 |
| 3–6 | 184 | 552 | 552 |
| 7–12 | 96 | 672 | 384 |
| 13 or more | 98 | 1,274 | 490 |
| Total | 15,661 | 3,455 | 2,383 |

At least 3,455 canisters divided by 1,164 users gives **at least 2.968 per user**. The reported 2.05, even allowing rounding to the nearest hundredth, would permit at most 2,392 whole canisters. The difference is at least 1,063. The same count divided by the full sample gives at least 0.2206, above the reported 0.15.

Replace 7–12 by category number 4 and 13 or more by 5. The sum becomes 2,383 points. Dividing by 1,164 gives 2.0473, which rounds to the published 2.05. Dividing by 15,661 gives 0.1522, which rounds to the published 0.15.

## What repeats across years

- The six frequencies sum to the printed total every year. All 66 printed percentages agree within rounding. The six headers and the labels in columns J and K identify the quantities being compared.
- The lowest possible annual means range from **2.657 to 2.968** among users and **0.221 to 0.305** overall. Each of the 22 reported means falls below its own year's minimum, even at the upper rounding limit. The data do not set a finite maximum for the last group.
- All 22 reported standard deviations also fall below the smallest possible spread of ordinary counts. For these rows, assigning the minimum count within each group minimizes both the average and the spread. Every minimum average is below three. Only values starting at three or higher can increase. Increasing those values adds a nonnegative variance and a nonnegative covariance term to the original variance. The argument holds for both sample and population standard deviations.
- Numbering the categories 0, 1, 2, 3, 4 and 5 reproduces **22 of 22 means and 21 of 22 standard deviations** at the published precision. Both standard-deviation conventions give the same match count. The sole exception is the 2010 overall spread in J12, printed as 0.67 versus about 0.683. This numerical pattern is compatible with averaging group codes. It does not establish how the discrepancy arose.
- The annual counts of people prescribed at least three canisters give 2.41%–3.52% of the annual asthma sample. This agrees with the rounded range in Results and the pattern in [Figure 1B](https://pmc-oa-opendata.s3.amazonaws.com/PMC8569021.1/aair-13-945-g001.jpg). Those categories can be counted directly without estimating a mean. We did not reconstruct the mortality analysis.

## Limits and importance

The calculation assumes ordinary, unweighted averages over the people counted in the same row. Table S1 labels the prevalence column as age and sex adjusted. It gives no comparable specification for the canister means. Different weights, a different population, changes in units, mistaken headers or transcription would require clarification. The paper counts prescriptions. The quantity used by each person is unknown. Annual samples may overlap across years.

The Discussion compares about two canisters in Korean users to 1.6 in Germany and 4.2 in the United Kingdom. [Reference 9, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7089727/#Tab3) labels its comparison as overall use, includes 0–2 as a category and restricts Germany to a general-practice sample. The underlying populations would need to be aligned. Even assuming comparable populations, the open-ended last group prevents us from concluding where the actual Korean mean sits relative to 4.2.

The [citation check](../canister-citations/citations_audit.csv) found seven candidate citing works. None of the four readable articles repeated the contested averages. Three could not be verified in full. No linked correction was located in the sources checked on 28 December 2026. That does not establish priority of discovery or exclude a correction elsewhere.

## Reproduction

Run `python -B research/replications/canisters/check.py` to reproduce [bounds.csv](bounds.csv) from [reported.csv](reported.csv). Add `--xls /path/to/aair-13-945-s001.xls` to verify the original workbook using two separate static readers, the six category labels, all 66 percentages, all counts and the original means and dispersions. The checked workbook had no formula cells. Its SHA-256 was `f5e2649c3f752cf021903221933cba1d327514441b789fae94e59c92c13fd949`. The comparison uses exact rational numbers for frequencies, variances and rounding intervals. The first flag came from [item 351](../../supplements/null-checks/README.md) after the original spreadsheet pass found no eligible comparison.
