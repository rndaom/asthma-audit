# Follow-up citations of Xiong et al. on dupilumab

Three later papers repeated numerical estimates questioned in the [independent check](../dupilumab-check.md). Two quoted them as background or narrative evidence. One used the exacerbation estimate in another pooled analysis. No finding here establishes deliberate misreporting, a change in clinical practice or an error in the underlying trials.

## Where the numbers went

| Citing publication | Location | What can be established |
| --- | --- | --- |
| [Latin American Thoracic Society review, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7836469/) | Dupilumab discussion, reference 45 | Reports standardized differences of 4.29 for FEV1, 4.39 for quality of life and −4.95 for ACQ-5, plus exacerbation RR 0.73. Intervals match [Xiong's abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC6544936/). This is a narrative summary. |
| [Korean QUEST subgroup paper, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8914602/) | Introduction, reference 10 | Reports the same 4.29 and 4.39 standardized differences and RR 0.73 with matching intervals. Xiong had already included the parent QUEST trial. This background citation adds no independent corroboration. There is no evidence it changed the subgroup calculations. |
| [Umbrella review of asthma biologics, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12162592/) | [Figure 2, eighth row](https://pmc-oa-opendata.s3.amazonaws.com/PMC12162592.1/fmed-12-1573596-g002.jpg), reference 18 | Includes Xiong's 0.73 (95% CI 0.67–0.79) with 5.6% weight in a random-effects analysis across biologics reporting RR 0.55 (0.52–0.59). The plotted log RR −0.3147 and standard error 0.0420 agree with ln(0.73) and [ln(0.79) − ln(0.67)] / 3.92. This verifies reuse of the published ratio. It does not resolve the earlier log conversion problem. |

In the umbrella review, the Xiong rows in [Figure 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12162592.1/fmed-12-1573596-g004.jpg), [Figure 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC12162592.1/fmed-12-1573596-g005.jpg) and [Figure 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC12162592.1/fmed-12-1573596-g006.jpg) give mean differences of 0.15, −0.33 and 0.23, respectively. They use a different scale from the standardized effects. I could not verify the conversion or re-extraction underlying those values. I did not count them as exact reuse. Quantifying the effect on the umbrella review would require checking overlap of the underlying trials across the included reviews and refitting the analysis.

A [separate check of row 17](li-conversion.md) traces a year mismatch and tests whether conversion of an odds ratio could reproduce all three printed values.

## Does removing Xiong change Figure 2?

[Recalculation](umbrella.py) uses the 27 printed log ratios and standard errors in Figure 2. Inverse variance pooling with DerSimonian–Laird heterogeneity reproduces the plotted interval, weight and heterogeneity after rounding. The methods specify a random-effects analysis but do not identify the variance estimator. Run `python umbrella.py` from this directory.

| Rows | Ratio with 95% interval | I² | Between-row variance |
|---|---|---:|---:|
| All 27 | 0.554 (0.520–0.591) | 67.7% | 0.01725 |
| Omit Xiong only | 0.549 (0.521–0.579) | 45.6% | 0.00786 |

The estimate rounds to 0.55 in both calculations. The results agree more closely after removing this one row. The same comparison with restricted maximum likelihood gives 0.556 and 0.549. The sensitivity check holds the random-effects method constant and estimates the variance again each time. It treats rows as independent to reproduce the display. Reviews can reuse the same trials, so these intervals cannot establish the precision of an independent patient-level estimate. This analysis spans multiple drugs and does not isolate the effect of dupilumab.

## Search and classification

On 28 December 2026 the [inventory](inventory.csv) combined the following public citation lists for DOI 10.1186/s12931-019-1065-3 and PMID 31151443. Counts overlap.

| Index | Records |
| --- | ---: |
| [OpenCitations](https://api.opencitations.net/index/v2/citations/doi:10.1186/s12931-019-1065-3) | 49 links, 47 distinct citing DOIs after matching PMID-only links for 37762787 and 40520782 |
| [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/31151443/citations?format=json&pageSize=100) | 37 |
| [PubMed cited-in links](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&id=31151443&linkname=pubmed_pubmed_citedin&retmode=json) | 21 |
| [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1186/s12931-019-1065-3/citations?fields=title,externalIds,year,openAccessPdf&limit=100) | 42, including one additional DOI |

There were 48 unique normalized citing DOIs. The inventory year is an indexed publication year, which may differ from first online publication. [OpenAlex](https://api.openalex.org/works/https://doi.org/10.1186/s12931-019-1065-3) showed 56 citing works, but its citation list returned HTTP 429. Coverage differences prevent inferring an exact number of missing papers.

I matched references by DOI, PMID or title and read the surrounding passages in 23 public PMC XML records plus one publisher chapter. I checked for 4.29, 4.39, 4.95, 5.09, 4.92, 0.73, 6.99 and 6.49 in XML text and looked for author and sample-size cues. I also screened extractable text from three additional PDFs for key numbers. I verified the umbrella review plots visually. Other embedded images, near-equivalent conversions, translations and supplements could escape this search.

| Status | Count | Scope |
| --- | ---: | --- |
| Numeric pooling | 1 | Exact estimate and weight plotted |
| Numeric summary | 2 | Source and estimates linked explicitly |
| Generic mention | 21 | Citation context identified without evidence of reuse of the disputed effect sizes. Includes qualitative summaries and counts of participants. |
| PDF screened | 3 | Bibliography verified. No attributable numeric match in extracted text. |
| Reference only | 19 | Crossref citation confirmed, context unresolved |
| Index only | 2 | Citation link unconfirmed in retrieved references |

A numerical match alone was insufficient. For example, 0.73 in [a Spanish-language article](https://www.medigraphic.com/pdfs/alergia/al-2022/al223d.pdf) is a spirometric ratio. For the 21 unresolved contexts, the inventory records the attempted route and access result. A publisher manuscript or library copy would be needed where no readable version was located. A failed request does not explain why access failed.

## Corrections and criticism

[Crossmark](https://crossmark.crossref.org/dialog/?doi=10.1186/s12931-019-1065-3) marked the article current. [Crossref](https://api.crossref.org/works/10.1186/s12931-019-1065-3) showed no linked update and [PubMed](https://pubmed.ncbi.nlm.nih.gov/31151443/) supplied no linked correction or comment in its XML record. Searches for the DOI and title with correction, error, standard errors, double counting and PubPeer did not locate a public critique specifically identifying the disputed calculations. The PubPeer endpoint returned HTTP 403 and the direct Springer page returned HTTP 503. Unindexed commentary or journal correspondence could exist. The [biomarker review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9588982/) discusses omission of sputum cell counts at reference 123, a different limitation.
