# Diagnostic accuracy after the acute dyspnea correction

The [2011 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3219397/) reports four NT-proBNP accuracy percentages that cannot describe one diagnostic table. The [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC3388664/) replaces Table 2. It leaves the accuracy figures in the abstract and Table 4 unaddressed.

The Methods distinguish 248 screened from 218 included, with 129 heart failure (HF) and 89 pulmonary cases. The latter combine asthma and COPD. These comparisons cannot isolate asthma. This follow-up builds on [REV37500-005 and 006](../../fulltext/review-37500/adjudications.csv) and [EXTD-069](../../notices/extension/extension_dispositions.csv) without changing their counts.

## Four percentages, two incompatible odds ratios

At the 1,000 pg/mL threshold the abstract Results and Table 4 give sensitivity 92%, specificity 89%, positive predictive value (PPV) 90% and negative predictive value (NPV) 86%. For any single two-by-two table, the product of the sensitivity and specificity odds equals the product of the PPV and NPV odds. Both are true positives times true negatives divided by false positives times false negatives. For a percentage x, its odds are x / (100 − x).

| Allowed error per percentage | From sensitivity and specificity | From PPV and NPV |
| --- | --- | --- |
| ±0.5 percentage points | 82.84–105.13 | 50.26–61.04 |
| ±1 percentage point | 74.15–119.57 | 45.85–67.67 |

Even changing the sample size cannot close the gap. At the stated group sizes, nearest-percent sensitivity and specificity require 119 true positives and 79 true negatives, implying PPV 92.25% and NPV 88.76%. The Results paragraph introducing Table 4 describes 11 false positives, one more than this reconstruction. Separate analysis sets, averaging across strata or a transcription error could change the interpretation. The aggregates cannot establish which figure to replace.

That paragraph gives the 11 false positives a mean of 1,564 and SD of 651.3 pg/mL. Corrected Table 2 gives the whole pulmonary group 598.2 and 361.8. Assuming the same measurements and ordinary SDs (note b), the whole group's sum of squared deviations must cover the subgroup's internal variation and the difference between subgroup means. Allowing rounding and setting all variation within the remaining 78 to zero gives a lower bound of

```
10 × 651.25² + (11 × 89 / 78) × (1563.5 − 598.25)² = 15,935,390.03
```

The minimum sample SD rounds to 425.54 pg/mL (423.14 with divisor 89). A different visit, unit or definition of spread would require clarification.

## Ultrasound and the combined test

Corrected Table 2 gives five ultrasound positives among 89 pulmonary cases and 129 among 129 HF cases. Specificity is 84/89 or 94.38%, and the positive likelihood ratio is 17.8. Table 4 gives 95% and 20.

* **Specificity comparison.** Table 4 note c reports P < .01 for the combination versus ultrasound. With 100% combined specificity in the same people, exactly five discordant pairs favor the combination. The two-sided exact P is 2/32 = .0625. McNemar's uncorrected approximation gives .02535. Even treating groups as independent for Pearson's test gives .02332 before the stated Bonferroni adjustment. An omnibus comparison across all four tests would answer a different question.
* **Combined rule.** At the stated cutoffs the Results put all five ultrasound false positives below the NT-proBNP threshold. Some HF cases also have positive ultrasound and negative NT-proBNP given 100% and 92% sensitivity. A rule using just those two binary results cannot perfectly separate the groups. Continuous measurements or other inputs might. The rule and joint data would be needed to evaluate the reported 100% sensitivity and specificity.
* **Adjusted estimate.** Table 3 gives an ultrasound odds ratio of 53.7. In ordinary unpenalized logistic regression with an intercept and the same binary predictor, increasing the coefficient and decreasing the intercept equally preserves every ultrasound-positive prediction and improves every ultrasound-negative prediction, since all negatives are pulmonary. No finite maximum exists with any negatives retained. With none retained the predictor is constant. Different coding, penalization or stopping before convergence could explain a finite output.

## What changed in Table 2

Fifteen group entries changed across 13 rows. All 27 printed P values stayed the same. The original screen concerned male/female notation. The replacement gives percentages, including 57.9% male in HF, unattainable by rounding an integer count out of 129 to one decimal. A smaller denominator is possible.

Selected checks follow the univariate methods in note c, with Pearson tests for counts and two-sided pooled unpaired t tests for means using the group headings. Counts are yes/no. Means are followed by SDs.

| Row | Pulmonary | HF | Printed P | Recalculated P |
| --- | --- | --- | --- | --- |
| Asthma/COPD medication | 78/11 | 13/116 | <.001 | <.001 |
| Previous asthma/COPD | 70/19 | 27/102 | <.001 | <.001 |
| Murmur | 8/81 | 29/100 | <.001 | .00910 |
| Endotracheal intubation | 3/86 | 10/119 | <.001 | .17939 |
| Pulse | 115.7 ± 14.1 | 106.3 ± 12.8 | .564 | .00000070 |
| Oxygen saturation | 75.7 ± 10.1 | 67.9 ± 12.8 | .76 | .00000287 |

The two asthma/COPD rows support the displayed threshold. The last three rows switch sides of the P < .05 entry rule in Table 3 note c. Row-specific missingness could matter. The adjusted analysis cannot be reconstructed from group summaries.

Checked 29 December 2026 against PMC3219397.1 and PMC3388664.1. Run `python3 check.py` here to recalculate from the printed aggregates without downloads. The [registry inventory](../../registries/inventory.csv) lists [NCT01235182](https://clinicaltrials.gov/study/NCT01235182) without posted results. This check does not address downstream use or establish clinical performance.
