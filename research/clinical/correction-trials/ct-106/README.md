# CT-106 corrected four citations in Table 1

29 December 2026 · [Article](https://pubmed.ncbi.nlm.nih.gov/22329608/) · [Correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC3677271/) · [Offline check](check.py)

The 2012 notice in *Drugs in R&D* 12(1), page 15, specifies which reference number follows each trial identifier in the first column of Table 1. **It lists no revisions to outcome values.** The notice says the online versions were updated.

| Study | Registration | Reference to add |
|---|---|---:|
| I | [NCT00651651](https://clinicaltrials.gov/study/NCT00651651) | 6 |
| II | [NCT00652002](https://clinicaltrials.gov/study/NCT00652002) | 5 |
| III | [NCT00702325](https://clinicaltrials.gov/study/NCT00702325) | 7 |
| IV | [NCT00419757](https://clinicaltrials.gov/study/NCT00419757) | 8 |

Both retained versions of the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC3586061/) already show this sequence in the first column of Table I. We checked the image in each version visually. Neither provides the table before the correction.

This supersedes the “table values” description in [EXTD-071](../../../notices/extension/extension_dispositions.csv#L70) and [CT-106](../corrections_audit.csv#L107), repeated in the [extension report](../../../notices/extension/EXTENSION_REPORT.md#L70) and [trial report](../report.md#L149). The extension report also gives the wrong journal. Both rows refer to the same correction. The [earlier identification](../../../relations/unkeyed/references.csv#L665) stands.

## Effect on counts

Count this as a minor citation correction. In the [trial totals](../summary_counts.csv), moving this one prior audit into the minor category changes the numerical outcome or table category from 7 to 6 and minor from 8 to 9. For review priority, moderate falls from 13 to 12 and non-material rises from 7 to 8. The 116 newly reviewed records are unaffected.

After the [previous extension amendments](../../../notices/extension/back-matter.md), this moves one of the same 165 previously missed actions from substantive to minor. Substantive errata fall from 45 to 44 and minor errata rise from 15 to 16. Among those labeled direct asthma, the corresponding counts change from 6 to 5 and 4 to 5. The source ledgers retain their original labels.

Run `python3 check.py` here to verify the links, registrations and counts. Add `--notice PATH` for the saved notice XML and `--versions DIR` for the two article XML files and corresponding Table I JPEGs. The checks verify the files against their hashes and link each graphic to the XML. Reading the superscripts requires visual inspection.
