# PERFORM and the timing of the 113 exclusions

Checked December 28, 2026. **The published summaries do not reconcile the statement that all 113 withdrew before their Week 24 visit with the additional Week 24 results in the full analysis.** I found no independent public count of completed Week 24 visits for those 113. Counts of records analyzed cannot establish that the examinations took place. The main treatment comparison excluded these records.

## What would have to be true?

The [24-week article, Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC13159957/) says the sponsor withdrew all 113 before the Week 24 visit. The [paper’s Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13159957/#t0002) describes early withdrawals as nonresponders. [Supplementary Tables 3, 8 and 10](https://www.dovepress.com/article/supplementary_file/599766/599766%20Revised%20supplementary%20materials.docx) permit an aggregate cross-check. Counts are ordered FF/UMEC/VI then ICS/LABA.

| Week 24 count | Main analysis | Full analysis | Net increase |
|---|---:|---:|---:|
| Population | 619 / 617 | 678 / 671 | 59 / 54 |
| Lung function analysis, FEV1 | 562 / 546 | 621 / 600 | 59 / 54 |
| Asthma control questionnaire responders | 489 / 443 | 510 / 465 | 21 / 22 |
| Nonresponders attributed to missing data | 61 / 72 | 61 / 75 | 0 / 3 |

If only membership changed and retained records were classified consistently, all 113 added records contributed to the lung-function analysis and 43 were classified as responders. Treating every added record as a prior withdrawal would instead leave the response counts at 489 and 443. The 43 are an arithmetic difference in counts, independent of model adjustment or p-values. A changed data cut, changed coding of retained records or an error in the tables could break the inference. See [the arithmetic extract](../registries/duplicates/perform.csv).

## Alternative explanations checked

- **Different analysis rules.** The [statistical analysis plan, §4.3](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/SAP_001.pdf#page=16) specifies changing only the target population for these supportive analyses. [Sections 8.3.1 and 8.3.2](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/SAP_001.pdf#page=29) specify no imputation for missing lung function, nonresponse for prior study withdrawal, and the same planned approach for the full-set comparison. The supplement allows filling one missing questionnaire item from other answered items. That rule cannot by itself supply an entirely absent questionnaire or override the withdrawal rule.
- **Measuring after treatment stopped.** Stopping medication is different from leaving the study. The [protocol, §7.2](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/Prot_000.pdf#page=58) retains data collected up to and including withdrawal. A patient stopping medication could still attend Week 24. The [visit schedule](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/SAP_001.pdf#page=45) distinguishes Week 24 (visit 3) from Week 52 or early withdrawal (visit 4). Testing at early withdrawal might therefore yield a measurement. [Section 8.1.6](https://cdn.clinicaltrials.gov/large-docs/96/NCT06372496/SAP_001.pdf#page=26) uses nominal visits as recorded, without deriving visit windows, and excludes unscheduled assessments from visit summaries. I found no rule automatically converting the withdrawal assessment to Week 24.
- **Calendar week versus scheduled visit.** A visit within the permitted seven-day window could precede day 168. The article refers specifically to withdrawal before the visit. A possible reconciliation is that nominal Week 24 entries existed in the full data despite later administrative removal of the site, and the narrative used the wrong timing or status. The aggregate records cannot settle this.
- **Different closed site.** The same supplement separately removes 15 and 17 records when moving from modified set 1 to modified set 2. The article says the second site investigation found no evidence of falsification. Those 32 are distinct from the 59 and 54 at issue.

## Independent documents and their limits

The [sponsor register, trial 219912](https://www.gsk-studyregister.com/trials/219912) links to [ClinicalTrials.gov](https://clinicaltrials.gov/study/NCT06372496?tab=results) for results. The [October 6 registry record](https://clinicaltrials.gov/api/v2/studies/NCT06372496) classifies the 59 and 54 under exclusion from the modified analysis due to data integrity concerns. It supplies no dates of withdrawal for that category. Its primary FEV1 row reports only the modified population with 562 and 546 analyzed. The sponsor link and the registry are one source for these numbers.

The [52-week report](https://pmc.ncbi.nlm.nih.gov/articles/PMC13619735/) analyzes 1,236. [Supplementary Figure S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13619735.1/12325_2026_3721_MOESM1_ESM.docx) places 59 and 54 in a separate site-closure box, without specifying when a Week 24 visit occurred or was missed. The indexed European Respiratory Society abstracts [PA357](https://publications.ersnet.org/content/erj/68/suppl70/pa357) and [PA414](https://publications.ersnet.org/content/erj/68/suppl70/pa414) report 619 plus 617 and 1,236 respectively. Neither abstract resolves the excluded group’s timing.

A separate inconsistency concerns completion among the retained participants. The 24-week narrative gives 1,155 completing both treatment and the visit. [Figure 1 and footnote c](https://pmc.ncbi.nlm.nih.gov/articles/PMC13159957/#f0001) give 1,166 under that description. The latter equals 579 + 587 and also 1,236 minus 70 treatment discontinuations. The possibility that 11 completed treatment without completing the visit remains unconfirmed. This discrepancy does not explain the 43 responses.

## What would resolve the timing?

A de-identified aggregate table for each arm of the 113 excluded records would suffice. It should distinguish nominal Week 24 entries, actual completed visits, early withdrawal visits, sponsor closure dates relative to visits, the withdrawal flag used in the analysis and the number counted as responders in each category. Confirmation of a single data cut and stable coding across analysis sets would establish whether subtracting published tables identifies the excluded group. Nothing here determines motive, patient identity or a change in the main treatment conclusion.
