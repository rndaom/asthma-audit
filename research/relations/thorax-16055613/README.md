# Four correction references for one Thorax review

29 December 2026 · [Notice links](notices.csv) · [Original references](../unkeyed/references.csv)

[A 2005 review](https://pubmed.ncbi.nlm.nih.gov/16055613/) of anticholinergics in acute asthma has four PubMed correction references without partner PMIDs. Two can be linked by the original article’s PMC metadata and the notices themselves. This supplements rows 246–249 of the reference inventory and preserves the [CT-059 classification](../../clinical/correction-trials/corrections_audit.csv) for the two notices read.

**Both 2006 notices correct the same identifier.** The Online First article appeared on 17 June 2005 under `10.1136/thx.2005.047803`. The definitive article DOI is [10.1136/thx.2005.040444](https://doi.org/10.1136/thx.2005.040444). Neither notice changes a result or conclusion.

| Row | Thorax locator | Notice DOI |
|---|---|---|
| 246 | [March 2006, 61(3), 274](https://pmc.ncbi.nlm.nih.gov/articles/PMC2080723/) | `10.1136/thx.2005.040444corr1` |
| 247 | [May 2006, 61(5), 458](https://pmc.ncbi.nlm.nih.gov/articles/PMC2111191/) | `10.1136/thx.2005.47803corr1` |

**Later references remain unresolved.** Row 248 gives November 2008, 63(11), 1029. Four correction records share that page in the retained Crossref search. [10.1136/thx.2005.047803corr1](https://api.crossref.org/works/10.1136/thx.2005.047803corr1) resembles the earlier incorrect identifier. Its Crossref record says “Corrections” and provides no explicit target. Row 249 gives December 2010, 65(12), 1118. A separate print-issue lookup timed out. Neither later notice was verified.

**Access clarification.** The [earlier report](../../clinical/correction-trials/report.md) attributes HTTP 403 responses to the later notices. The two retained CT-059 entries in the access log name the 2006 DOIs above. The first records a different final DOI ending in `040881corr1`. Those entries cannot establish the access status or deposit history of the 2008 and 2010 items.

Run `python3 -B research/relations/thorax-16055613/check.py` for the published crosswalk. Optional `--shard DIR --article FILE --candidate FILE` checks the retained shard 2 HTML, PubMed XML, access and page-search receipts, the original PMC1747524 article XML and the Crossref JSON linked above. No network access is needed.
