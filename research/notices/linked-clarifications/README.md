# A correction notice and four earlier assessments

29 December 2026 · [Source records](sources.csv) · [PMC crosswalk](../../relations/pmc-crosswalk/links.csv)

## EXTB1-020 is a correction notice

The [extension ledger](../extension/extension_dispositions.csv#L98) classified [PMID 33464280](https://pubmed.ncbi.nlm.nih.gov/33464280/) as a false positive based on the title and publication type. PubMed lists “Journal Article” but also includes an `ErratumFor` entry. [PMC7816113](https://pmc.ncbi.nlm.nih.gov/articles/PMC7816113/) identifies a correction, and both records link it to [DOI 10.1001/jamainternmed.2019.0254](https://doi.org/10.1001/jamainternmed.2019.0254). The notice title refers to a quiz answer option. Its archived XML contains only front matter.

For this role amendment use `unknown_or_access_limited` and `unknown_erratum_or_notice`. The notice role is established. The exact change remains unverified. Its broad, non-asthma classification stands.

| [Extension snapshot](../extension/EXTENSION_REPORT.md#L34) | False positives | Unknown or access limited |
|---|---:|---:|
| Broad part 1, 67 records | 4 → 3 | 8 → 9 |
| All 277 records | 56 → 55 | 56 → 57 |

The 164 previously missed actions and one linked or duplicate record stay unchanged. At subtype level, `not_a_notice` falls from 54 to 53 and `unknown_erratum_or_notice` rises from 67 to 68. The table applies only this amendment to the frozen snapshot.

## Three trial references with readable notices

- [CT-002](../../clinical/correction-trials/corrections_audit.csv#L3) records an access limit. [HIST-S2-04](../historical/historical_recovery.csv#L15) recovered the [printed correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC1881921/). At the bottom right of BMJ page 1092, the notice says to transpose the figures in the table’s last two columns.
- [EXTD-074](../extension/extension_dispositions.csv#L73) lacked a notice body. [CT-037](../../clinical/correction-trials/corrections_audit.csv#L38) verified the [BMJ correction](https://www.bmj.com/content/320/7240/984.1). It removes an error-bar reference from the Figure 1 caption and corrects a professional specialty. The graphs stand.
- [B400-P4-019](../broad-0400/broad_0400_dispositions.csv#L182) lacked a notice body. [CT-054](../../clinical/correction-trials/corrections_audit.csv#L55) verified the [PMC text](https://pmc.ncbi.nlm.nih.gov/articles/PMC1884626/). It corrects a unit in Table 1, removes significance emphasis from two comparisons in Table 2 and corrects reference 10.

These cross-references identify evidence already reviewed elsewhere. They add no trials or notices and do not recalculate clinical impact.

## RECON-B2-111 has four targets

[The earlier assessment](../reconciliation/reconciliation_master.csv#L378) lists one target DOI in its dedicated field and four in the summary. [PubMed](https://pubmed.ncbi.nlm.nih.gov/42703602/) and [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13546819/) identify the same [four targets](../../relations/pmc-crosswalk/links.csv#L112-L115). The title concerns missing competing-interest declarations. The PubMed abstract lists links and the archived PMC XML lacks a body. The earlier `substantive_erratum` label alone cannot establish any change to data or results.

Run `python3 check.py` here to check the ledgers and counts. From the repository root, `python3 research/notices/linked-clarifications/check.py --cache .` also checks retained metadata and text against the source manifest. For CT-002 it verifies the page image digest. The table instruction was read visually.
