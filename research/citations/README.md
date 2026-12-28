# How retracted asthma results traveled

The [44-record inventory](inventory.csv) identifies 16 papers that cited retracted work as support in the text and one additional review that included a retracted study in its narrative synthesis. No change to a pooled result, patient outcome or treatment recommendation was demonstrated.

| Classification | Records | Evidence |
| --- | ---: | --- |
| Supporting text | 16 | Matched reference and substantive use, including joint citations, preprints and papers outside asthma |
| Included in synthesis | 1 | A review counted the study among sources supporting a result |
| Methods only | 1 | Measurement example, Z10 |
| Retraction recognized | 1 | Review history explicitly notes retraction, H4 |
| Reference only | 20 | 19 exact Crossref DOI matches and one bibliography entry with no clear in-text link |
| Index only | 4 | OpenAlex link without independent verification |
| Link disputed | 1 | Journal version points to a commentary, L3 |

The [detailed examples](citations.csv) cover the first five supporting citations and one pre-notice timing check. The timing check is outside the 44. The inventory holds all later classifications.

## A retracted study counted in a 2024 review

The [Rawal Medical Journal review](https://www.ejmanager.com/mnstemps/27/27-1703175417.pdf) (H7, April–June 2024 issue) cites references 7, 10 and 12 for improved lung function on PDF page 2. Reference 12 is the pediatric vitamin C study [retracted in 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3320558/). The review includes it in Table 1 and repeats the 37% and 21% subgroup improvements in FEV1 in Table 2. The tables order their rows differently. Match on the reference number. The retraction specifically identifies duplication in post-supplementation lung function values and dampness exposure, both central to this comparison.

Removing the retracted reference leaves two citations. The [first, Barua et al.](https://www.scirp.org/pdf/jbm_2023042114183959.pdf), includes a vitamin C arm. Its Results paragraph discussing Table 6 reports no significant placebo versus vitamin C difference, then states that all four supplements improved significantly versus placebo. Different endpoints or time points might explain the wording. The paragraph does not clearly distinguish them. The [second, Wilkinson et al.](https://www.cochrane.org/evidence/CD010749_vitamins-c-and-e-asthma-and-exercise-induced-breathlessness), reviews combined vitamins C and E. Neither the count of citations nor the review’s narrative establishes a pooled estimate for vitamin C alone.

## What to inspect

1. **A thousandfold discrepancy in the reported dose.** The [2011 study, abstract and Methods](https://helda.helsinki.fi/server/api/core/bitstreams/130613c6-7481-4d07-9c63-05bd42c8e3dc/content#page=2) specifies 0.2 g/day. The [2012 retraction](https://pmc.ncbi.nlm.nih.gov/articles/PMC3320558/) reports duplications across two halves of the dataset that invalidated the result. A [2017 review](https://www.mdpi.com/2072-6643/9/11/1227) cites reference 166 for modest improvement in asthma control and possible variation in lung function response with age. It prints 0.2 mg/day. Converting grams gives 0.2 × 1,000 = 200 mg/day, then 200 ÷ 0.2 = 1,000. A unit typo could explain this. The review calls for confirmation and acknowledges weak evidence. The comparison concerns the doses printed in two papers and cannot establish what children took.
2. **A retraction label in the bibliography.** The [2025 alamandine preprint, version 1](https://assets-eu.researchsquare.com/files/rs-7720698/v1/dd9f8c54-b6db-4dd1-ad1c-f33ab7d36c06.pdf?c=1765187749) presents a study as clinical support for antioxidants in mild to moderate asthma. Reference 20 identifies that study as retracted. The [2014 notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC4212055/) cites missing ethics approval and lack of submitted consent evidence. A citation manager could have imported the label automatically. This observation applies to version 1 only.
3. **A proposed therapeutic mechanism.** In [Regulatory Peptides in Asthma](https://www.mdpi.com/1422-0067/22/24/13656), search for RC-3095. Reference 53 specifically supports the claim about ozone-induced inflammation and cytokine production. References 58 and 59 support the broader proposal. The [2015 retraction](https://pmc.ncbi.nlm.nih.gov/articles/PMC4394302/) and [federal finding](https://ori.hhs.gov/content/case-summary-potts-kant-erin-n) warrant a fresh check of the experimental claim. Other evidence for that mechanism needs separate assessment.
4. **One review, two different timelines.** The [2020 diagnostic review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7768876/) was received on 24 July 2020, after the [November 2019 retraction](https://www.nature.com/articles/s41598-019-53536-0) of its introductory reference 19. The same review lists Liang and Tang as study 25 in Table 1. Their [June 2023 retraction](https://doi.org/10.1042/BSR-2019-0397_RET) came later. Neither cited paper appears as a diagnostic accuracy dataset in Table 2. A current retraction badge alone cannot establish what was visible at submission.
5. **A citation crossing fields.** A [2025 review of atopic dermatitis](https://www.mdpi.com/1422-0067/26/12/5846) cites the same Liang and Tang asthma study as reference 81 for an increase in GATA3 expression after miR-155 inhibition. Adjacent sources concern other immune effects. Checking the support for that specific statement would require a replacement source.

## How the examples were selected

On 28 December 2026 the search used OpenAlex citation links for five purposively selected retracted studies. For each work ID the filter was `cites:ID,from_publication_date:YYYY-01-01` with 50 results per page, starting the calendar year after the notice. This skips potential citations later in the retraction year. The counts below describe records returned by the index, including preprints and material outside asthma. They are neither unique-paper counts across searches nor counts of positive citations.

| Cited study | OpenAlex query | Returned records |
| --- | --- | ---: |
| Hemilä | [2013 onward](https://api.openalex.org/works?filter=cites:W4231648782,from_publication_date:2013-01-01&per_page=50) | 8 |
| Van Toan | [2015 onward](https://api.openalex.org/works?filter=cites:W2616542255,from_publication_date:2015-01-01&per_page=50) | 2 |
| Zhou | [2016 onward](https://api.openalex.org/works?filter=cites:W1982831232,from_publication_date:2016-01-01&per_page=50) | 20 |
| Niu | [2020 onward](https://api.openalex.org/works?filter=cites:W2740903726,from_publication_date:2020-01-01&per_page=50) | 3 |
| Liang | [2024 onward](https://api.openalex.org/works?filter=cites:W2999143446,from_publication_date:2024-01-01&per_page=50) | 11 |

Each inventory row records the strongest evidence located. An exact DOI in a Crossref reference array verifies a metadata link only. The position is counted from one in the returned array and can differ from the printed reference number. The supporting and synthesis classifications required a matched passage and reference. They describe use of the citation even when the surrounding argument was cautious, multiple papers shared the citation, or the paper studied a different disease. Z19 and Z20 could be related chapter versions. L3 may reflect preprint and journal version differences. These deliberately selected studies do not define a prevalence estimate.

The inventory preserves the OpenAlex publication field for reproducibility. It can reflect year-only dates, versions or later online deposits. H8, for example, is dated April 2015 in [the journal PDF](https://saripediatri.org/index.php/sari-pediatri/article/download/161/140) and November 2016 in OpenAlex. Both dates are after the retraction. Where recorded, dates in the detailed examples use online publication or posting dates.

Direct PMC pages sometimes displayed a browser check. Public XML, journal PDFs and indexed passages supplied alternatives. H4's XML endpoint returned HTTP 500, but [the indexed review history](https://pmc.ncbi.nlm.nih.gov/articles/PMC6513466/) names the retracted study. Its exact disposition in each review version remains unresolved. The inventory documents individual access limits. The remaining 20 reference-only and four index-only records need a readable version from a publisher, library or public manuscript repository before classifying intent of use. A failed page request alone cannot establish why access failed.

A positive citation shows how a claim was presented. It cannot establish knowledge of a notice, motive, or whether other studies independently support the claim. A useful next check is to examine any updated versions and independent sources for the specific sentences before drawing wider conclusions.
