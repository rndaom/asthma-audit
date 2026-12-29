# The person-time denominator in a Finnish asthma cohort

[Lemmetyinen et al. (2024)](https://doi.org/10.1136/bmjresp-2023-001959) compared the occurrence of other diagnoses in adults with and without asthma. **All 58 group rates in Tables 2 and 3 require more follow-up than the entire cohort could have supplied at the printed unit.** This is a check of the absolute rates. The adjusted hazard ratios compare groups and do not change merely because a common rate unit changes.

## One row shows the problem

For ischaemic heart disease, [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10941122/) gives 240 events in the asthma group at a rate of 12.50 per 10,000 person-years. A person-year is one year of follow-up for one participant. The printed combination requires 240 × 10,000 / 12.50 = **192,000 person-years**.

- The Methods give a follow-up window from January 1998 through December 2013. Table 1 lists 1,394 participants with asthma and 2,398 without.
- Give **all 4,958 people** in the larger starting population, including the comparison group, 17 complete years each. That includes 1997 and ignores losses and time before eligibility. Even this deliberately generous ceiling is 84,286 person-years.
- Across all 58 entries the smallest implied exposure, after allowing for rounding of the rates, exceeds 188,319 person-years. Each entry fails separately. There is no need to add person-time across diseases.

This calculation assumes the displayed rates use the events alongside them and actual follow-up in the described population. We found no definition of a weighted or external population rate that would supply a different denominator.

## What could explain it?

The first time entry for that heart disease row is 19.19. In thousands of person-years, that is 19,190 years, or about 13.8 years per participant with asthma. The rate would be about 12.5 per **1,000** person-years. The column headings in both tables specify 10,000. The same discrepancy appears in the [dissertation](https://helda.helsinki.fi/server/api/core/bitstreams/9eab7a09-343a-44ef-a124-df524ed89317/content#page=53), Study II, Tables 7 and 8, printed pages 41–42.

A factor of ten is plausible. The underlying time records are unavailable, so we cannot certify a replacement unit. At a scale of 1,000, adding the two groups within each diagnosis and dividing by 3,792 gives means ranging from 13.99 to 15.28 years. The Results report 14.2 to 15.1 years. These ranges do not reconcile on a fixed denominator even with rounding. Eligibility, censoring and the distinction between observation time and time at risk matter here.

The arithmetic of the printed entries is a separate question.

- For 57 of 58 rows, events divided by the first time column can reproduce the rate with rounding. The asthma pneumonia row gives 255 / 19.60 = 13.0102 against 13.00. The quotient still exceeds 13.005 at the upper time rounding limit.
- Table 3 gives 3.86 with limits 3.24–3.39 for the comparison group in the prostate hyperplasia row. Its point estimate exceeds the upper limit. A central Poisson interval for 139 events over 36.05 time units gives roughly 3.24–4.55.
- In a sensitivity check, 55 rows admit a single rounded time that fits both the rate and its two limits under a central Poisson interval. The three exceptions are hearing loss and pneumonia in the asthma group and the prostate hyperplasia row above. This interval method is a diagnostic assumption. The paper does not specify it for these rates.

## What the correction changed

The [October 2024 notice](https://bmjopenrespres.bmj.com/content/11/1/e001959corr1) identifies text and two tables without listing the changed values. We compared the [earlier university copy](https://trepo.tuni.fi/bitstream/handle/10024/211154/e001959.full-2.pdf?isAllowed=y&sequence=1) with the [revised PDF archived at PMC](https://pmc-oa-opendata.s3.amazonaws.com/PMC10941122.1/PMC10941122.1.pdf) and its [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC10941122.1/PMC10941122.1.xml) on 29 December 2026. The comparison covers the numeric entries in all 58 group rows. Only two adjusted hazard ratio entries changed.

| Condition | Earlier estimate and limits | Revised estimate and limits |
|---|---|---|
| Acute rhinosinusitis, Table 2 | 4.33 (2.30–8.16) | 4.26 (2.30–8.33) |
| Bronchiectasis, Table 3 | 1.45 (1.16–1.82) | 1.53 (1.06–2.22) |

The text also changed. For example, the abstract now distinguishes the 1.8-fold estimate for chronic sinusitis from 2.5 for pneumonia. The absolute rate headings remained the same. The two adjusted entries used in [Jiang et al., Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/) remained 1.28 (1.02–1.61) for ischaemic heart disease and 1.35 (1.05–1.75) for the combined atrial fibrillation, flutter and heart failure endpoint in the Finnish paper. Jiang's chart displays the latter upper limit as 1.74. Centering the same interval width on 1.35 on the log scale gives 1.35 × √(1.75 / 1.05) = 1.743.

Two additional checks concern the revised article.

- Of the 29 matched and 29 adjusted hazard ratios, only the adjusted acute rhinosinusitis entry fails a symmetry check assuming an ordinary log-Wald interval. Even allowing half a last decimal, the limits imply a geometric midpoint between 4.371 and 4.383, whereas 4.26 represents 4.255 to 4.265. The earlier entry passes. Asymmetric intervals remain possible.
- Both versions of Table 1 give 862 (61.8%) in the 60–69 age group with asthma. This is also the female count. The four age bands sum to 1,855 against 1,394 participants. Keeping the other three counts leaves 401 (28.8%), exactly the value in [dissertation Table 5](https://helda.helsinki.fi/server/api/core/bitstreams/9eab7a09-343a-44ef-a124-df524ed89317/content#page=49), printed page 37.

## Reproduce the calculations

Run from this directory with Python 3.10 or newer. The [inputs](inputs.csv) contain selected aggregate numbers in printed order. The first diagnostic code identifies each row group. It can stand for a combined endpoint. The [output](checks.csv) reports the implied person-time, arithmetic, rounding and conditional interval checks.

```sh
python3 -B rates.py --check
```

For the full source comparison, save the three public files linked above locally. The optional PDF check uses Poppler's `pdftotext` in layout mode. If a repository response is multipart, use the PDF part alone. The XML check also runs the 58 log-Wald comparisons.

```sh
python3 -B rates.py --check --xml PMC10941122.1.xml --pdfs earlier.pdf revised.pdf
```

| File | SHA-256 of the material checked |
|---|---|
| Earlier PDF from the first `%PDF-` through the last `%%EOF` | `50fce6711a77b2c4a4813ad6a1cd88a9a1ec65e3502a380a096f76e16f9ec43a` |
| Revised PDF | `fd81904f3a4666e2e1ebd8e229a1a49d06af42d6d03ad4d352a5c58f5fbf2ee2` |
| Revised XML | `0b43c4c8ab2125908c22e039411076ad78d266448cc89ee8c7b5ed4c51f4b925` |

The source article is by Lemmetyinen et al., BMJ Open Respiratory Research 2024, 11, e001959, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The compact inputs select numbers from Tables 2 and 3. Calculations and annotations are separate from the source.
