# What later papers used from the nasal polyp study

Of 132 DOI records linked to [Bai et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC9378510/), **73 had a citation passage we could examine**. We did not find the specific combination of 1.80, 0.60 and 3.15 from the clinical asthma row repeated in those passages. This check cannot detect every use of the original data or equations. For the other 59 records, the evidence stops at a reference or listing.

The more important distinction concerns the [four disputed probability labels](README.md). Later papers discuss individual predictors, the overall ability to predict recurrence, or both. These statements require different evidence.

## Individual predictors

- [A review of eosinophil cationic protein, Table 5, reference 20](https://pmc.ncbi.nlm.nih.gov/articles/PMC13705240/) gives three performance scores and describes the protein as independently predictive at p < 0.05. The row does not identify which regression supplied that probability. In the original study, a two-sided test using the displayed Z gives p = 0.0019 in the biomarker analysis and p = 0.1096 when clinical predictors are included. Only the first supports that threshold. The review also notes cohort overlap with reference 21.
- [A paper on antibodies in nasal polyps, reference 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11385095/) describes anti-dsDNA IgG as a strong independent risk factor for recurrence. Neither of the two corresponding Z statistics in Table II gives p < 0.05 in a two-sided test. This limits how strongly that table alone supports the description. No copied Z value was found in the passage.

## The combined prediction score

[Two](https://pmc.ncbi.nlm.nih.gov/articles/PMC12852031/) [reviews](https://pmc.ncbi.nlm.nih.gov/articles/PMC12021798/) and [a Korean journal article, reference 54](https://www.kjorl.org/upload/pdf/kjorl-hns-2024-00619.pdf) cite the combined score's performance of 0.89. The individual coefficient checks do not test that performance measure.

A [later evaluation](https://pubmed.ncbi.nlm.nih.gov/41238006/) reports using the earlier regression weights and testing the five predictors together in a separate group. It reports 0.89 in training and 0.76 in validation. This is abstract-level evidence that the score was used. We did not see the exact weights or reproduce predictions. [Crossref](https://api.crossref.org/works/10.1016/j.jaci.2025.09.031) lists the earlier paper at entries 6 and 26, with keys ending in bib6 and bib27. A repeated reference in metadata does not demonstrate repeated statistical use.

## Other citation issues

- [One review, reference 24](https://pmc.ncbi.nlm.nih.gov/articles/PMC11425789/), discusses recall bias in symptom reports. The original study collected symptom reports but used endoscopy to determine whether polyps had returned. [A later study, reference 29](https://pmc.ncbi.nlm.nih.gov/articles/PMC13569656/), explicitly uses the endoscopic definition.
- [Another article, reference 25](https://pmc.ncbi.nlm.nih.gov/articles/PMC11089246/), attributes an association with bleeding during surgery to Bai et al. We could not locate that analysis in the earlier main text when checking for bleeding, hemorrhage and blood loss. The supplement was not assessed for this claim.

## How the records were counted

The [record list](citations.csv) is a December 28, 2026 snapshot. Matching used lowercase DOIs and PubMed identifiers. Counts are of linked publications, including preprints and republications. For instance, [the French republication](https://www.sciencedirect.com/science/article/pii/S1879726125000294) identifies [the earlier article](https://doi.org/10.1016/j.anorl.2024.09.009). These are two records of related work.

| Search | Count | Reconciliation |
| --- | ---: | --- |
| [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/35305978/citations?page=1&pageSize=1000&format=json) | 118 | Includes one preprint |
| [PubMed cited-in links](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&linkname=pubmed_pubmed_citedin&db=pubmed&id=35305978&retmode=json) | 77 | 74 shared with Europe PMC, 3 additional |
| [OpenCitations](https://api.opencitations.net/index/v2/citations/doi:10.1016/j.jaci.2022.02.029) | 117 links | 104 DOI entries plus 13 identifier-only links that resolve to the same set, 11 additional DOIs |
| Union | 132 | 73 context, 57 reference, 2 limited listings |

The first two searches identified 120 PubMed records, 117 with abstract text, and one preprint. Of 72 PMC identifiers found for these records, 65 had usable public XML. In 63 the article links directly to the reference. Two use grouped citation ranges, [39–41](https://pmc.ncbi.nlm.nih.gov/articles/PMC11505379/) and [8–10](https://pmc.ncbi.nlm.nih.gov/articles/PMC13824477/). A group citation does not isolate the contribution of any one paper. The other eight context checks used public HTML or PDFs. These were targeted readings of citation passages.

The 57 reference checks comprise 30 PubMed entries, 14 Europe PMC reference lists, 12 Crossref deposits and one journal bibliography. Reference numbers in metadata may differ from print. The two limited listings are a [third-party chapter entry](https://www.researchgate.net/publication/387440480_Biologics_in_Rhinology) and a publisher excerpt. A quota response prevented inclusion of a further OpenAlex search. Indexed coverage and publication versions can change.

Run `python3 -B research/replications/polyp-recurrence/verify_links.py` to check identifiers, overlap and evidence counts. With `--xml-dir DIRECTORY`, the script also checks all 65 archived XML digests, bibliography entries and body link targets. Save the XML links in the CSV as their original filenames to use this option. The script checks the starting links of the two grouped ranges. Interpreting the ranges and the surrounding statements required reading the articles.
