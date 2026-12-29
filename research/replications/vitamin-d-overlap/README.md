# Two asthma reports give different study sites and dates but identical table values

[Babar et al. (2017)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5673723/) and [Atta et al. (2019)](https://iajps.com/pdf/november2019/237.IAJPS237112019.pdf) each describe 100 patients with asthma, split into two groups of 50. **All 40 numbers across eight distinct continuous comparisons match.** They include the same impossible p-value for age, printed as 1.04 and 1.040. A p-value cannot exceed 1.

The later article lists the earlier one as reference 3. We found no statement in its four pages identifying the tables as a reproduction, explaining shared data or reconciling the two recruitment accounts. The evidence supports treating the independence of the two reports as unresolved. It cannot establish how the tables came to match, whether the patients overlapped or what anyone intended.

## What the papers say

| Feature | 2017, Pakistan Journal of Medical Sciences | 2019, Indo American Journal of Pharmaceutical Sciences |
|---|---|---|
| Authors | Babar, Hussain and Majeed | Atta, Chaudhry and Fatima |
| Stated setting | Private clinical setting, Rahim Yar Khan district | Nishter Hospital, Multan |
| Stated period | August–October 2016 | July–September 2019 |
| Design as described | Case-control, also describes random division | Cross-sectional, also describes allocation and follow-up |
| Groups | A receives placebo, B receives vitamin D, alongside asthma care | The Methods give the same comparison. The abstract names vitamin B in its treatment sentence. |
| Locations in the reports | [pp. 1144–1145, Methods and Tables I–II](https://applications.emro.who.int/imemrf/Pak_J_Med_Sci/Pak_J_Med_Sci_2017_33_5_1144_1147.pdf#page=2) | [pp. 15392–15393, Methods and Table I](https://iajps.com/pdf/november2019/237.IAJPS237112019.pdf#page=2) and [p. 15394, Table II and reference 3](https://iajps.com/pdf/november2019/237.IAJPS237112019.pdf#page=3) |

The [Zenodo copy](https://zenodo.org/records/3560957) of the 2019 report has the same table values as the journal PDF. [DataCite](https://api.datacite.org/dois/10.5281/zenodo.3560957) links DOI 10.5281/zenodo.3560957 to the version family 10.5281/zenodo.3560956. We counted these as one publication.

## Counting the matches

The [paired transcription](comparisons.csv) retains the printed precision. Each row has five numbers, comprising two group means, two measures of spread and one p-value. The later report adds one trailing zero to every one of the 45 entries. Table I has five comparable rows and Table II has four. Both tables show the same pre-treatment lung function measurement (FEV1), leaving eight comparisons after removing the repeat. These numbers are related to one another. They cannot be treated as 40 independent coincidences.

The male/female row in Table I of the earlier report has no matching row in the later table. The later Results text reports the same four counts, 26/24 and 29/21. Those counts and the earlier sex comparison p-value are outside the 40.

## A separate arithmetic check

The match can be verified without choosing a test. For a secondary check we used the earlier paper's stated independent-samples t-test, assuming a two-sided pooled test, 50 observations per group at each visit, and standard deviations as the measures of spread. The later tables label them SD. The earlier tables give a plus/minus sign. We varied each earlier mean and spread by half a unit in its final decimal place, then compared the widest resulting p-value range with the printed precision.

| Comparison | Printed p, 2017 | Recalculated p | Range allowing for rounding |
|---|---:|---:|---:|
| Age | 1.04 | 0.3632 | 0.3585–0.3680 |
| Vitamin D before treatment | 0.23 | 0.00505 | 0.00457–0.00558 |
| FEV1 before treatment | 0.95 | 0.000363 | 0.000332–0.000395 |
| FEV1 after one month | 0.32 | 0.1726 | 0.1651–0.1803 |

[All eight comparisons](arithmetic.csv) disagree if the printed p-values are read as rounded equalities under these assumptions. At two and three months, the direction and the side of the 0.05 threshold agree with the papers. At three months, 0.001 might stand for a reporting threshold. For both baseline FEV1 and vitamin D, the printed p-values exceed 0.05 while the recalculated values fall below it. This matters when interpreting a comparison between groups after treatment. Individual changes over time cannot be reconstructed from these tables.

A different test, visit-specific denominators or mislabeled columns could change the calculations. A general reinterpretation of both age spreads as standard errors would imply standard deviations of about 39 and 46 years for samples confined to ages 18–50, which is impossible. No test choice makes 1.04 a valid p-value.

## What this means for evidence reviews

The [2023 Cochrane review, excluded studies, printed p. 65](https://ora.ox.ac.uk/objects/uuid%3A22898192-6dd9-4b14-abe2-54ad4f698880/files/sfq977x31d#page=68) excluded Babar 2017 over randomisation and blinding and reported no response to its request for clarification. Babar does describe random division and labelled envelopes. The report leaves the allocation procedure and masking unclear. We found no Atta 2019 entry under that author name or DOI. This review supplies no evidence of double counting.

A review considering both publications should establish whether they represent independent samples before pooling them. A clarification of table origins, study protocols, recruitment dates by site and original aggregate analysis output would help distinguish shared data, an erroneous table insertion and other possible explanations. No clinical recommendation follows from this comparison.

## Where the numbers went

The [citation ledger](citations.csv) records 11 distinct scholarly works linked to Babar 2017. We located the relevant text in ten. None of the ten showed both papers being counted as separate studies. The eleventh is a review with a verified reference but no accessible passage in this check. Its use of the data remains open.

- [Williamson et al.](https://ora.ox.ac.uk/objects/uuid%3A22898192-6dd9-4b14-abe2-54ad4f698880/files/sfq977x31d#page=68) excluded the report. [The BMC Pulmonary Medicine review, Discussion, ref. 51](https://pmc.ncbi.nlm.nih.gov/articles/PMC10276459/) describes the result as a contrast to its own finding. We found no Babar estimate in its pooling.
- [One paper, Discussion, refs. 40–41](https://pmc.ncbi.nlm.nih.gov/articles/PMC9566642/) describes a result as coming from the preceding meta-analysis but points to Babar, a single study. [Another, Introduction, refs. 7–8](https://pmc.ncbi.nlm.nih.gov/articles/PMC9378376/) cites Babar jointly with another source in a passage about salbutamol. A joint citation does not show which statement each reference was intended to support.
- Two papers discuss improvement in FEV1 at different time points. [One mentions eight weeks, p. 117, ref. 24](https://dergipark.org.tr/en/download/article-file/2833943#page=7). [Another mentions three months, p. 23, ref. 26](https://pdfs.semanticscholar.org/eedd/6bdd06e9b5646c36b2b2827a227df6a3eb64.pdf#page=3). The original discusses both time points. Follow-up duration alone does not establish treatment duration.
- Four papers cite the work in groups of background references. [The remaining review](https://pubmed.ncbi.nlm.nih.gov/35182989/) has a [bibliography entry for Babar at position 150](https://api.crossref.org/works/10.1016/j.clnu.2022.01.029). Its publisher returned HTTP 403. The entry alone cannot establish inclusion or weight.

Separately, a [public summary dated December 2017](https://grassrootshealth.net/blog/controlling-asthma-daily-high-dose-vitamin-d/) reproduces all 20 baseline continuous values and the four sex counts. Its table omits baseline p-values. The numbers for vitamin D are unchanged, but the unit is ng/mL where the [original abstract](https://pubmed.ncbi.nlm.nih.gov/29142554/) prints ng/dL. The sources do not establish which label is right. Its [chart](https://grassrootshealth.net/wp-content/uploads/2026/07/Babar-asthma-2017.png) labels the three-month difference as 14% and repeats p = 0.001. The relative difference between the two final means is 100 × (75.15 / 66.13 − 1) = 13.64%. This compares two groups at one visit. It does not measure each patient's improvement. We could not substantiate the graphic's 30-day treatment window from the published Methods. This public summary is outside the scholarly count.

### Citation search limits

The 28 December 2026 snapshot combines [PubMed links](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&id=29142554&linkname=pubmed_pubmed_citedin&retmode=json) (7), [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/29142554/citations?pageSize=1000&format=json) (8) and [OpenCitations](https://api.opencitations.net/index/v2/citations/pmid:29142554) (10). Matching identifiers after DOI normalization puts all seven PubMed records in Europe PMC, with seven records shared by Europe PMC and OpenCitations. The combined count is 8 + 10 − 7 = 11. A separate [OpenAlex entry](https://openalex.org/W2761090877) reported 18 citations. We could not retrieve its citing list within the available quota. A count alone cannot identify additional works.

The Atta title and two DOI forms yielded no Europe PMC record in the search. OpenCitations returned empty lists for the [version](https://api.opencitations.net/index/v2/citations/doi:10.5281/zenodo.3560957) and the [version family](https://api.opencitations.net/index/v2/citations/doi:10.5281/zenodo.3560956). Incomplete indexing could hide other uses. None of these checks rules out unlinked citations or reuse.

Run `python3 citations.py` to reconcile the recorded lists and the percentage in the chart. Each row gives the source used for the context check and its SHA-256 digest. With copies saved under their digest as filenames, `python3 citations.py --sources DIRECTORY` verifies those files as well. Live metadata responses can change. Passage classifications require reading the cited locations.

## Reproduce

Checked 28 December 2026. Run `python3 check.py` here to compare the two transcriptions and verify the calculations offline using the standard library. Use `--write` to rebuild the arithmetic file. For equal group sizes the standard error is sqrt((SD_A² + SD_B²) / 50). The test uses 98 degrees of freedom.

For independent extraction, save the linked 2017 journal PDF as `babar.pdf`, the 2019 journal PDF as `atta.pdf` and the [repository PDF](https://zenodo.org/api/records/3560957/files/237.dr%20tahir%201-converted.pdf/content) as `deposit.pdf` in a separate directory. Run `python3 check.py --pdf-dir DIRECTORY` with Poppler's `pdftotext`. An additional `--xml PATH` checks the [version 1 article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC5673723.1/PMC5673723.1.xml). The script checks file hashes, row labels, order and all printed decimal strings. Revised source files or changes in text extraction may require a fresh visual comparison.
