# Which asthma findings did later papers use?

[25 original papers and follow-up findings](sources.csv) · [Citation evidence](citations.csv) · [Offline checks](check.py)

**One later review repeats a disputed estimate exactly.** Four more papers repeat other numerical summaries that need qualification. Six passages discuss a disputed association or predictor without giving the contested estimate. The remaining records include other uses, changes in meaning, a retraction notice and 193 links where we could not establish what the authors used.

We started with all 15 “yes” and 10 “unclear” papers in the direct asthma scope of the [frozen index](https://github.com/rndaom/asthma-audit/tree/05606c68a085120e06a4fbd26d923c6f8fb6fb0a/research/replications/direct-index). These are initial judgments about possible effects on conclusions. The index groups “possible” with “unclear”. The source ledger links the subsequent work. A citation by itself cannot show reliance, independent confirmation or an effect on care.

## A percentage reappears as an odds ratio

[Izquierdo et al., Table 4 and Results, PDF p. 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC7651839.1/PMC7651839.1.pdf) compare in-hospital mortality among people with asthma, with and without COVID-19. The percentages are 2.29% and 0.54%. Table 4 puts **2.29 (4.35–6.66)** in the odds ratio column. The Results give **4.35 (2.84–6.66)**. The geometric center of those limits is 4.349. The [original follow-up](../direct-asthma-yes-1/README.md) checked six citing articles and four letters in full.

[Table 1 of the later review, PDF p. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC9724831.1/PMC9724831.1.pdf), explicitly citing reference 38, reproduces **2.29 (4.35–6.66)** as the mortality odds ratio. Its narrative describes the direction and acknowledges the asthma-only comparison. The match establishes a repeated table entry. We found no evidence that this number entered a pooled estimate or determined a treatment conclusion.

[A separate discussion, reference 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC8074519/), changes the comparison to infected people with versus without asthma. That question cannot be answered from the original mortality row.

## Other numbers that travelled

- [Kumar and Devgan, abstract, Table 4 and Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC8695657/) give a 23% risk reduction per additional month of breastfeeding in the abstract. The [later Discussion, reference 29, PDF p. 10](https://pmc-oa-opendata.s3.amazonaws.com/PMC10049367.1/PMC10049367.1.pdf) repeats 23%. The adjusted odds ratio of 0.87 corresponds to 13% lower odds, as also indicated by the original Discussion. This odds ratio alone does not give a risk reduction.
- The [initial flag](../direct-asthma-yes-2/README.md) in that paper concerned paternal smoking. A [secondhand smoke review](https://pmc.ncbi.nlm.nih.gov/articles/PMC10803272/) includes the study as reference 131. Its [supplement, Table S8, PDF p. 136](https://pmc-oa-opendata.s3.amazonaws.com/PMC10803272.1/41591_2023_2743_MOESM1_ESM.pdf) specifies **maternal** exposure. The log effect of 1.637 and standard error of 0.540 match the maternal estimate of 5.14 (1.78–14.80) at the displayed precision. That input provides no evidence of reuse of the paternal row.
- [Dufrois et al., Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8909487/) report 54 transitions and two people who never attended the adult center. Among the remaining 52, 19 had irregular visits (36.5%) and 13 were lost (25%). The three control categories total 52, of whom 31 represent 59.6%, leaving the reported 73% at transition unexplained. A [systematic review, Table 3 and PDF p. 8](https://pmc-oa-opendata.s3.amazonaws.com/PMC10915074.1/PMC10915074.1.pdf) lists 54 with 13 (25%) lost and 73% controlled, then describes 36.5% as loss. Two other papers use 25% [at about two years](https://pmc.ncbi.nlm.nih.gov/articles/PMC11931952/) or [within 22 months](https://pmc.ncbi.nlm.nih.gov/articles/PMC13224155/). The original 22.4 months is a mean for 12 people. The 25% has a plausible denominator. None of these examples repeats the original baseline P of 1.69.

## Where the interpretation matters

[One Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC9885862/) repeats all three predictors of asthma recurrence from [Table V](../regression-columns/README.md). The regression columns still conflict. Descriptions of MEG3 expression also vary. The [original abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC7027329/) reports lower expression. [Reference 27](https://pmc.ncbi.nlm.nih.gov/articles/PMC11143653/) supports opposite descriptions in the Introduction and Discussion of the same article. [Another review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9553461/) describes high expression.

Four articles discuss predictors related to [Table 8 on allergic bronchopulmonary aspergillosis](../direct-asthma-yes-1/README.md). The clearest [lists both durations, mucus plugs and lung function](https://pmc.ncbi.nlm.nih.gov/articles/PMC11895152/). Two describe [prognostic indicators](https://pmc.ncbi.nlm.nih.gov/articles/PMC13081546/) and [exacerbation risk](https://pmc.ncbi.nlm.nih.gov/articles/PMC12666763/). In the [fourth](https://pmc.ncbi.nlm.nih.gov/articles/PMC11629566/), a grouped citation limits attribution. A [Nepal survey](https://pmc.ncbi.nlm.nih.gov/articles/PMC10588826/) also repeats the direction of the river water association, which remains [sensitive to coding](../direct-asthma-yes-2/README.md).

The [original switch analysis](../switch-citations/README.md) distinguishes the Kuwait and Turkish cohorts. A [later citation of the Turkish study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13099925/) describes characteristics of patients who benefit. The [source](https://pmc.ncbi.nlm.nih.gov/articles/PMC12763992/) reports changes after switching, but its Table 3 predicts the decision to switch. A predictor of that decision need not predict greater treatment benefit.

## How to read the ledger

The 364 target–citing DOI pairs represent 363 distinct citing DOIs. One paper cites two targets. Of 171 links with passages checked (162 XML, nine PDF), one is the [retraction notice](https://pubmed.ncbi.nlm.nih.gov/37388334/) for the bronchitis paper.

| Use | Links | Meaning |
|---|---:|---|
| exact | 1 | Same disputed numerical result from an original flag |
| secondary | 4 | A separate numerical summary that requires context |
| qualitative | 6 | Related interpretation without the flagged figures, including one grouped attribution |
| different | 4 | Direction, comparator or question differs |
| other | 155 | Other use in the checked passage, including different outcomes or subsets |
| notice | 1 | Retraction of the target |
| unresolved | 193 | Reference only (76), abstract without confirmed passage (48) or index evidence only (69) |

Each link has one classification. XML locators usually name a reference ID. We checked linked passages, tables and grouped ranges where identifiable. A verified bibliography entry does not establish a use. Missing bodies, figures, supplements, indirect references, translations and errors in citation links can hide further uses. Only selected supplementary data were checked. No counts here estimate a frequency outside this set.

### Sources and reconciliation

Checked 29 December 2026 UTC. The source rows give the identifiers for repeating each query. Examples for PMID 33154029 are [PubMed cited-in](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&linkname=pubmed_pubmed_citedin&id=33154029&retmode=json), [PMC references to the source](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pmc&linkname=pubmed_pmc_refs&id=33154029&retmode=json), [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/33154029/citations?format=json&pageSize=1000) and [OpenCitations](https://api.opencitations.net/index/v2/citations/doi:10.1183/13993003.03142-2020). Raw link counts were 213, 225, 293 and 330 respectively. These services overlap and can change.

We joined citing IDs through PubMed article metadata and Europe PMC, then matched lower-case DOI within each target. Each OpenCitations identifier is retained in `ocis`. We removed links back to the same record from PMC and Europe PMC for source rows 15 and 19, and from OpenCitations for 12, 15 and 20. On row 14, PPR365802 and PMID 35071796 share one DOI. The Europe PMC column counts both. For the Spanish guideline translation on row 13 we preserved the alternate PMID from OpenCitations alongside the PubMed record for the same DOI. References naming earlier versions remain identified where found. Distinct DOIs may describe related publications.

A targeted title search added [one publisher-deposited reference](https://api.crossref.org/works/10.1021/acs.analchem.6c03520) outside the four feeds, entry 68 for source 17. The [OpenAlex record](https://openalex.org/W4403224925) counted four citations but the list was rate limited. Other count-only services were not used to infer links. Two Europe PMC full-text requests timed out. We stopped that retrieval route and checked selected open PDFs. We reused locally available articles and limited additional downloads to citation checks.

Europe PMC notice links were checked for all 25 originals. For the six studies discussed under the mortality, secondary numbers, MEG3, aspergillosis and water findings, and eleven selected citing articles, we also checked Crossref updates by DOI. No linked correction resolving those comparisons surfaced. Unlinked changes remain possible. The linked prior reports document earlier version checks.

Run `python3 research/replications/direct-citations/check.py` from the repository root. It reconciles source totals, duplicate records, access and classifications and repeats the numerical checks. The source URLs and file digests identify the checked passages. The offline script does not retrieve articles or decide the meaning of a citation.
