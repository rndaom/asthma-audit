# What the 440 errata changed

**29 December 2026.** Use the [notice ledger](ledger.csv) for the scope of each correction. Its `current_scope` supersedes the [original severity tiers](../REPORT.md) for that question only. The [master](../master_notices_audit.csv) and earlier counts remain frozen. This review covers its 440 rows marked `Published erratum` (IDX-206 through IDX-645). Filtering by the data/statistics tier alone would also select two external retraction and replacement records, EXT-057 and EXT-058.

Of the 47 errata in the original data/statistics tier, **23 identify changes to reported results**. Another 18 such notices were filed elsewhere. The review leaves 204 of 440 unresolved, so these counts describe only what could be established from the available evidence.

[IDX-360](https://pmc.ncbi.nlm.nih.gov/articles/PMC10463310/) adds funding and credits for work on data collection and analysis. [IDX-291](https://pmc.ncbi.nlm.nih.gov/articles/PMC11790426/) changes a manufacturer and trial status. Neither notice reports revised numerical results.

[IDX-211](https://pmc.ncbi.nlm.nih.gov/articles/PMC13818021/) changes 35% to 65% (507 of 780), and [IDX-333](https://pmc.ncbi.nlm.nih.gov/articles/PMC10624179/) changes 913 to 1,025 of 18,932 while retaining 5.41%. Both were filed as typographical changes. [IDX-430](https://pmc.ncbi.nlm.nih.gov/articles/PMC8578051/) revises a subgroup cutoff alongside credits. A notice can correct the reporting of a number without changing the underlying analysis.

## How to read the ledger

Each notice counts once. For specified changes, a reported result takes priority over a scale or cutoff, which takes priority over other edits. If a possible numerical change remains ambiguous, the ledger uses `unclear_change`. The `finding_or_limit` field describes mixed cases.

| Current scope | What the notice identifies | Original data/statistics | Other tiers | All |
| --- | --- | ---: | ---: | ---: |
| `reported_result` | Changed counts, estimates, group assignments of results, inference, quantitative summaries of other work, reanalysis or withdrawn results | 23 | 18 | 41 |
| `scale_or_cutoff` | Units, percentage conventions, thresholds or interpretation of a scale | 6 | 7 | 13 |
| `other_edit` | Another specified edit, including methods, images, wording or credit | 11 | 171 | 182 |
| `unclear_change` | Text or a placeholder available but insufficient to resolve the change | 3 | 36 | 39 |
| `no_text` | Only indexed notice metadata available for this check | 4 | 161 | 165 |
| Total | | 47 | 393 | 440 |

The definition of a reported count affects the totals. IDX-212 adds one excluded patient to a flow chart and IDX-334 switches arm counts on an axis. Both change displayed counts without establishing a change to the analysis sample. Excluding those two from reported results would leave 39. IDX-632 reverses sex labels in a legend, so the ledger records a figure edit. The series attribution matters even though no numerical change is specified. Similarly, replacing a duplicate table (IDX-310) restores a missing display. We require an identifiable change to a quantity, result or analysis to count a revision to reported results.

The five follow-up flags in `flagged_5` overlap `first_47` at IDX-291. The four others are IDX-211, 266, 417 and 453. There are 389 outside both sets. Of 438 linked notices, seven pairs share targets, leaving 431 distinct linked target IDs. For example, [IDX-299](https://pmc.ncbi.nlm.nih.gov/articles/PMC11550269/) revisits the percentage convention changed by [IDX-326](https://pmc.ncbi.nlm.nih.gov/articles/PMC10838822/). IDX-258 and 535 have no target ID in the master.

## Evidence and limits

The review used 234 PMC notice bodies, 39 PubMed abstract fields, two saved journal notices and 165 PubMed titles. Of the 39 abstract fields, 18 merely point to an article or amendment. These are marked `pointer_only` within `unclear_change` and contribute no evidence of a result change. For the original 47, IDX-340, 398 and 409 have prior summaries but no cached notice bodies to confirm those summaries. The title of IDX-643 mentions flawed data without specifying the changes. A replacement table alone may leave the edit unclear, as in [IDX-611](https://pmc.ncbi.nlm.nih.gov/articles/PMC4583494/). Links identify notice records and do not guarantee full access.

[IDX-308](https://pmc.ncbi.nlm.nih.gov/articles/PMC11474864/) names Tables 2 and 3 without identifying the changed values. For this notice we also compared the [earlier repository copy](https://trepo.tuni.fi/bitstream/handle/10024/211154/e001959.full-2.pdf?isAllowed=y&sequence=1) with the [October 2024 article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10941122/). The adjusted hazard ratios changed for J01 (4.33 to 4.26) and J47 (1.45 to 1.53). The ischaemic heart disease row and the combined atrial fibrillation, flutter and heart failure row kept their adjusted estimates and intervals. The ledger fingerprint covers the notice only. The [comparison of the Finnish tables](../../replications/finland-rates/README.md) records both source versions and checks the absolute rates separately.

These categories describe the available evidence on each correction. They do not grade severity, infer intent, establish whether a conclusion changed or quantify the prevalence of errors. A change to methods or wording can matter. An unspecified change stays unresolved even when the earlier tier was more specific. The review did not reconstruct every earlier version, inspect every image or search for new notices.

Run `python3 verify.py` here with Python 3 and the adjacent frozen master. It checks the master digest, queue, links, flags and target counts, then recomputes the breakdown. With the original source cache, `python3 verify.py --cache PATH` also matches the evidence fingerprints. PATH contains the errata-1 and errata-2 directories. The SHA-256 inputs are UTF-8 XML field text with whitespace collapsed or the saved journal text read with universal newlines. Identical boilerplate can repeat. Classification requires reading the sources.
