# COVID-19 outcomes and prior inhaled corticosteroid use

The [2023 review](https://pmc.ncbi.nlm.nih.gov/articles/PMC10705848/) pooled six observational reports across three outcomes. Its calculations can be reproduced from the forest plots. Several inputs cannot be reconciled with the primary publications. **The asthma mortality subgroup was inconclusive even as published** (odds ratio 1.29, 95% confidence interval 0.28–5.93). These data cannot establish whether inhaled corticosteroids (ICS) caused harm. They do not establish intent or misconduct.

## What changes when the inputs change

The intervals below are 95% confidence intervals. Each single change leaves all other printed inputs intact, including any other errors. The scenarios test sensitivity. No scenario supplies a definitive corrected treatment effect.

| Outcome and change | Rows | Crude pooled odds ratio | Scenario |
|---|---:|---:|---|
| [Mortality, printed](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d26e/10705848/19b14d915180/1124-9390_31_4_2023_440-448f2.jpg) | 8 | 1.45 (1.10–1.91) | M0 |
| Keep Korean hospital total alone from Korea | 6 | 1.47 (1.09–1.98) | M4 |
| Keep Korean disease subgroups alone from Korea | 7 | 1.37 (1.03–1.81) | M5 |
| Remove both UK rows because enrolment did not require infection | 6 | 1.26 (0.91–1.75) | M6 |
| Include both UK asthma dose groups with one shared control | 8 | 1.34 (1.09–1.66) | M8 |
| Asthma subgroup alone, both UK doses plus Korean asthma | 2 | 1.13 (0.42–3.05) | M12 |
| [ICU admission, printed](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d26e/10705848/2b1e9e5e95a0/1124-9390_31_4_2023_440-448f3.jpg) | 5 | 1.37 (0.43–4.36) | I0 |
| Change only the Danish comparator denominator | 5 | 1.75 (1.09–2.82) | I2 |
| ICU among hospitalized patients in Husby, Sen and Chhiba | 3 | 1.19 (0.96–1.49) | I4 |
| [Hospital admission, printed](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d26e/10705848/b4e7d3e2e2e2/1124-9390_31_4_2023_440-448f4.jpg) | 3 | 1.49 (1.16–1.91) | H0 |
| Use complementary Wang groups assuming disjoint ICS categories | 3 | 1.38 (0.91–2.08) | H2 |

Removing the Korean overlap alone leaves the overall mortality interval above one either way. Omitting the UK study alone moves the interval across one. This dependence matters because dying with COVID-19 in a general prescription cohort and dying after confirmed infection answer different questions. The UK change also removes most participants. No isolated sensitivity check resolves the remaining differences in eligibility, follow-up, severity and comparison treatment.

## Source checks for all six reports

**Choi, Korea.** [Supplement Table S7](https://mdpi-res.com/d_attachment/jcm/jcm-09-03406/article_deploy/jcm-09-03406-s001.pdf) gives hospitalized deaths among ICS users versus nonusers for the entire cohort (9/101 vs 209/5,809), COPD (7/45 vs 51/540) and asthma (2/55 vs 4/52). Figure 2 pools all three as independent rows. The [case definitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC7690894/) assign people meeting both definitions to COPD. Thus **692 participants and 64 deaths appear twice** in the overall pool (585 + 107 participants and 58 + 6 deaths). The asthma subgroup itself uses the asthma row once. In Figure 3 the Korean 34/114 vs 900/7,227 is a broader respiratory endpoint that includes conventional oxygen, as the review footnote acknowledges. It cannot isolate ICU admissions. [Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7690894/#jcm-09-03406-t002) reports a crude mortality odds ratio of 3.11 and an adjusted estimate of 0.94 (0.43–2.07) for the full cohort, which differs from the hospitalized subset.

**Schultze, UK.** [OpenSAFELY methods and Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7515601/#fig2) use a primary care population and death certificates including suspected COVID-19. This conflicts with the review's stated positive RT-PCR criterion. COPD deaths were 338/105,249 vs 91/43,308 on alternative long-acting bronchodilators. [Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7515601/#fig3) gives high-dose asthma deaths of 105/101,077 vs 49/108,441 on short-acting bronchodilator alone. The review uses that comparison but omits the 375/608,972 low-to-medium dose group. No rationale for this dose restriction was evident. The primary figure and counts summing to 818,490 support 108,441 despite a 108,411 variant in tabular reporting. The adjusted asthma hazard ratios were 1.55 (1.10–2.18) at high dose and 1.14 (0.85–1.54) at lower doses. Underlying severity can affect both prescribing and prognosis. These hazard ratios use follow-up time and cannot be substituted directly for crude odds ratios.

**Sen, US.** [Tables 3 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC8174679/#pone.0252576.t003) analyze deaths among hospitalized COPD patients (37/201 vs 34/170, crude odds ratio 0.90, adjusted 0.80, 95% CI 0.43–1.49). Figure 2 divides those deaths by all positives (37/568 vs 34/720, odds ratio 1.41). That changes the question to recorded hospital deaths per positive patient. Deaths outside hospital cannot be inferred. Admissions and ICU counts match the source.

**Husby, Denmark.** [Results and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/) give 6,267 hospitalized patients, 644 ICS users, 614 ICU admissions and **677 deaths** within 30 days. Figure 2 enters 70/649 vs 544/5,618. The 614 purported deaths equal the ICU total. The source's 70 deaths refer specifically to ICS users outside intensive care, with 493 deaths among nonusers outside intensive care. The cause of the discrepancy is unknown. The full death split was unavailable in the main text and the supplement could not be verified, so M9 omits this row. Adjusted death hazard ratios vary with the comparator, 1.02 (0.78–1.32) versus all nonusers and 0.78 (0.56–1.11) versus bronchodilator users without ICS.

For ICU admission the Danish source gives 69 ICS users and 35 + 510 other patients admitted to ICU. With all nonusers as comparator, the comparison is 69/644 vs 545/5,623 (odds ratio 1.12). Figure 3 uses 545/1,824 (odds ratio 0.28). The review removes Denmark as an outlier in Figure 3.2, yielding 2.06 (1.23–3.45). The printed effect test gives p = 0.006, reproduced as 0.00583. The text reports 0.05, the figure's heterogeneity p-value.

**Wang, US.** [Table I](https://pmc.ncbi.nlm.nih.gov/articles/PMC7387277/#tbl1) covers patients with asthma, placed in the review's general subgroup. Figure 2 uses 28/98 vs 568/1,729. The denominators are deaths and survivors. The two prescription rows sum to 13 + 15 = 28 among deaths and 297 + 274 = 571 among survivors. Overlap is unresolved. If disjoint, the death comparison is 28/599 vs 70/1,228 (odds ratio 0.81 vs printed 0.82). Transposing a two-by-two table preserves its odds ratio but invalidates summing exposure counts as deaths.

For admissions the printed comparator 224/842 exactly matches two short-acting bronchodilator categories combined (90/392 alone and 134/450 with a controller). The latter may include ICS users. Assuming disjoint ICS categories, 187/599 vs 378/1,228 accounts for all 565 admissions and uses the review's own Table 1 group sizes. For ICU the corresponding conditional comparison is 70/187 vs 166/378 among admitted patients. Neither assumption is verified at the person level.

**Chhiba, US.** [Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7295471/#fig4) shows 105 outpatients, 96 non-ICU inpatients and 19 ICU patients with asthma. The displayed percentages without ICS imply 60, 48 and 6 people respectively. Thus admissions were 61/106 vs 54/114 and ICU admissions 13/106 vs 6/114, consistent with the review's Table 1. Figure 3 instead uses 6/108. Among hospitalized patients, 13/61 vs 6/54 gives the same odds ratio as **13/19 vs 48/96**, the exact transposed cells labelled Wang in Figure 3. This raises a possible repeated cohort under another label. The numerical match alone cannot establish its origin. I4 uses Chhiba once and excludes that unexplained row and the Korean composite. I5 adds the conditional Wang reconstruction.

## Reproduction and limitations

Run `python3 mortality.py` with Python 3.10 or later. [The script](mortality.py) checks seven printed summaries against their odds ratios, confidence limits and heterogeneity statistics. [Input cells](cells.csv) show each outcome count and group total in the order printed or reconstructed. [Sensitivity results](sensitivity.csv) list all row combinations. Conditional Wang combinations assume mutually exclusive prescriptions. M13–M18 explore population restrictions and combined changes with very few studies. Some deliberately mix settings to show sensitivity. The intervals assume independent rows even in the reproductions where that assumption fails.

The reconstruction uses log odds ratios with variance equal to the sum of reciprocal cell counts, a Mantel–Haenszel center for Cochran's Q, DerSimonian–Laird between-study variance, inverse-variance random effects and normal 95% limits. This matches the displayed RevMan results at printed precision. It does not recover the authors' project file. See [Cochrane Handbook chapter 10](https://training.cochrane.org/handbook/current/chapter-10) for pooling limitations. Figure 4 contains three rows despite the narrative referring to five studies. The [mortality denominator check](../../abstracts/counts/mortality.md) explains why the abstract’s percentages do not measure patient mortality.

A [Europe PMC](https://europepmc.org/article/MED/38075428) check of the seven DOI records on 28 December 2026 found no linked corrections in the comment/correction fields. Indexing may be incomplete. No original extraction sheets or individual records were available.
