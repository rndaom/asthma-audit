# Which notice does the link identify?

29 December 2026 · [MED inventory](../med-links/README.md) · [Article and notice IDs](fields.csv) · [Concern and republication links](priority.csv)

Seven summaries in [B300](../../notices/broad-0300/broad_0300_dispositions.csv) and [B400](../../notices/broad-0400/broad_0400_dispositions.csv) describe a retracted article and cite a “notice” without specifying its type. In each case PubMed records both actions in both directions. Use the last column for the retraction. This clarification preserves the original classifications and counts.

| Prior row | Article PMID | Notice cited in summary | Retraction PMID |
|---|---|---|---|
| B300-P2-048 | 32027356 | [Concern 32579203](https://pubmed.ncbi.nlm.nih.gov/32579203/) | [32618344](https://pubmed.ncbi.nlm.nih.gov/32618344/) |
| B300-P2-067 | 32976513 | [Concern 33052972](https://pubmed.ncbi.nlm.nih.gov/33052972/) | [38843134](https://pubmed.ncbi.nlm.nih.gov/38843134/) |
| B400-P2-007 | 28963374 | [Concern 32716037](https://pubmed.ncbi.nlm.nih.gov/32716037/) | [34124752](https://pubmed.ncbi.nlm.nih.gov/34124752/) |
| B400-P2-019 | 29601088 | [Correction 36283981](https://pubmed.ncbi.nlm.nih.gov/36283981/) | [40601305](https://pubmed.ncbi.nlm.nih.gov/40601305/) |
| B400-P2-030 | 31065039 | [Correction 31723162](https://pubmed.ncbi.nlm.nih.gov/31723162/) | [41813735](https://pubmed.ncbi.nlm.nih.gov/41813735/) |
| B400-P2-032 | 31085559 | [Correction 37037591](https://pubmed.ncbi.nlm.nih.gov/37037591/) | [39209538](https://pubmed.ncbi.nlm.nih.gov/39209538/) |
| B400-P2-049 | 31711984 | [Correction 34587565](https://pubmed.ncbi.nlm.nih.gov/34587565/) | [35662482](https://pubmed.ncbi.nlm.nih.gov/35662482/) |

## Reading the older fields

The [688 RetractionIn links](../med-links/links.csv) start from 686 articles. Two have two entries each. Of 686 historical related-ID fields, 642 identify a retraction, 11 a concern, 10 a correction and 23 are blank. Related fields allow other actions. B400-P1-047 already identifies its concern explicitly.

[Fields](fields.csv) covers the 21 other actions, 23 blanks and one additional misplaced identifier. **Reciprocal** means the partner record also names the article under the corresponding inverse PubMed relation and has the expected publication type. **Source only** means the article supplies the link and the retained PubMed records lack that confirmation. Of the 21, reciprocal checks support eight of 11 concerns, eight of 10 corrections and 17 separate retractions. Empty evidence cells indicate no separate check for that field.

* Among the blanks, 17 [B600 part 2](../../notices/broad-0600/broad_0600_dispositions.csv) summaries give the correct retraction PMID. For 26339438, two references give the same volume and page, one with PMID 29874330. Five others give only the source DOI. No partner assigned from that DOI.
* Those 17 B600 records and [RECON-B2-032](../../notices/reconciliation/reconciliation_master.csv) have 17 PMCIDs and one PMID in DOI fields. Sixteen identify the retraction. In B600-P2-002 the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC3408049/) links PMC8086604 as a correction and [PMC4948112](https://pmc.ncbi.nlm.nih.gov/articles/PMC4948112/) as the retraction. In B600-P2-023 the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC4704783/) links PMC8262914 as a companion and [PMC8262912](https://pmc.ncbi.nlm.nih.gov/articles/PMC8262912/) as the retraction. These roles come from the article front matter.

## Concern and republication links

[Priority](priority.csv) lists 36 concern links. Sixteen have reciprocal support across 15 notices. Separately, 25 articles also have a retraction link. Of 28 earlier identifier pairs, 25 match [withdrawal records](../../discovery/withdrawn/complete/matches.csv) by article and concern PMID. Prior row IDs indicate paired identifiers regardless of earlier classification. The two tables overlap and should not be added.

Of eight concern links without earlier pairs in these tables, [24614103](https://pubmed.ncbi.nlm.nih.gov/24614103/) has reciprocal links to a [concern](https://pmc.ncbi.nlm.nih.gov/articles/PMC5663360/) and a [correction](https://pmc.ncbi.nlm.nih.gov/articles/PMC5873852/). Both retained notices have front matter only. Resolution remains unknown. The other seven links rely on the carrying records. Two point to 41223024.

Both republication links retain the indexed order with roles unresolved. The [earlier trial comparison](../broad-number-overlap/README.md) concerns 30419103 and 31593271. The former links to retraction 31593277. The latter points to 31593257, a different PMID. The second pair is 42084873 and 42848399. No withdrawal direction or clinical effect follows from these labels alone.

## Check

Run `python3 -B research/abstracts/med-links-review/check.py` for frozen table integrity, row matches and counts. To verify reference DOIs, reverse relations and the two front-matter distinctions, add `--manifest "$MANIFEST" --extra "$EXTRA" --trial "$TRIAL"` as in the [inventory](../med-links/README.md). Include the 390 PubMed files and the two B600 JATS files identified by hash in [check.py](check.py). This offline replay requires retained files. It checks indexed roles, without assessing notice reasons or later updates.
