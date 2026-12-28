# Corrections linked from asthma articles

On 28 December 2026, [626 erratum pairs](pairs.csv) in the [complete direct snapshot](../snapshot.json) had empty history fields at both ends. They represent 619 distinct target articles and 622 linked identifiers. Europe PMC confirmed the reverse relationship for 625 pairs. The [COPD consultation article](https://europepmc.org/article/MED/21103802) links to PMID 31700445, but both a batch lookup and a [single lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC:MED%20AND%20EXT_ID:31700445&format=json) returned no matching record. Its disposition is unknown.

## A percentage that reverses the apparent comparison

In the [PMC author manuscript, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC4334115/), the eight-year incidence of obstructive sleep apnea **with habitual sleepiness** appears higher among participants without asthma. The counts give the opposite direction. The [journal's Table 4 and accompanying text](https://cdn.jamanetwork.com/article-minimal/2089354) agree with the counts.

| Group | Cases / participants | PMC table | Recalculated | Journal table |
| --- | --- | --- | --- | --- |
| Asthma | 9 / 77 | 12% | 11.69% | 12% |
| No asthma | 16 / 391 | 14% | 4.09% | 4% |

The [archived XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC4334115.1/PMC4334115.1.xml) also shows 16 (14%) in the no-asthma column. The crude difference is +7.60 percentage points for asthma minus no asthma. The two case counts sum to 25 and the denominators sum to 468, matching the total column. This concerns a secondary eight-year comparison. The discrepancy is confined to the manuscript version among the two tables examined. The adjacent subgroup also shows 14%, so a copying error is plausible.

The [JAMA correction](https://jamanetwork.com/journals/jama/fullarticle/2382950) identifies two **different** rows in that table. They report eight-year apnea-hypopnea index and BMI change. For example, the PMC manuscript shows a single parenthetical number after each overall mean under a 95% interval heading. The journal prints 4.3 (3.7–4.8) events per hour and 0.6 (0.4–0.9) kg/m². The notice does not say the percentage was part of that correction. The versions do not establish when the percentage diverged.

## Other changes worth carrying into evidence reviews

| Target | Notice and significance |
| --- | --- |
| [Swedish oral corticosteroid cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC6899917/) | [Correction to section 2.2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8097622/) removes the 12–45 age restriction still present in the archived text. Other exclusion criteria remain. Extracting that sentence alone would mischaracterize the population. |
| [Budesonide-formoterol review](https://pubmed.ncbi.nlm.nih.gov/35230437/) | [Figure 2B](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2792385) compares against the same GINA step, either 3 or 4. A step-3-only interpretation is too narrow. |
| [School telehealth study](https://pubmed.ncbi.nlm.nih.gov/31498379/) | [Table 2](https://jamanetwork.com/journals/jamapediatrics/fullarticle/2754139) requires NA in row 14, columns 8 and 15. The notice gives no replacement effect estimate. |
| [Spirometry study](https://pubmed.ncbi.nlm.nih.gov/23776767/) | [Corrected abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC3657990/) removes the cross-sectional descriptor from the case-control design. |
| [Experimental bronchial asthma study](https://pubmed.ncbi.nlm.nih.gov/33124760/) | [Figure 5F](https://pmc.ncbi.nlm.nih.gov/articles/PMC9344821/) replaces the vimentin image for one control group. The authors say conclusions and results were unchanged. |

These are documented corrections or differences between versions. The reviewed notices establish neither intent nor a reversal of the principal clinical conclusions. This review did not independently reanalyze participant data.

## How much was checked

- Comparing new notice metadata with earlier reviews identified 34 pairs with prior coverage on at least one endpoint. Of these, 32 matched the [first](../../notices/extension/extension_dispositions.csv) or [second](../../notices/extension-next/extension_next_dispositions.csv) extension. Two additionally matched the [earlier reconciliation](../../notices/reconciliation/reconciliation_master.csv) by DOI. This leaves 592 pairs without a match in these sources. Prior coverage can mean a recorded access limitation.
- The case-insensitive substring asthma matched 111 target titles, including two with embedded nonasthmatic wording. Requiring a word boundary before asthma gives 109. Of the 111 pairs, 15 had prior matches and 96 had none. The remaining 515 pairs outside this title selection received bibliographic checks without a systematic review of their correction texts.
- Among the 111, 16 pairs had notice content checked directly and one byline correction was supported by the earlier review. Two more were classifiable only by their titles. Eleven targeted publisher lookups failed to yield notice text. The remaining 81 had no notice PMCID in this lookup and received no further text check here. Thus 94 title pairs still lack a content determination beyond metadata in this review. This is not a count of inconsequential corrections.
- [Specific checks](checks.csv) distinguish HTTP errors from JavaScript redirects and bibliographic-only evidence. For example, the [CARE trial notice](https://pubmed.ncbi.nlm.nih.gov/42753763/) and [BMJ guidance correction](https://www.bmj.com/content/390/bmj.r1735) remain ungraded. A failed lookup cannot establish a paywall, withdrawal or reason for limited access.

## Reproduction

[Target metadata](targets.csv) comes from the 225 cached pages whose concatenated digest is checked against the direct snapshot. [Notice metadata](notices.csv) records selected fields from 11 sequential [Europe PMC core searches](https://europepmc.org/RestfulWebService), each with up to 60 linked MED identifiers. Each row in [pairs.csv](pairs.csv) has both article links. Reverse confirmation requires the exact target PMID in the notice's Erratum for list. An asterisk marks a match in a related-record field. Counts use pairs even when one notice covers several articles.

From the project root, the first command rebuilds the table from saved metadata and the earlier reviews. The second also reads the original cache and refreshes the linked records. Live metadata may change. The fixed-count assertions flag any change in coverage.

```sh
python -B research/relations/paired/screen_pairs.py
python -B research/relations/paired/screen_pairs.py --collect --retrieve
```
