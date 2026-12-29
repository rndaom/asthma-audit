# Asthma and the prediction of nasal polyp recurrence

Four probability labels in [Bai et al., 2022, Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC9378510/#T2) do not follow from the Z statistics beside them under the usual two-sided test. **Both asthma rows still meet their stated thresholds.** The four conflicts concern other predictors. A later study tested the combined score in a separate cohort.

The [indexed journal PDF, page 8](https://www.jacionline.org/article/S0091674922003438/pdf#page=8) and the [archived manuscript](https://pmc-oa-opendata.s3.amazonaws.com/PMC9378510.1/PMC9378510.1.xml) agree on the disputed figures. The outcome was the presence of a nasal polyp on endoscopy after surgery. Asthma was a predictor. This is not a study of treatment for asthma.

## The original screening flag

The [additional manuscript screen](../../fulltext/listed-direct/adjudications.csv) identified a mismatch in the clinical model. The coefficient for asthma is 1.80, its standard error is 0.60 and the printed Z statistic is 3.15. The first two numbers give 3.00. Even allowing half a unit at the second decimal place, their ratio lies between approximately 2.9669 and 3.0336. Neither end reaches 3.145, the smallest Z consistent with 3.15. Both 3.00 and 3.15 imply a two-sided probability below 0.01.

## Checking all ten rows in the table

We compared the ratios of the displayed coefficients and standard errors to the corresponding Z statistics, then checked each probability label separately. Only the asthma row above failed the first check. Four other entries failed the second.

| Analysis | Predictor | Z | Printed probability | Two-sided probability from Z | Range allowing for rounding of Z |
|---|---|---:|---:|---:|---:|
| Biomarkers | Log anti-dsDNA IgG | 1.63 | Below 0.05 | 0.1031 | 0.1020–0.1042 |
| Biomarkers | Log IL-5 | 0.93 | Below 0.05 | 0.3524 | 0.3498–0.3550 |
| Combined | Log ECP | 1.60 | Below 0.05 | 0.1096 | 0.1085–0.1107 |
| Combined | Log anti-dsDNA IgG | 1.80 | Below 0.05 | 0.0719 | 0.0711–0.0727 |

A one-sided normal test in the observed direction would clear 0.05 only for the last of these four. The standard test uses twice the upper normal tail at the absolute Z. In the rounding analysis each Z can vary by 0.005 in either direction. The [full calculation](table-ii.csv) retains all six other rows as well.

The distinction between the analyses matters. ECP has Z = 3.10 in the biomarker analysis. IL-5 has Z = 2.16 in the combined analysis. Their probabilities from Z are about 0.0019 and 0.0308 respectively. Neither anti-dsDNA IgG row clears 0.05 under the two-sided calculation. ECP stands for eosinophil cationic protein.

## What this changes

The probability labels alone provide unreliable support for the individual associations in those four rows. The authors describe variable selection using relaxed LASSO, followed by logistic regression, and also discuss random forests. Selection for prediction and a test of a single coefficient answer different questions. Table II does not identify an alternative test for the probability column. A likelihood-ratio test, for example, could give a different probability. The original fitted output would be needed to establish which test was used. The calculations here check internal consistency and do not account for variable selection.

The 2022 article reports an area under the receiver operating characteristic curve of 0.89 for the combined model. This measures how well the model distinguishes people with recurrence from those without it. The [later study, PMID 41238006](https://pubmed.ncbi.nlm.nih.gov/41238006/), reports 0.89 in training and 0.76 in validation, with a DeLong comparison of p = 0.19. The abstract says the score used the earlier coefficients as weights. The difference in these performance measures was not statistically significant in that comparison. This does not establish equal performance. We did not independently reconstruct either score or infer which printed coefficients were used. A score can retain predictive value even if individual terms are uncertain.

The [citation follow-up](citations.md) distinguishes later uses of the combined score from claims about individual predictors. Of 132 linked DOI records, 73 had a citation passage available for review.

## Reproduction

Run `python3 -B research/replications/polyp-recurrence/check.py` for an offline check. Add `--xml PATH` to verify the source digest and all ten input rows against the archived version. The [calculation](check.py) preserves trailing zeros because they determine the rounding allowance. XML row positions include the headings.

Checked December 28, 2026. [PubMed](https://pubmed.ncbi.nlm.nih.gov/35305978/), [Europe PMC](https://europepmc.org/article/MED/35305978) and [Crossref](https://api.crossref.org/works/10.1016/j.jaci.2022.02.029) checks found no linked correction to this table. This is a dated search result. Unindexed changes remain possible.
