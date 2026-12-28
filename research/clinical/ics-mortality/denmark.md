# Danish counts in the corticosteroid review

The [2023 review, Table 1 and Figures 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC10705848/) includes one Danish cohort of hospitalized adults aged 40 or older with a positive SARS-CoV-2 test. **The ICU comparison can be reconstructed. The complete 30-day death count by prior inhaled corticosteroid (ICS) use cannot be determined from the verified material.** Only 410 of the 6,267 patients had a recorded asthma diagnosis. These are whole-cohort comparisons.

## ICU admission

[Husby et al., Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-tbl-0001) reports 644 ICS users. [Figure 1A](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-fig-0001) confirms baseline risk sets of 644 and 5,623. [Table 2, footnote c](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-tbl-0002) separates the events.

| Exposure group | ICU admissions | Deaths outside ICU as categorized in footnote c |
|---|---:|---:|
| ICS users | 69 | 70 |
| Bronchodilator users without ICS | 35 | 67 |
| No inhalers | 510 | 426 |
| Combined nonusers of ICS | 545 | 493 |
| Total, counting each group once | 614 | 563 |

The review's **69/644 versus 545/1,824** uses the event count for *all* nonusers of ICS. For this comparison the source supports **69/644 versus 545/5,623**. The crude odds ratio changes from 0.28 to 1.12. No support for 1,824 was found. The narrower active comparator contributes only 35 ICU events. Table 1 reports 814 users of any inhaled pharmaceuticals, so even the entire inhaler group is smaller than 1,824.

[Section 2.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-sec-0011) classifies people by prescription fills before infection, excluding the last two weeks. Patients on combination inhalers containing ICS enter the ICS group. The bronchodilator comparator is a subset of all nonusers. Table 2 gives adjusted ICU hazard ratios of 1.09 (0.67–1.79) against bronchodilator users and 1.17 (0.87–1.59) against all nonusers. The corresponding death hazard ratios are 0.78 (0.56–1.11) and 1.02 (0.78–1.32). Hazard ratios use event timing. They cannot supply missing raw counts. The table's columns labelled crude already adjust for age and sex according to footnote a.

## Deaths

The review's **70/649 versus 544/5,618** shifts five people between exposure groups compared with the primary tables. Its 70 matches the non-ICU death cell. Its 544 equals 614 minus 70. This arithmetic does not establish how the row was produced. The sum 614 matches ICU admissions and conflicts with both published mortality totals.

- [Section 2.5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-sec-0013) describes follow-up until the first of ICU admission or death, with competing events. Table 2 identifies 70 versus 493 deaths among non-ICU patients. A comparison of those events across the original risk sets would use 644 and 5,623 at baseline. It would address death before ICU admission.
- [Results, opening paragraph](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-sec-0014) reports 677 deaths within 30 days. If the footnote's 563 non-ICU deaths belong to this same window, 114 deaths remain among patients who also reached ICU. Their exposure split is missing. With only 69 ICS users admitted to ICU, the full ICS death count could arithmetically range from 70 to 139, paired with 607 to 538 deaths among nonusers. These are bounds under that assumption. No single split is justified.
- The final Results paragraph describes supplementary Table S13 as death among ICU patients. It gives adjusted hazard ratios of 1.03 (0.45–2.36) and 1.40 (0.79–2.47) against the two comparators. Any additional raw counts would need the same follow-up origin and cutoff before addition to the 563 deaths. The summary alone cannot establish this. Table S4 concerns initially nonhospitalized patients. The influenza comparison covers 10,279 separate admissions from 2010–2018.

## Dates, supplements and corrections

The [September 2020 preprint, Results](https://www.medrxiv.org/content/10.1101/2020.09.03.20187278v1.full) gives 2,180 hospitalized patients through July 16, 2020, with 282 ICU admissions and 421 deaths. In the [final article, section 2.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8441753/#pds5345-sec-0010) the July date remains, while section 3 gives December 15, 2020 and 6,267 patients. The review pairs July with 6,267. The preprint is an earlier report of the study, so pooling the two versions as independent cohorts would be inappropriate. Neither version reconciles the review's death counts.

On December 28, 2026 the [Wiley supplement](https://onlinelibrary.wiley.com/doi/suppl/10.1002/pds.5345/supinfo/pds5345-sup-0001-supinfo.docx) returned HTTP 403 and the [PMC supplement](https://pmc.ncbi.nlm.nih.gov/articles/instance/8441753/bin/PDS-30-1486-s001.docx) returned a browser verification page. The [university manuscript](https://findresearcher.sdu.dk/ws/portalfiles/portal/191305069/pds.5345.pdf) describes Table S13 but did not supply a verified exposure split. These access results say nothing about motive or whether the appendix contains those cells.

[PubMed XML for both publications](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=34390285,38075428&retmode=xml) contained no linked comments or corrections. Crossref records for the [cohort](https://api.crossref.org/works/10.1002/pds.5345) and [review](https://api.crossref.org/works/10.53854/liim-3104-3) and searches for correspondence or errata by title and DOI yielded no explanation of these cells. Unindexed correspondence remains possible. The [sensitivity calculations](sensitivity.csv) isolate the Danish ICU denominator change in I2 and omit the unresolved mortality row in M9.
