# Age variation among former smokers in a chronic cough study

[Lai et al. (2019)](https://doi.org/10.4168/aair.2019.11.6.871) compare 883 men with chronic cough and the 270 of them with a cough sensitivity measurement. In [Supplementary Table S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC6761072.1/aair-11-871-s004.xls), row 5, the age SD is 4.0 years for all 151 former smokers and 14.4 for the subset of 39. A subset can have a larger SD. **Here its variation alone exceeds the full group's available sum of squares.**

The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC6761072/) identifies the male groups in Results, in the paragraph citing S4. Table 2 independently gives 522 + 133 = 655 never smokers, 91 + 60 = 151 former smokers and 62 + 15 = 77 current smokers. Those counts agree with S4 column B. Column C sums to 213 + 39 + 18 = 270.

## Testing a common age measurement

For sample SDs, the sum of squared deviations from the mean equals (n − 1) × SD². The subset's deviations from its own mean are the smallest possible sum for those 39 ages. Using the full group's mean can only increase that sum. Allowing ±0.05 years for rounding in E5 and F5 gives these limits.

| Group | Calculation | Sum of squares (years²) |
|---|---|---:|
| Subset minimum | 38 × 14.35² | 7,825.055 |
| Full group maximum | 150 × 4.05² | 2,460.375 |

The full SD must be at least 7.22 years even before accounting for the other men or differences in means. This assumes the same ages, smoking classifications and complete measurements for the counts shown. Different visits, missing age values or a different subset definition would require separate denominators.

Pooling S4 rows 4–6 with within-group and between-group sums of squares gives age 40.75 years with SD 11.95. Table 1 and [S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC6761072.1/aair-11-871-s002.xls) (B6) give 40.8 and 13.2. Substituting 14.0 for 4.0 gives SD 13.17, which rounds to 13.2. A missing digit is one possible explanation. The original subgroup summary would be needed to confirm it.

## Healthy volunteers

S2 D3–D4 report 32 women among 68 volunteers as 49.2%. Results repeats both counts. They give 47.06%. Using 65 would reproduce 49.2%, but the 29 younger men in D8 represent 80.6% of 36, consistent with 68 − 32. A separate denominator for D4 is unspecified.

## Do the comparison groups overlap?

For the S2 sex comparison, entering all patients, the measured subset and volunteers as three independent rows gives Pearson P = 0.64149, matching the printed 0.641. Using the patients outside the subset as the first row gives 0.5118. For S4 smoking categories, treating all men and the measured men as independent gives P = 0.2790, as printed. Comparing the remaining men with the measured men gives 0.0978. Both tests have two degrees of freedom.

The first calculations count the measured patients twice. Ordinary independent-group tests would be inappropriate for that overlap. The numerical matches suggest how these values may have arisen. The analysis commands would be needed to confirm the procedure. The disjoint comparisons address different groups and both P values remain above 0.05.

These checks address sample description. The cohort includes multiple causes of chronic cough. Neither check estimates an asthma-specific effect or reanalyzes the sensitivity outcome.

Checked the [article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC6761072.1/PMC6761072.1.xml) and the [two prior flags](../../supplements/batch14000/flags.csv) against the workbooks on 29 December 2026 UTC. No linked correction appeared in the [Europe PMC record](https://europepmc.org/article/MED/31552721) or [Crossref update query](https://api.crossref.org/works?filter=updates:10.4168/aair.2019.11.6.871) checked that day.

Run `python -B check.py` here. To verify the source digests and literal cells, append the paths to S2 and S4 in that order.
