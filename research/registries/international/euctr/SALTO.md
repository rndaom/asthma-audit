# SALTO severe asthma exacerbations

Checked 28 December 2026 by trial ID and PMID. The trial identifiers are [NCT00290264](https://clinicaltrials.gov/study/NCT00290264), [2004-001107-36, protocol E.5.1](https://www.clinicaltrialsregister.eu/ctr-search/trial/2004-001107-36/BE), sponsor D5890L00009, [EU results](https://www.clinicaltrialsregister.eu/ctr-search/trial/2004-001107-36/results) and [Louis et al., PMID 19769705](https://pmc.ncbi.nlm.nih.gov/articles/PMC2780558/). The paper cites the US ID. The US entry has no posted results. The EU and US primary endpoints agree on time to first severe exacerbation. There are **two different inferential discrepancies** in this trial. Only the recurrent-event comparison changes nominal significance.

| Comparison | EU results, End points | Paper, Statistical analysis and Results |
|---|---|---|
| Time to first severe exacerbation, 26 weeks | Cox HR 0.645 (0.313–1.329), p=0.2347 | Cox with treatment as factor, p=0.75 in abstract and text beside Figure 2A |
| Mean number of severe exacerbations | Poisson RR 0.5754 (0.40–0.83), p=0.0029 | Poisson with time offset and dispersion adjustment, rates 0.074 vs 0.13 per patient-year, p=0.09 |
| Asthma control score | Overall ACQ difference −0.12, p=0.0026 | ACQ-5 p=0.0026, consistent positive control |

## Cohort reconciliation

In the order budesonide/formoterol maintenance and reliever therapy then conventional best practice, EU Recruitment and Subject disposition give 452 + 460 randomized, 423 + 444 completed and 29 + 16 discontinued. The paper's [Figure 1](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/63d4/2780558/b9b130f56043/ijcp0063-1479-f1.jpg) has 450 + 458 randomized, the same 423 + 444 completed and 27 + 14 discontinued. Its Table 2 and the EU primary outcome both give 12 and 19 affected. The US enrollment field of 1,000 is consistent with the paper's sample size target. The difference of four randomized participants remains unresolved.

The EU secondary table gives 10 and 15 patients with one event, 2 and 3 with two, none with three, and 0 and 1 with more than three. That implies 14 and at least 25 events. The paper reports exactly 14 and 25. The same study, visit, event totals compatible to the available precision and same completers make a gross cohort mismatch less likely. Censoring dates and analysis decisions remain unknown.

## Benchmarks

[Calculations](salto.csv) use log standard errors from the 95% limits, log(upper/lower)/3.92. They reproduce the EU p values to rounding. A crude risk ratio using paper denominators is 0.643 (0.316–1.309), p≈0.223. This ignores censoring and cannot replace Cox regression.

A conditional bound checks whether the primary p value is plausible as a standard two-sided, unstratified log-rank score test. Assume no late entry, a common cutoff, completions at or beyond all event times and each of 31 first events counted once. At least 423 − 12 = 411 intervention participants would remain at risk at each first event versus at most 458 controls. The null expected number of intervention events is therefore at least 31 × 411/869 = 14.66. Score variance is at most 31/4. With 12 observed, the absolute standardized score is at least 0.956, giving an asymptotic two-sided p no larger than 0.340. The paper's 0.75 deserves clarification. This bound does not cover every Wald test, irregular follow-up, different end dates, informative censoring or alternative analysis sets.

For recurrent events, treating 14 and 25 as the event counts in a simple two-group Poisson regression gives log SE √(1/14 + 1/25) = 0.334. At the EU point estimate this gives 0.299–1.107 and p≈0.098, near the paper. The EU interval implies SE 0.186, variance about 31% of the ordinary Poisson benchmark. The article explicitly discusses dispersion adjustment and the EU record lacks that level of detail. A different variance procedure, analysis population or transcription could matter. An adjustment increasing variance from the ordinary Poisson baseline would not explain the tighter EU limits. The available evidence does not identify the correct fitted analysis.

The primary endpoint remains nonsignificant in both sources. Avoid treating the registry's nominally positive secondary result as independent confirmation or pooling these reports separately. A search for the PMID and sponsor code with the reported p values did not settle the differences. This comparison establishes reporting differences only.

The Belgian E.5.1 entry confirms the endpoint. Its F.4.2.2 planned sample is 1,200, another reason to distinguish planning from analysis counts. The [sponsor study page](https://www.astrazenecaclinicaltrials.com/study/D5890L00009/) lists a clinical study report synopsis. Both the public download link and the versioned document reference returned HTTP 403, leaving the source analysis unresolved.
