# PERFORM and the handling of withdrawn participants

Checked 28 December 2026. [NCT06372496, study 219912](https://clinicaltrials.gov/study/NCT06372496?tab=results), [PMID 42125304](https://pmc.ncbi.nlm.nih.gov/articles/PMC13159957/) Methods, Results, Table 2, supplementary Methods and Tables 3, 8, 9 and 10. See the [arm-by-arm extraction](duplicates/perform.csv). Search key was the trial ID. The [protocol](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/Prot_000.pdf) and [statistical analysis plan](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/SAP_001.pdf) are the versions posted under Study Documents. Both were uploaded 27 July 2026, after primary completion on 28 July 2025. The plan is dated August 2025. It documents the intended analysis as revised, without establishing when each decision was made relative to data access.

The authors report evidence of falsification at one site and say all 113 participants there were withdrawn before the week 24 visit. That is a site-wide exclusion. It does not establish how many individual records were unreliable. A second closed site remained in the main analysis. The following discrepancy concerns the supportive analysis that included both sites.

| Count | Main FAS-Modified-1 | Supportive FAS | Difference |
|---|---:|---:|---:|
| Randomized and prescribed, included in each set | 619 + 617 | 678 + 671 | 113 |
| Week 24 trough FEV1 change, reported n | 562 + 546 | 621 + 600 | 113 |
| Week 24 ACQ-7 responders | 489 + 443 | 510 + 465 | 43 |
| Nonresponders attributed to missing data | 61 + 72 | 61 + 75 | 3 |
| All ACQ-7 nonresponders | 130 + 174 | 168 + 206 | 70 |

Columns preserve FF/UMEC/VI then ICS/LABA. The primary analysis population was 1,236 of 1,349. The 1,108 and 1,221 counts refer specifically to the lung function endpoint. Registry outcome 1 explicitly counts contributors. Supplementary Table 8 reports n/N and week 24 means, without proving valid visits. The number outside the lung function row stays at 128 in each population. For ACQ-7, if only membership changes and all added participants withdrew early, the supportive analysis would have 932 responders and 417 nonresponders. It gives 975 and 374. Under those assumptions, 43 classifications require explanation. Changes to common records would also affect these differences.

## What the documents allow

- Protocol amendment 3 §7.2 permits retention through withdrawal. Table 1 separates week 24 Visit 3 (±7 days) from an early withdrawal assessment. Stopping treatment and leaving the study are different events.
- Plan §§7, 8.1.6 and Appendix 1 use nominal recorded visits. Unscheduled visits are excluded from by-visit summaries. No general rule moves early withdrawal data to week 24. §§8.3.1.1–3 specify ANCOVA, no imputation and the same approach in the supportive populations. The repeated-measures wording in the sample size discussion (§8.1.4) does not by itself explain 113 extra endpoint contributors.
- §§8.1.3.2 and 8.3.2.1 allow a single missing questionnaire item to be replaced from available items. A missing week 24 assessment or earlier study withdrawal gives a nonresponse. The supplement's Missing Data section agrees. §§8.3.1.3 and 8.3.2.2 (printed pp. 29–30) change the population only for these supportive analyses. Supplementary Table 9 changes treatment handling within the modified population and is separate from Table 10.

A retrospective site closure could leave nominal week 24 observations in a frozen dataset. Other possibilities include an administrative withdrawal code applied later, imprecise timing in the article or a difference between planned and implemented data handling. The public tables cannot distinguish them. Retention of entries does not authenticate them. The missing evidence is an aggregate reconciliation of recorded visit status, withdrawal timing and responder derivation for the two analysis sets.

The primary analysis excluded this site. Estimated differences in trough FEV1 were +68 mL (95% CI 36–99) in the main set, +67 (36–99) excluding both sites and +75 (38–112) including both. The ACQ-7 odds ratio changed from 1.47 (1.13–1.92) to 1.35 (1.06–1.73) in the full set. The supportive results do not reverse the primary direction. The separate [remission](https://pubmed.ncbi.nlm.nih.gov/42474701/) and [52-week](https://pubmed.ncbi.nlm.nih.gov/43037944/) reports share this trial ID and should not be counted as independent replications.
