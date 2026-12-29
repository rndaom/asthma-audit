# The 399 flagged papers in the direct screen

[Browse by scope](papers.md) · [Download the index as CSV](papers.csv) · [Original batch totals](../../fulltext/direct/reviewed.csv)

The [screen](../../fulltext/direct/summary.json) attempted 41,432 files and made numerical comparisons in 6,938. Of the 399 papers it flagged, **187 directly concerned asthma and had at least one numerical or table discrepancy**. The 17 reviews marked a reported conclusion as affected in 15 of those 187 papers.

| Scope | Flagged papers | With discrepancies | Yes | Unclear | No | No discrepancy |
|---|---:|---:|---:|---:|---:|---:|
| Direct asthma | 254 | 187 | 15 | 10 | 162 | 67 |
| All other scopes | 145 | 116 | 3 | 7 | 106 | 29 |
| Total | 399 | 303 | 18 | 17 | 268 | 96 |

The direct screen selected a collection of files. Reviewers then classified relevance paper by paper. The 187 include minor reporting issues and multiple study designs. The [clinical evidence reviews](../../clinical/README.md) address separate questions about trials, pooled estimates and guidelines. These counts cannot establish clinical consequences, intent or an error rate for the literature.

## How to read a paper

Each row links to the article, the frozen version 1 review and any matching follow-up reports. Search the review by PMCID for the individual table locations, decisions and qualifications. The CSV gives every review ID and a link to the original XML. Some article labels are shortened.

- Across 1,093 flags, reviewers recorded **554 discrepancies**, **268 parser mismatches**, **231 ordinary explanations** such as rounding or denominator choice, and **40 indeterminate entries**. A paper can contain several kinds of flag.
- Impact uses only discrepancy rows. Any “yes” takes precedence, then “unclear” including “possible”, then “no”. Four papers fall under unclear through “possible”, including two in direct asthma. The CSV preserves the four counts separately. A dash means there was no discrepancy to rate.
- The 14 indeterminate flags with unclear impact are tracked separately. Later checks of [paired scores](../paired-asthma-scores/README.md), [steroid percentages](../steroid-denominators/README.md) and the [other 26 entries](../rounding-followup/README.md) cover all 40. For example, the original review leaves all three paired scores indeterminate. The follow-up rules out one printed combination under a whole-number scoring assumption.

## Follow-up coverage

As of 29 December 2026 UTC, 110 papers had linked analyses, including 88 of the 187 direct asthma papers with discrepancies. The [fixed list of 119 links](followups.csv) covers reports published through [9a89b25](https://github.com/rndaom/asthma-audit/tree/9a89b25be270efb27769106794f84c1dc18ac10d/research). Adding a later report to the repository leaves the index unchanged until the list is updated. A link can cover only part of a paper or a related question. Related analyses are marked separately. The index preserves the original judgments even when later checks qualify them.

**No direct asthma paper meeting the priority rule lacks a report.** All 45 papers with yes or unclear impact or at least three discrepancies have a replication link. This is a way to order further checks by count and reported impact.

The remaining 99 direct asthma papers with discrepancies all had “no” impact in the frozen review. Filter `followup_gap` in the CSV for 84 with a single discrepancy and the following 15 with two.

[PMC13256285](https://pmc.ncbi.nlm.nih.gov/articles/PMC13256285/), [PMC11761874](https://pmc.ncbi.nlm.nih.gov/articles/PMC11761874/), [PMC12314734](https://pmc.ncbi.nlm.nih.gov/articles/PMC12314734/), [PMC12380776](https://pmc.ncbi.nlm.nih.gov/articles/PMC12380776/), [PMC9534243](https://pmc.ncbi.nlm.nih.gov/articles/PMC9534243/), [PMC9606927](https://pmc.ncbi.nlm.nih.gov/articles/PMC9606927/), [PMC9704441](https://pmc.ncbi.nlm.nih.gov/articles/PMC9704441/), [PMC9825907](https://pmc.ncbi.nlm.nih.gov/articles/PMC9825907/), [PMC8208207](https://pmc.ncbi.nlm.nih.gov/articles/PMC8208207/), [PMC7297686](https://pmc.ncbi.nlm.nih.gov/articles/PMC7297686/), [PMC7559596](https://pmc.ncbi.nlm.nih.gov/articles/PMC7559596/), [PMC5836860](https://pmc.ncbi.nlm.nih.gov/articles/PMC5836860/), [PMC3487817](https://pmc.ncbi.nlm.nih.gov/articles/PMC3487817/), [PMC3523147](https://pmc.ncbi.nlm.nih.gov/articles/PMC3523147/), [PMC2726292](https://pmc.ncbi.nlm.nih.gov/articles/PMC2726292/).

## Publication status

Three notices identify retracted papers. The direct asthma group includes [PMC9957635](https://pubmed.ncbi.nlm.nih.gov/37388334/) among the 187 and [PMC9200585](https://pubmed.ncbi.nlm.nih.gov/37811290/) with only ordinary explanations. [PMC9417776](https://pubmed.ncbi.nlm.nih.gov/37387894/) is in the adjacent group. Retraction status is independent of the arithmetic review.

The [journal links](../../supplements/journal-links.csv), [notice audit](../../notices/master_notices_audit.csv) and [extension](../../notices/extension/ext_direct_audit.csv) also identify eight corrections. A correction may address another issue. The [later-version comparison](../../fulltext/direct-versions/README.md) lists four of these 399 papers. Three retained the compared flags and one comparison was skipped. A blank field means no match in these sources. Check the current article and notices before relying on a frozen result.

## Reproduce offline

Run `python3 research/replications/direct-index/build.py` from the repository root with Python 3.9 or later. It reconciles all 17 reviews with the batch ledger, joins [citation labels](citations.csv), report targets and notices, and compares both outputs byte for byte. Use `--write` to rebuild them. With the original XML cache present, `--check-xml` also verifies all 399 source digests, PMID fields and article labels. The [script](build.py) checks each link against the report’s target table or an article identifier in the report. It also lists the abbreviated labels.
