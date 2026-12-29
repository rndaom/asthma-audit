# Two corrected letters and a correction notice

29 December 2026 · [Record links](records.csv) · [Changes to counts](counts.csv)

**Treat [PMID 9522785](https://pubmed.ncbi.nlm.nih.gov/9522785/) as a correction notice.** This amends the role assigned in [B600-P2-036](../broad-0600/broad_0600_dispositions.csv#L87). The original audit treated the word “correct” in the PubMed commentary title as a false positive. PubMed lists the publication type as a journal article, but its `ErratumFor` field points to *BMJ* volume 315, page 1565.

The [PMC notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC56723/) has a different title, the same PMID and the same DOI, `10.1136/bmj.316.7132.656p`. Its XML identifies a correction and links the [co-proxamol review](https://pmc.ncbi.nlm.nih.gov/articles/PMC2127964/) at that volume and page as the corrected article, PMID 9437273. Read `pmc2127964` in the old DOI field as the target PMCID. The archived XML contains front matter only. This assessment covers the link and leaves the correction content unclassified.

## Two letters remain correction targets

- **[PMID 12376451](https://pubmed.ncbi.nlm.nih.gov/12376451/)** comments on [PMID 11991916](https://pubmed.ncbi.nlm.nih.gov/11991916/). The [separate notice](https://pmc.ncbi.nlm.nih.gov/articles/PMC139496/) names the letter, PMC1124337, as its corrected article. This link gives no basis to assign the correction to the paper discussed in the letter. [B500-P4-005](../broad-0500/broad_0500_dispositions.csv#L129) remains unresolved for content because the retained notice XML lacks a body.
- **[PMID 19463210](https://pubmed.ncbi.nlm.nih.gov/19463210/)** is a letter with a corrected title marker. Its `ErratumIn` points to *Allergy and Asthma Proceedings*, July–August 2009, volume 30, issue 4, page 462. The citation lacks a partner PMID. [B400-P1-003](../broad-0400/broad_0400_dispositions.csv#L4) remains unresolved for content.

## Effect on the frozen B600 audit

Applying the [original categories](../broad-0600/BROAD_0600_REPORT.md#L25-L60) to this archive changes one of 150 records. False positives fall from 30 to 29 and unknown or access-limited records rise from 70 to 71. The 50 previously missed actions and the three records in the [substantive or asthma subset](../broad-0600/broad_0600_substantive_errata_and_asthma.csv) stay unchanged. The 11 B600 entries in the [historical direct-asthma review](../historical-broad/HISTORICAL_BROAD_REPORT.md) are unaffected. These are overlapping views of the same amendment. The original files and later recovery decisions remain intact.

Run `python3 -B research/notices/record-roles/check.py` to check the [PubMed links](../../abstracts/pubmed-coverage/links.csv), [unkeyed references](../../abstracts/pubmed-unkeyed/references.csv), historical dispositions and counts. Add `--pages DIR --notices DIR` to verify the three retained PubMed pages and two correction headers. Supply the numbered compressed XML directory and the notice archive containing the original broad audit subdirectories. No network access is required.
