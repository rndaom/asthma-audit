# Corrections outside the XML body

Checked 29 December 2026. Two notices in the broader search have no XML body element. Both give the correction in a paragraph in the acknowledgments (`back/ack/p`). Neither concerns an asthma outcome.

* [B250P2-049](../broad-0250/broad_0250_dispositions.csv#L102). The [notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC9755480/) identifies [PMID 33338438](https://pubmed.ncbi.nlm.nih.gov/33338438/) and describes an affiliation correction applied online on 23 September 2021. Classify it as a minor erratum.
* [EXTB2-067](extension_dispositions.csv#L212). The [notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC11222916/) identifies [PMID 36244382](https://pubmed.ncbi.nlm.nih.gov/36244382/). A weighting error led to revisions of the Northern Ireland data in the abstract and text and replacement of Tables 1 and 2 on 21 March 2024. Classify this as substantive because the analysis and tables changed. The notice says event counts, rates, key findings and conclusions remained unchanged. We did not independently compare the earlier tables.

A third record illustrates the limits of this check. In [B300-P1-027](../broad-0300/broad_0300_dispositions.csv#L28), the [notice abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC4891461/) differs from the [target abstract](https://pubmed.ncbi.nlm.nih.gov/26328010/) by just one hyphen in the retained copies. It does not identify the change. The content remains unclassified.

## Effect on the two snapshots

The rows below apply only these changes and the two prior extension amendments for [EXTB1-020](../linked-clarifications/README.md) and [EXB3-061](notice-8593551.md). The files retain their original labels. The last three columns count subtypes **within** previously missed actions. One additional extension row is a linked duplicate throughout.

| Snapshot | Previously missed actions | Unknown or access limited | False positives | Minor errata | Substantive errata | Unknown subtype |
|---|---:|---:|---:|---:|---:|---:|
| Broad 0250, original 208 | 157 | 30 | 21 | 30 | 20 | 3 |
| After B250P2-049 | 158 | 29 | 21 | 31 | 20 | 3 |
| Extension, original 277 | 164 | 56 | 56 | 14 | 44 | 11 |
| After the two prior amendments | 164 | 57 | 55 | 15 | 44 | 10 |
| Including EXTB2-067 | 165 | 56 | 55 | 15 | 45 | 10 |

Run `python3 -B research/notices/extension/back-matter.py` from the repository root to check the ledgers. Add `--cache .` to check retained XML and the target abstract where the original caches are available. The [script](back-matter.py) checks the notice text and target identifiers without printing personal details.
