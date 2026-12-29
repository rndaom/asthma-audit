# How later papers used three asthma studies

**One review reproduced the disputed hazard ratio and interval for time to follow-up.** Another described the reduction in follow-up time as significant. Among the 15 accessible papers citing the inhaler study, several discussed the same risk factors but we found no reuse of the disputed adjusted estimates.

The [study checks](../README.md) separate the outcomes and comparisons. On 29 December 2026 we checked the citing records returned by PubMed ELink (`pubmed_pubmed_citedin`).

| Source study | Linked records | Full text checked | Abstract only |
|---|---:|---:|---:|
| [Inhaler technique](https://pubmed.ncbi.nlm.nih.gov/24626265/) | 18 | 15 | 3 |
| [Duration of asthma and self-management](https://pubmed.ncbi.nlm.nih.gov/39525398/) | 0 | 0 | 0 |
| [Follow-up after an exacerbation](https://pubmed.ncbi.nlm.nih.gov/34339438/) | 50 | 44 | 6 |

The search returned no citing records to assess whether later authors assigned the duration estimate to the shorter or longer period since diagnosis. PubMed links do not cover every citation.

## Follow-up time in days

[Seol and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC8328289/#pone.0255261.t002) reported medians of 7 and 28 days among 25 children who experienced an exacerbation. The hazard ratio of 1.93 lies outside its reported 95% interval of 0.82–1.45. Both the interval and P = 0.10 allow no difference.

| Citing paper and location | What readers encounter |
|---|---|
| [PMID 38534906, Table 1, reference 27](https://pmc.ncbi.nlm.nih.gov/articles/PMC10969561/#ejihpe-14-00045-t001) | Repeats 1.93, 0.82–1.45 and P = 0.10. The table calls follow-up quicker but the difference nonsignificant. Discussion describes shorter follow-up time. |
| [PMID 35906317, paragraph citing reference 48](https://pmc.ncbi.nlm.nih.gov/articles/PMC9668209/) | Groups chart review and follow-up time under significant decreases. The original reports P below 0.001 for chart review in minutes and P = 0.10 for follow-up in days. No alternative follow-up test is given here. |
| [PMID 42896153, Table 9, reference 85](https://pmc.ncbi.nlm.nih.gov/articles/PMC13679871/#T9) | Footnote c codes timeliness as no difference. This is consistent with the significance decision and cannot establish equivalence. |
| [PMID 36670354, Table 1, reference 121](https://pmc.ncbi.nlm.nih.gov/articles/PMC9857918/#Tab1) | Lists timeliness as an outcome. Its time saving concerns record review. |

[PMID 42128801](https://pmc.ncbi.nlm.nih.gov/articles/PMC13251560/) cites the trial in paragraph p43. A later description of the same intervention (p48) names follow-up timeliness as a process measure without repeating the citation or reporting a time comparison. We counted this as an indirect mention.

A separate odds ratio of 0.82 concerns **whether an exacerbation occurred**. [Table 1 of PMID 40251545](https://pmc.ncbi.nlm.nih.gov/articles/PMC12008861/) and [Table 2 of PMID 41111683](https://pmc.ncbi.nlm.nih.gov/articles/PMC12531338/) give the abstract's interval of 0.374–1.96 and P = 0.626. Table 1 of PMID 38534906 instead follows the block-stratified comparison in the original Results, with 0.34–1.96 and P = 0.66. Neither version resolves the follow-up estimate.

## Inhaler technique

- [PMID 30110076, Discussion, reference 22](https://pmc.ncbi.nlm.nih.gov/articles/PMC9881706/) cites an association with widowhood and includes the study in a group citation on low income and education. It reports neither association in its own sample. [PMID 29338792, Table 1 and text citing reference 56](https://pmc.ncbi.nlm.nih.gov/articles/PMC5771074/#Tab1) links lower socioeconomic class to more errors.
- [PMID 26398751, Discussion, reference 24](https://pmc.ncbi.nlm.nih.gov/articles/PMC4635951/) describes more errors with metered-dose inhalers than with other devices. [PMID 31066791, Discussion, reference 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC6497119/) includes the study in a comparison with dry powder inhalers. These comparisons do not specify the fitted device scale.
- [PMID 28373682](https://pmc.ncbi.nlm.nih.gov/articles/PMC5434773/) discusses low income and relationship status in a list ending with references 34 and 43. Attribution of each item is unclear. The pooled odds ratio of 5.01 (0.87–28.69) elsewhere in that review compares devices for critical errors. The same point value in the original widowhood row has different limits and a different comparison.

We found no citing passage that settled the sign of the widowhood coefficient or supplied a replacement for the shared income and device limits.

## Evidence and limits

[uses.csv](uses.csv) records one row per link. For 55 papers the selected passages point directly to the XML reference ID. Four include the reference in a numbered range. Locators count all XML elements of the indicated type from one in document order (`p` for paragraphs and `tr` for table rows). The URLs identify the versions examined. We read citation contexts and checked numerical matches against their outcomes. This covers article XML and embedded table text. Separate supplements, text in images and later revisions could contain additional uses.

The `target_use` field distinguishes the disputed estimates, qualitative interpretations and outcome mentions. `other` includes citations of different results from the same study. Nine links remain `unknown` because only the PubMed abstract was checked. Seven had no object version in the [PMC inventory](../../../discovery/pmc/versions.csv) and two had no PMCID. The PubMed records also link [a correction](https://pubmed.ncbi.nlm.nih.gov/39075055/) to citing PMID 38388497 and [a comment](https://pubmed.ncbi.nlm.nih.gov/39264634/) to citing PMID 39264624. Their effects on the citing articles were not assessed.

Run `python3 -B check.py` here to check the inventory. With local copies, add `--xml DIRECTORY` for the 59 XML files named as in the source URLs and `--elink FILE` for the three PubMed LinkSets. These options verify hashes, article and reference identifiers, locators, ranges and link membership. Interpretation of the passages requires reading them.
