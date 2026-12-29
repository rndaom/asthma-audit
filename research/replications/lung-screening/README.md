# Can the published smoking groups reproduce the screening totals?

In [Nielsen and colleagues, *Lung*](https://doi.org/10.1007/s00408-024-00771-6), 24,160 adults answered questions about lung cancer screening. The [author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC11917531/) reports results for people with asthma alone, chronic obstructive pulmonary disease (COPD) alone, both conditions or neither.

**The labels for current and former smoking do not line up across the manuscript if the tables and figure use the same weighted survey population.** Assigning the two shares the other way around reconciles the published percentages and crude comparisons. The aggregate figures cannot tell us which set of labels to change. The direction of the comparison between current and former smoking needs confirmation.

## A check using asthma alone

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11917531/#T1) puts 38.7% of the asthma-only group under current smoking. In [Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11917531/figure/F1/), screening in the past year is 11.9% for people currently smoking and 7.6% for people who formerly smoked. Weighting those two percentages by 38.7% and 61.3% gives 9.26%. The figure reports 10.2% overall. The widest range that rounding the three inputs to one decimal can give is 9.21% to 9.32%. Assigning 38.7% to former smoking instead gives 10.24%.

| Screened within a year | Figure overall | With Table 1 labels | With opposite weights |
|---|---:|---:|---:|
| Neither condition | 12.1% | 12.16% | 12.14% |
| Asthma alone | 10.2% | 9.26% | 10.24% |
| COPD alone | 31.9% | 34.68% | 31.92% |
| Both | 25.6% | 28.55% | 25.65% |

The [12 comparisons](mixtures.csv) also include screening more than a year ago and never being screened. We allowed half a last digit in every reported percentage, including the overall value. The printed labels fail all nine comparisons in the three disease groups. The remaining three comparisons, for neither condition, allow either assignment. The columns above use rounded inputs and display two decimals. The tests use the full rounding ranges.

## Can the same numbers fit everything at once?

[The calculation](check.py) includes a **hypothetical example** using the opposite assignment. It uses fractions to check the results exactly. It gives all 36 percentages in Figure 1 at their printed precision, all nine non-reference crude odds ratios in Table 3, the smoking percentages and weighted totals in Tables 1 and 2, and all four group percentages for ever being screened in the abstract. In Table 2 the calculated smoking shares are 38.1094% among those never screened and 40.1168% among those ever screened, which round to 38.1% and 40.1%.

The four weighted group sizes in Table 1 add to one less than the Table 2 total. The illustration adds 0.25 to each weighted group size, leaving all four printed counts unchanged after rounding. It then chooses percentages within the displayed rounding intervals and solves one cell for the Table 2 total. For each group the crude comparison divides its odds of ever being screened by the corresponding odds for those with neither disease. No individual records were used. The example demonstrates consistency under one interpretation. It does not recover the survey estimates.

Two explanations remain possible. Tables 1 and 2 could describe former smoking under a current-smoking label. Alternatively, the figure and the corresponding stratified comparisons could have the smoking groups reversed. The manuscript describes standard survey weights. Different analysis populations, outcome-specific weights or modeled percentages would require additional information to check this identity.

A [separate study of the same 2022 survey](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/2819820) reported 61.5% currently smoking among 25,958 screening-eligible respondents with complete screening data. That is close to the complement of the 38.78% obtained by combining the four Table 1 groups. The samples differ, so this comparison provides context only.

## Other checks

- [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11917531/#T3) gives two crude COPD-only estimates with reversed 95% limits. The estimate 2.91 is paired with 2.46 to 2.44, and 4.60 with 3.73 to 1.40. Neither estimate would fall inside its interval after simply exchanging the endpoints. The other 16 estimates are within their intervals and compatible with symmetry on the log scale after rounding.
- For both conditions together, the abstract and Results give an adjusted estimate of 2.85 with limits 2.49 to 3.28. Table 3 gives 2.35 to 3.46. The first set of limits also appears in the COPD-only row. Both intervals are above one. This check does not reproduce the adjusted regression.
- Weighting the Figure 1 overall bars by the Table 1 populations gives 17.85% screened within the year and 14.18% screened earlier. The abstract's 17.9% and the Results' 14.2% can coexist. The Results also state 18.9% within the year, which would bring the two screening categories to 33.1% against Table 2's 32.0%.
- The Results report two or more chronic conditions for 72.4% of those screened and 53.8% never screened. Table 2 gives 70.7% and 51.9%. The Results' comparison of people without health insurance (6.0% with both conditions and 12.9% with neither) matches Table 1's row for lacking a personal provider. The insurance row gives 3.5% and 7.1%.
- Table 1 gives 63.8% below $35,000 for the group with both conditions, while the Results give 65.8%. A separate denominator check follows.

### Why missing income matters

Using full group weights for the income row gives 44.14% from Table 1 and 53.67% from Table 2. Both footnotes mention 3,043 missing responses. This is 12.6% of the sample by head count. The fraction of **survey weight** these responses represent is unknown.

Suppose both tables give conditional percentages for the same people with income recorded, and use common survey weights. Even allowing rounding, the missing responses would have to account for at least 46.66% of the full survey weight. To see this, move all Table 1 percentages up by 0.05 percentage points and all Table 2 percentages down by 0.05. This favors agreement for any distribution of missing weights since the weights left in each group are nonnegative. The remaining full-weight gap exceeds 9.426 points. Removing a fraction `m` of weight from both tables can close at most `m × (57.05 − 36.85)` points, even if all missing weight falls in the most favorable groups. The script also allows half a unit of rounding in each group size. Different denominators or income definitions would need separate checks.

## Scope, sources and later use

Checked on 28 December 2026, using [PMC11917531.1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC11917531.1/PMC11917531.1.xml) and the [figure image](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/6e44/11917531/eb7ac14b5c09/nihms-2061902-f0001.jpg). PMC listed one version. We found no linked correction in [PubMed](https://pubmed.ncbi.nlm.nih.gov/39601881/), Europe PMC or Crossref. The journal page returned HTTP 503 on the full-text check. The two supplementary documents were absent from the cloud listing and the PMC download links returned HTML. Neither was inspected. The publisher's version may differ.

Of eight [citing records indexed in Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/39601881/citations?format=json), six full texts were available. [Reference 34 in a later review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12488343/) accompanies the overall 31.9% and 25.6% rates for COPD and both conditions. We found no repetition of the disputed subgroup numbers in the citing passages there or in [ref. 35](https://pmc.ncbi.nlm.nih.gov/articles/PMC13613788/), [ref. 93](https://pmc.ncbi.nlm.nih.gov/articles/PMC13238271/), [ref. 24](https://pmc.ncbi.nlm.nih.gov/articles/PMC12908593/), [ref. 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC12819372/) or [ref. 20](https://pmc.ncbi.nlm.nih.gov/articles/PMC12840605/). We could not check full texts for [40795420](https://pubmed.ncbi.nlm.nih.gov/40795420/) or [39841240](https://pubmed.ncbi.nlm.nih.gov/39841240/). Crossref showed nine citations without identifying the extra citing record in its count field.

The smoking labels warrant clarification. These checks leave the overall group comparisons intact and do not establish intent or clinical harm. The survey coding, exact denominators and original statistical output would distinguish the explanations.

Run `python3 -B research/replications/lung-screening/check.py` to regenerate the comparison file. Optional arguments `--xml FILE` and `--figure FILE` verify the source digests. The XML check also compares the selected table cells. Figure label transcription was checked visually.
