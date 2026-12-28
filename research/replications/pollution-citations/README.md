# Citations of the 2025 Riyadh air pollution study

Checked 28 December 2026. Among 25 identified citing works, one repeated the overall estimate of 2.45 in narrative text. I found no confirmed pooling or independent validation of the study's asthma or COPD odds ratios, lung function coefficients or disease counts. Several citation contexts remain unresolved. These results do not establish that no other reuse occurred.

## What traveled

The [source study](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2025.1507882/full) reports an overall adjusted odds ratio of 2.45 (95% CI 1.70–3.55) for high exposure and chronic respiratory conditions in the abstract. A [later retrospective cohort study](https://www.ovid.com/jnls/atmr/fulltext/10.4103/atmr.atmr_88_25~ambient-particulate-matter-from-industrial-facilities-and) describes that result as a 2.45-fold risk in its discussion, reference 2. The source measured prevalence in a cross-sectional sample. An odds ratio and a risk ratio are different measures. The later passage also mentions reduced lung function without reproducing the numerical coefficient. This is a wording discrepancy and a citation, with no evidence that the later study's own calculations depended on that number.

| Source location | Values checked | Evidence of later use |
| --- | --- | --- |
| Table 1 | Asthma 208, COPD 78, chronic bronchitis 169 among 1,300 adults | No attributable repetition of these counts found. |
| Table 2 | High versus low exposure odds ratios of 2.40 for asthma and 3.20 for COPD | No attributable numeric repetition found. A [questionnaire study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12860128/) cited greater odds generally at reference 8. |
| Table 3 | High exposure FEV1 coefficient −0.45 L | Lower lung function discussed qualitatively. No confirmed reuse of −0.45 L. |

These checks concern the published aggregate estimates. A citation to the design, a different cohort with similar findings or a matching number for another variable cannot establish external validation.

## Reviews and study selection

- A [systematic review of respiratory risk factors](https://doi.org/10.1186/s12982-026-01503-2) lists the study at reference 7. Its [public text](https://www.researchgate.net/publication/400945587_Environmental_urban_and_socioeconomic_risk_factors_for_respiratory_diseases_a_systematic_review_with_quantitative_weighting_analysis) specifies publication years 2014–2024. The source appeared on 12 March 2025. The bibliography does not show that the authors included it in the weighted analysis. The supplementary data matrices remain unchecked.
- A [review of urban pollutants](https://www.mdpi.com/2413-8851/10/11/670) uses reference 119 to discuss respiratory harms broadly. An [olfaction review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13094770/) uses reference 42 for a general statement about pollution and disease prevalence. A [Turkish review](https://dergipark.org.tr/tr/download/article-file/5528110) describes the direction of respiratory associations. None of the inspected passages gave the target effect sizes.
- A [review of pharmaceutical pollutants](https://doi.org/10.1016/j.epm.2025.11.001) has a [Crossref reference match](https://api.crossref.org/works/10.1016/j.epm.2025.11.001) at array position 78. The article link led to a redirect page. Its use of the study remains unknown.
- A [prediction paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13128426/) includes reference 27 in its definition of respiratory conditions. Its validation concerned a neuralgia model. A [Polish emergency services study](https://www.mdpi.com/2073-4433/16/8/983) compares exposure measurement methods at reference 22. Neither passage validates the Riyadh estimates.

## Reproducible search

The [inventory](inventory.csv) has one row per lowercase DOI. Query counts overlap. The first source returned all 25 DOI records. Reference matching used the source DOI, article number 1507882, PMID 40145001 or exact title in the citing bibliography or Crossref reference list.

| Citation source | Retrieved |
| --- | ---: |
| [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.3389/fpubh.2025.1507882/citations?fields=title,externalIds,year,openAccessPdf&limit=100) | 25 |
| [OpenCitations](https://api.opencitations.net/index/v2/citations/doi:10.3389/fpubh.2025.1507882) | 13 links, 12 retained after removing the originating PMID pointing to its own DOI |
| [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/40145001/citations?format=json&pageSize=200) | 11 |
| [PubMed cited-in](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&id=40145001&linkname=pubmed_pubmed_citedin&retmode=json) | 7 |

The 25 rows comprise one explicit numeric use, 14 qualitative or methods citations, two PDF text screens without clear body attribution, one review bibliography with unresolved inclusion and seven reference-only matches. I checked citation passages or indexed extracts, searched available text for the source identifiers, Riyadh and numerical markers, and distinguished source estimates from numbers in other studies' tables. The public search also paired the paper title and DOI with correction, response, validation, systematic review and the key estimates. Copies of the source and its abstract were excluded. Figures, translated passages and supplements were not comprehensively screened.

[OpenAlex](https://api.openalex.org/works/W4408378999) showed 38 citations, but its [list endpoint](https://api.openalex.org/works?filter=cites:W4408378999&per_page=200) returned HTTP 429. Crossref reported 25 citing records. Index totals do not establish that the same papers were counted. The inventory records access failures, including redirects and HTTP 403 or 503. Publisher or library copies are needed to resolve the remaining contexts. Access status does not establish motive.

## Publication status

[Crossmark](https://crossmark.crossref.org/dialog/?doi=10.3389/fpubh.2025.1507882) marked the article current. [Crossref](https://api.crossref.org/works/10.3389/fpubh.2025.1507882) and [PubMed](https://pubmed.ncbi.nlm.nih.gov/40145001/) showed no linked correction or response. I did not find a public author reply specifically addressing the numerical estimates or a published independent reanalysis confirming them. That conclusion is limited to the public records checked.
