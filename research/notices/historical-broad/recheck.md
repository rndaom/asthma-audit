# Four more historical notices readable in HTML

On 29 December 2026 we rechecked the saved article pages for [the historical search](HISTORICAL_BROAD_REPORT.md). Four notices marked as lacking a usable scan have correction text in the article body. The absence of a PDF did not prevent review. IDs below use the [merged ledger](historical_broad_recovery.csv). Match by PMCID when comparing earlier parts, whose row numbers differ.

| ID and notice | Corrected article | What the notice changes | Classification |
|---|---|---|---|
| [HB-017](https://pmc.ncbi.nlm.nih.gov/articles/PMC152678/) | [12668547](https://pubmed.ncbi.nlm.nih.gov/12668547/) | Revises the sentence on workplace safety data sheets for respiratory sensitizers in a Canadian occupational asthma article, page 869. | Substantive |
| [HB-018](https://pmc.ncbi.nlm.nih.gov/articles/PMC2080746/) | [15994260](https://pubmed.ncbi.nlm.nih.gov/15994260/) | Moves reference 18 to 21 and renumbers 19–21 as 18–20 in a childhood prevalence paper. | Minor |
| [HB-019](https://pmc.ncbi.nlm.nih.gov/articles/PMC2791656/) | [20019952](https://pubmed.ncbi.nlm.nih.gov/20019952/) | A clinical column withdraws its attribution of industry sponsorship to a systematic review. It distinguishes other disclosed support from funding of that review. The column is the corrected article. | Substantive |
| [HB-020](https://pmc.ncbi.nlm.nih.gov/articles/PMC479331/) | [11673820](https://pubmed.ncbi.nlm.nih.gov/11673820/) | Replaces an ethics approval statement with a timeline distinguishing local approval before enrollment from a second approval later that year. | Substantive |

These classifications distinguish changes to substantive statements from reference numbering. None of these four notices changes a treatment dose or primary endpoint. The summaries describe the published corrections only. They do not independently establish workplace requirements, funding arrangements or ethics compliance.

Within the same 36 notices, the number with readable content rises from 10 to **14**. Substantive corrections rise from 7 to 10 and minor corrections from 3 to 4. The remaining **22** are unresolved in this update. The [original table](historical_broad_recovery.csv) remains unchanged. The separately reviewed CT-054 stays outside this denominator.

Run `python3 -B research/notices/historical-broad/recheck.py` to verify the ledger counts. With the retained source files, add `--sources` to check the HTML bodies and the XML links to the corrected articles.
