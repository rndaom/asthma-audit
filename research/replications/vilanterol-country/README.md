# Country counts in the vilanterol trial

[Lötvall et al. (2014)](https://doi.org/10.1186/1477-5751-13-9) report 347 randomized participants. The country headers in [Additional file 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC4055937.1/1477-5751-13-9-S1.xlsx), B4–F4, sum to 397. Holding the other countries fixed gives **66 for Poland** from 347 − 32 − 123 − 55 − 71. Cell D4 prints 116. The 34 women in D6 account for 51.52% of 66 and 29.31% of 116. The workbook prints 52%. The five female counts sum to 204, matching Table 1.

## What the registers count

- [US results, Participant Flow](https://clinicaltrials.gov/study/NCT01181895?tab=results) give 116 + 115 + 116 starters, 99 + 101 + 98 completers and one additional nonrandomized person treated in error. This explains enrollment of 348 and an intent-to-treat population of 347. Figure 1 on p. 3 of the [article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC4055937.1/PMC4055937.1.pdf) also excludes that person. The US baseline totals of 204 women and mean age 41.3 years (SD 17.06) match Table 1.
- [EU results, recruitment and baseline note 1](https://www.clinicaltrialsregister.eu/ctr-search/trial/2010-020412-11/results) give country counts of 65, 173, 110, 88 and 147 in workbook order. These sum to 583 screened, including 110 in Poland. The printed 116 exceeds even that Polish count if the country definitions agree. The EU table does not directly confirm 66 randomized. Article Table 3 gives 59 for Poland at week 12, a later assessment.
- The [US pre-assignment text](https://clinicaltrials.gov/api/v2/studies/NCT01181895) describes 298 as receiving at least one dose. The EU pre-assignment text describes 298 as completing. Both mention eight weeks there, although the arm descriptions and the article specify 12 weeks. The article defines the analyzed population as randomized and dosed (p. 7) and uses 347. The structured completion counts support 298 completions. The pre-assignment descriptions alone cannot settle dosing.

## Do the continuous measurements support 66?

The [initial screen](../../supplements/batch8000/flags.csv) checked the header and female percentage. Here the country summaries are pooled using both Polish counts, assuming each row includes all listed participants.

| Workbook row | Mean with 116 | Mean with 66 | Printed mean | SD with 66 | Printed SD |
|---|---:|---:|---:|---:|---:|
| 5, age (years) | 42.063 | 41.294 | 41.3 | 17.046 | 17.06 |
| 7, screening FEV₁ (mL) | 2,147.332 | 2,139.167 | 2,139 | 626.472 | 626.2 |
| 8, percent predicted | 66.118 | 66.120 | 66.1 | 12.504 | 12.50 |
| 9, percent reversibility | 27.709 | 28.070 | 28.1 | 15.646 | 15.67 |
| 10, absolute reversibility (mL) | 580.430 | 586.674 | 587.2 | 350.210 | 350.84 |
| 11, baseline FEV₁ (mL) | 2,242.015 | 2,228.184 | 2,229 | 637.936 | 637.9 |

With 66, five means lie within rounding limits, compared with one using 116. Each country mean and the printed overall mean can vary by half their last displayed unit. The sample variance adds within-country sums of squares to the between-country sum and divides by total N minus one. Allowing every pairwise mean difference and every SD to vary over their rounding ranges gives conservative outer bounds. With 66, the SD bounds still exclude the printed values in rows 7, 9 and 10.

Missing measurements could matter. For row 10, hypothetical counts of 32, 122, 64, 54 and 71 give 587.20087 mL (SD 350.83984), reproducing both printed summaries with four fewer observations. Actual row denominators are unavailable here. A country header transcription error is plausible, but the randomized counts by country and the numbers with each measurement are needed for confirmation. The discrepancy concerns baseline reporting. This calculation does not re-estimate the treatment comparison.

Checked the workbook, paper and registers on 29 December 2026 UTC. No linked correction appeared in the [Europe PMC record](https://europepmc.org/article/MED/24928338) or [Crossref update query](https://api.crossref.org/works?filter=updates:10.1186/1477-5751-13-9) checked that day.

Run `python -B check.py` from this directory. Append the path to Additional file 1 to verify the digest and source values with the repository's static cell reader.
