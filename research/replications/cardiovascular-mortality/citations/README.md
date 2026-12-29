# Later citations of the cardiovascular mortality estimate

[Jiang and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC12035221/) report a relative risk of **1.26 (95% CI 1.05–1.51)** for cardiovascular mortality in the abstract and the Results beside Figure 4. We found one exact reuse in a separate review. Of the five papers in the saved [PubMed incoming links](https://pubmed.ncbi.nlm.nih.gov/40272211/#citedby), two repeated the direction of the mortality association and three cited other material.

[Publications and citation locations](contexts.csv) · [Source fingerprints](sources.csv)

## Exact reuse outside the five links

A search for the asthma mortality estimate and both confidence limits located [Azizova and Mambetzhumaeva’s review of myocardial infarction in women](https://eurekaoa.com/index.php/5/article/view/256), published 25 January 2026. The paragraph on printed pages 871–872 gives the study count, participant count and all six risk estimates with their intervals in the order of Jiang’s abstract. [Page 872](https://eurekaoa.com/index.php/5/article/download/256/407#page=9) specifically attributes 1.26 (1.05–1.51) to cardiovascular mortality. [Reference 7 on page 875](https://eurekaoa.com/index.php/5/article/download/256/407#page=12) identifies Jiang’s paper.

The review presents a pooled asthma comparison within a discussion of women’s health. The paragraph supplies no women-only calculation or independent mortality analysis. Because the same numbers appear in the abstract, the match cannot establish which part of the paper the authors consulted.

## Five PubMed links

| Citing paper | Use of the citation |
|---|---|
| [Zimbru et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12838093/) | The introduction cites higher cardiovascular mortality. The nearby estimate around 1.3 describes **overall cardiovascular disease**, for which Jiang reports 1.30. |
| [Zhang et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12581444/) | The introduction cites higher cardiovascular mortality in people with asthma. The paper’s own survey comparisons concern comorbidity and mortality. |
| [Hidalgo-Martín et al., 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13801609/) | Section 4 cites the participant count and cardiovascular outcomes including heart failure. The adjacent hazard ratio 2.03 comes from a different review. |
| [Hidalgo-Martín et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12369098/) | The introduction discusses possible worsening of latent heart failure during an asthma exacerbation. |
| [Ji et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12341131/) | Reference 31 falls inside the printed range 25–32 for covariate selection. The XML links only the endpoints. |

We found no exact mortality estimate in these five abstracts or article bodies. A change to the pooled estimate would directly affect the number repeated on page 872. The two qualitative statements depend on whether the direction and support for the mortality comparison hold. Nothing in these citation passages shows that the five papers used 1.26 in a calculation.

## Scope and checks

On 29 December 2026 we matched the five PubMed IDs to their reference lists and PMC full texts. We inspected eight explicit citation links and one citation range, including adjacent statistics and outcome labels. The checks cover text and machine-readable tables. Figures embedded as images and separate attachments were outside this search. The additional review came from a targeted web search and is excluded from the five-paper denominator. Other citing works may exist.

The saved PubMed records for Jiang and the five citing papers had no linked correction or retraction, and we found none in the corresponding PMC article metadata. No correction was visible on the additional review’s journal page. These checks can miss unlinked or later changes.

Run `python -B research/replications/cardiovascular-mortality/citations/check.py` from the repository root to reconcile IDs, links and categories with the public index. For a source replay, add `--raw DIR [DIR ...]` pointing to the six saved files named in [sources.csv](sources.csv). The script verifies their hashes, checks links and citation counts and compares the numerical sequences using `pdftotext`. Reading the passages is necessary to interpret the matches. Live responses can change. The repository omits article bodies and the PDF.
