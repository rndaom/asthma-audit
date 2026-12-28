# Downstream use of the Egyptian periostin study

Checked 28 December 2026. [Hafez et al., PMID 35923761](https://pubmed.ncbi.nlm.nih.gov/35923761/) appears in **12 distinct works located here**, including two theses. The [inventory](inventory.csv) gives the source, passage, interpretation and uncertainty for each. Nine works had readable citation contexts. Three could be verified only at the reference level. No candidate was retained solely on an unexplained citation-index link.

**One meta-analysis extracted genotype counts. One later paper extended the biomarker claim beyond the source's findings.** Two cited a null association with asthma susceptibility, and five used the study for background or methods. None of the inspected passages showed pooling of the disputed genotype-specific periostin or IL-13 concentrations, or repetition of the abstract's P = 7.053. Unread passages and incomplete citation indexes limit that conclusion.

## What entered a meta-analysis

The [original Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/#t0003) distinguishes 81 allergic participants from 27 controls. The allergic groups consist of 27 with asthma alone, 27 with allergic conjunctivitis alone and 27 with both. Thus 54 had asthma under a definition that includes comorbidity. The [chronic inflammatory diseases review](https://onlinelibrary.wiley.com/doi/10.1111/iji.70018) places Hafez in the atopic group in section 3.2.1. Its Table 1 lists 108 for the study and two distinct comparisons beneath that heading. The total is the original study size, not a denominator for either comparison.

| Group | Hafez Table 3 GG / AG / AA | Review Table 1 GG / GA / AA | Review G / A alleles |
|---|---|---|---|
| Asthma alone | 14 / 9 / 4 | 14 / 9 / 4 | 37 / 17 |
| Conjunctivitis alone | 19 / 8 / 0 | 19 / 8 / 0 | 46 / 8 |
| Both diagnoses | 19 / 6 / 2 | No separate row | — |
| Controls | 15 / 12 / 1 | 15 / 11 / 1 in both rows | 41 / 13 |

The review's asthma genotypes yield 14 GG versus 13 carriers. The original dominant row instead gives 11 versus 16. The original control genotypes sum to 28, while the review's control counts sum to 27 and reproduce the original allele totals. The change from 12 to 11 heterozygotes reconciles the aggregates. The tables alone cannot establish how the reviewers chose 11 or certify the underlying data.

Each comparison contains 54 participants. Together they represent 81 distinct participants if the same 27 controls were used, as the source design indicates. Adding both comparisons as independent would count controls twice and omit the dual-diagnosis group while still yielding 108 entries. Table 2 reports 15 atopic comparisons and section 3.2.1 describes 12 studies. This confirms inclusion and extraction at the review level. These tables do not document the covariance handling or prove which exact counts were supplied to each statistical model. A separate discrepancy in section 3.2.1 is that 2,258 cases plus 3,182 controls equals 5,440 versus a stated total of 5,292. It cannot be attributed to the Egyptian study on these data alone.

## How the biomarker claim changed

[Hafez Table 5, Results and Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/#t0005) report higher periostin in AA and AG combined versus GG (P = .016), **no significant association** of serum IL-13 with genotype, and a separate positive correlation between the two proteins. [The arithmetic audit](../periostin/README.md) explains why the stated analysis population and some regrouped means remain unresolved. A correlation between proteins does not establish that the same genotype predicts both.

A [2026 haplotype paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13627148/) cites Hafez alone in the Introduction paragraph on the minor A allele of rs20541 to support high IL-13 and periostin as well as increased IgE. The IL-13 attribution conflicts with the original authors' explicit negative finding. In the Discussion paragraph on the ATT haplotype, Hafez and Halwani are cited together for a proposed biological mechanism. These passages repeat a qualitative claim without reproducing the contested means or validating the underlying comparisons.

## Retrieval and notices

- [PubMed cited-in](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&id=35923761&linkname=pubmed_pubmed_citedin&retmode=json) and [PMC cited-by](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pmc&db=pmc&id=9342469&linkname=pmc_pmc_citedby&retmode=json) each returned the same five works. [OpenCitations](https://api.opencitations.net/index/v2/citations/doi:10.2147/jaa.s373098) returned nine links resolving to eight unique works after PMID–DOI matching. Four overlapped with PubMed. Title and DOI searches added the 2026 haplotype paper and two theses. Crossref's seven incoming citations are an aggregate count and were not added to the inventory.
- Full-text checks used PMC articles and public article XML, the journal PDF for the Libyan study, Ovid's discussion and reference list, and public indexed Wiley tables and text. The direct Wiley request returned HTTP 403. OpenAlex and Semantic Scholar returned 429 and the publisher cited-by page returned 403. Reference ranges were checked in context, including 52–55 for the severity study and 25–27 for the atopic asthma study. The two thesis bibliographies and the COPD article's deposited reference establish a citation only.
- The [PubMed XML](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=35923761&retmode=xml) had no linked comment or correction. [Crossref metadata](https://api.crossref.org/works/10.2147/JAA.S373098) showed no linked notice and the [reverse update lookup](https://api.crossref.org/works?filter=updates:10.2147%2FJAA.S373098) returned zero. Searches for the DOI with correction, erratum, retraction, comment and corrigendum found no specific notice. These checks do not cover every forum or unlinked amendment.
