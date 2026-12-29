# Which studies had less than 25% loss to follow-up?

[Edmond et al. (2012)](https://doi.org/10.1371/journal.pone.0031239) examined respiratory outcomes after childhood pneumonia. The review reports five studies below the 25% loss threshold. [Appendix S1](https://doi.org/10.1371/journal.pone.0031239.s001) gives four. One additional study, Ceruti, reconciles the main tables' counts exactly, but its recorded loss is 26.67%.

## Reconstructing the groups

The [article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC3285155.1/PMC3285155.1.pdf) reports 722 children examined and 77 with major sequelae (Results, p. 4). The examined counts in Figure 2, p. 6, agree with Sheet1 column S on all 13 rows after matching by study. Column R gives a median loss of 42.11%, compared with 34% in Results. Table 3, p. 5, places three of seven hospital studies with a specified pathogen below 25% loss. Only rows 18 and 19 meet that threshold in the appendix.

| Group below 25% loss | Studies | Examined | Major sequelae |
|---|---:|---:|---:|
| Appendix rows 7, 10, 18, 19 with Figure 2 counts | 4 | 198 | 37 |
| Table 5, p. 7 | 5 | 234 | 38 |
| Difference | 1 | 36 | 1 |

Assume each plotted point is the study's event count divided by the number examined, rounded to two decimals. Allowing half a unit in the last decimal gives two possible counts for Johnston (13 or 14 of 193) and one for every other study. The reported total of 77 selects 13. Of the 1,287 ways to choose five studies, seven yield 234 children. Only rows **7, 10, 13, 18 and 19** also yield 38 cases. This leaves 488 children and 39 cases in the other group, as printed. The extra row is Ceruti, with 1 of 36 examined and 16 of 60 lost by column R. This identifies a compatible grouping under the stated assumptions. It cannot establish how the regression was coded.

## Follow-up and examination may differ

The Methods distinguish children followed up from those examined. In the [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC3285155.1/pone.0031239.s001.xlsx), multiplying cases (N) by loss (R) and rounding to the nearest child leaves 1, 15 and 8 more children than were examined (S) in rows 9, 11 and 13 respectively. [Puchalski-Ritchie et al. (2009), abstract](https://europepmc.org/article/MED/19335961) account for the 15 in row 11. Of 190 cases in the appendix, 107 lost leaves 83 traced. The primary abstract reports 69 alive at follow-up and 68 participating. The one-person and eight-person gaps in the other two rows could reflect incomplete examinations. The [Shaheen abstract](https://europepmc.org/article/MED/9797752) and [Ceruti index record](https://europepmc.org/article/MED/5129527) do not give the participant flow needed to resolve those rows. The next check is the original reports' eligibility and follow-up tables.

Row 12 (Wesley) lists 62 cases and 62 examined alongside a loss fraction of 0.43548387, equivalent to 27 of 62. That would leave 35 at the same follow-up point. [Wesley's 1991 abstract](https://pubmed.ncbi.nlm.nih.gov/1989091/) describes 62 followed for one to seven years. It does not establish the denominator at each visit. An earlier examination, a different eligible population or a transcription error could explain this row. The full follow-up accounting from the original journal issue (79, pp. 73–76) and the review extraction sheet would help distinguish them.

## Do the risks follow the counts?

The Methods specify random-effects pooling but leave the study variances unclear. As a sensitivity check, use the width of each exact Clopper–Pearson 95% interval divided by 3.92 as its approximate standard error. Pool the untransformed proportions with DerSimonian–Laird random effects. This reproduces the overall risk of a major sequela (10.4%, 95% interval 5.4–15.4%) and the nonhospital and hospital estimates (5.5% and 13.6%) to the precision shown.

| Group by study | Cases / examined | Table 5 risk (95% CI) | Reconstruction (95% CI) |
|---|---:|---:|---:|
| Loss below 25%, matching Table 5 counts | 38 / 234 | 6.1% (1.8–10.4) | 24.8% (9.2–40.4) |
| Loss at least 25%, matching Table 5 counts | 39 / 488 | 24.8% (0.92–40.4) | 6.1% (1.8–10.4) |
| Median age below 24 months | 40 / 439 | 13.4% (4.5–22.3) | 8.7% (3.1–14.3) |
| Median age at least 24 months | 37 / 283 | 8.7% (3.1–14.3) | 13.4% (4.5–22.3) |

For both splits the reconstructed risks fit the opposite rows. The printed lower limit of 0.92% also differs from 9.2%. Applying column R strictly gives 33.5% and 5.6% for the four and nine studies respectively.

The first age label in Table 5 lacks a less-than sign. The Methods, Table 3, the 439 children described in Results and the complementary age label support reading it as under two years. Column P gives six studies below two years and seven at or above, as in Table 3. Table 5 lists seven and six. The Results and Discussion describe higher risk for the younger group. The reconstruction reverses that ordering. These are study-level median ages. The calculation cannot resolve an individual child's risk or reproduce the adjusted regression.

## Scope and effect

Table 5 uses loss to follow-up in the adjusted analysis of major sequelae. With the appendix grouping, 36 children and one major event move across the cutoff. The crude fractions cannot replace the weighted estimates or establish how the adjusted result changes. A different extraction version or a classification error could account for the grouping. The study-level coding and analysis files would be needed to check that.

Asthma was a separate minor outcome. Table 4, p. 6, puts the hospital subgroup without a specified pathogen at 1.2% with a 95% interval of 1.3–9.5%. The estimate falls below its printed lower bound. The final row also gives descending limits of 7.6–6.6% around 17.1 for any major or minor sequela. The overall asthma estimate of 0.7% lies within its own 0.2–4.2% interval. The major-event reconstruction supplies no replacement asthma estimate.

Checked on 29 December 2026 UTC. The PDF and [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC3285155.1/PMC3285155.1.xml) agree on the disputed table entries. [Europe PMC](https://europepmc.org/article/MED/22384005) and the [Crossref update query](https://api.crossref.org/works?filter=updates:10.1371/journal.pone.0031239) returned no linked correction in the records checked.

Run `python -B check.py` here to enumerate the counts. Append the path to the original XLSX to verify its digest and all 52 appendix inputs with the repository's static cell reader. Run `python -B pool.py` for the pooling sensitivity check.
