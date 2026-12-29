# Two correction references for a 2011 European Respiratory Review article

29 December 2026 · [Crosswalk](notices.csv) · [Original references](../unkeyed/references.csv#L605-L606)

Both June notices identify [the same review](https://pubmed.ncbi.nlm.nih.gov/21357889/) in volume 20, issue 119, pages 23–33. Each notice’s archived PMC XML names PMC9487720 and PMID 21357889 under `corrected-article`. These identifiers belong to the review. The notice DOIs come from the notices’ own front matter.

| Issue 120 page | Earlier reference status | Notice | DOI | Earlier notice assessment |
|---|---|---|---|---|
| 123 | 607 · `pmcid_lead_only` | [Errata](https://pmc.ncbi.nlm.nih.gov/articles/PMC9487790/) | [10.1183/09059180.50010410](https://doi.org/10.1183/09059180.50010410) | [EXB3-062](../../notices/extension/extension_dispositions.csv#L274) · previously missed action |
| 124 | 608 · `no_local_match` | [Author Correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC9487791/) | [10.1183/09059180.60010410](https://doi.org/10.1183/09059180.60010410) | [B400-P4-053](../../notices/broad-0400/broad_0400_dispositions.csv#L216) · unknown or access limited |

The [Europe PMC review record](https://europepmc.org/article/MED/21357889) carries the indexing note “Dosage error in article text” on the page 123 reference only. This is citation metadata. The page 124 citation has no such note. Neither archived XML includes a notice body, so the wording, specific changes and impact remain unverified.

This resolves two reference links to notices already counted in separate ledgers. Both retain the subtype `unknown_erratum_or_notice`. Historical counts and classifications are unchanged.

Run `python3 check.py` here to compare the crosswalk with the published indexes and ledgers. With retained sources, add `--direct DIR --notices DIR` for the Europe PMC direct cache and the notices tree containing both XML batches. The checks run offline.
