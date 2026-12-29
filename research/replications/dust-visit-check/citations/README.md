# Later use of the Nagasaki dust estimates

Two reviews report the four-day asthma estimate from the [original study](../README.md) at the precision of its abstract or after rounding. A third review pooled a different, adjusted estimate. **The pooled result reproduces from the adjusted values.**

## Which estimate appears where?

| Source and location | Odds ratio for schoolchildren at lag 4 (95% interval) | Interpretation |
|---|---|---|
| [Original abstract](https://pubmed.ncbi.nlm.nih.gov/27180931/) | 1.829 (1.179–2.806) | Crude |
| [Original Results, Figure 3A discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/#fig03) | 1.820 (1.179–2.808) | Crude, different printed values |
| [Global dust review, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8150667/) | 1.829 (1.179–2.806) | Matches the abstract exactly |
| [Asthma review, Dust storms, reference 85](https://pmc.ncbi.nlm.nih.gov/articles/PMC12406941/) | 1.83 (1.18–2.81) | Matches the abstract to two decimals. The Results point estimate would round to 1.82. |
| [Asian dust meta-analysis, Excel Table S7](https://pmc.ncbi.nlm.nih.gov/articles/PMC7319773/) | 1.807 (1.163–2.809) | Matches [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5083323/#tbl03) after temperature and humidity adjustment |

The global review names Nakamura et al. (2016) in XML row 52, but its link goes to reference 139 (Park). Nakamura is reference 138. The study name, location and numbers identify the row despite the link.

The asthma review repeats the rounded estimate in [supplementary Table 1, row 62](https://pmc-oa-opendata.s3.amazonaws.com/PMC12406941.1/bmjopen-15-8-s001.docx). That row labels the study 2020 and places 756 alongside two groups of 37 and 73 children. The original 2016 paper counts 756 emergency visits for asthma. The two group sizes and mean ages of 9.2 and 8.3 years match [Table 1 of a 2020 study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7057478/). These counts describe different populations and units.

## Reproducing the pooled result

The [meta-analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7319773/) added visits to hospital admissions in a sensitivity analysis. Its [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC7319773.1/ehp5312.s002.codeanddata.acco.zip) contains 12 Nakamura estimates in Excel Table S7. All 12 point estimates and both limits match the base columns of the [original tables](../intervals.csv) after conversion to percent change, 100 × (odds ratio − 1). They cover single days 0 through 5 for schoolchildren with asthma and for preschool children with respiratory disease.

Cells I29–K29 give 80.7% (16.3% to 180.9%). Pooling [rows 29–32](estimates.csv) on the log scale with DerSimonian–Laird random effects gives **10.29% (−0.29% to 21.98%), I² = 65.3%**. This matches the four estimates combined in [Figure S7, PDF page 11](https://pmc-oa-opendata.s3.amazonaws.com/PMC7319773.1/ehp5312.s001.acco.pdf). The interval includes zero. The [main hospital admissions figure](https://pmc.ncbi.nlm.nih.gov/articles/PMC7319773/#f5) shows asthma lags 0–3 only.

## Coverage and limits

Checked 28 December 2026 Eastern time. [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/27180931/citations?format=json&pageSize=1000) listed 23 citing records and [PubMed](https://pubmed.ncbi.nlm.nih.gov/27180931/#citedby) listed 18, with 17 in common. The [inventory](inventory.csv) counts 24 distinct PubMed identifiers. Two records share a title and have separate DOIs. OpenAlex reported 39 citations for [W2393994086](https://openalex.org/W2393994086) but rate-limited the list request. Its overlap is unknown.

Of 18 archived XML articles and one publisher HTML article, 16 cited the study for context and three used the estimates above. No inspected citation passage repeated the crude 1.820 interval, the Table 3 sulfur dioxide interval at Lag 03, or the Table 2 humidity test. Five records remain unresolved because only their abstracts were available. Selected supplements were checked where indicated. Other citations or uninspected materials could change these counts.

Run `python3 -B check.py` in this directory to check the inventory totals, compare the 12 estimates with the original tables and reproduce the pool. Pass `--workbook PATH` with the original ZIP to verify the selected rows against the archived workbook. The calculation converts percentage changes to log ratios and divides the width between log limits by 3.92 to estimate each standard error.
