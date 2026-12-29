# Asthma trials behind unkeyed correction references

29 December 2026 · [58 references](screen.csv) · [144 registry associations](registry.csv) · [Crossref checksums](crossref.csv)

**Eight reports warrant a closer look.** All eight describe asthma treatment or challenge studies without an asthma stem in the title. The earlier [correction-trials audit](../../clinical/correction-trials/corrections_audit.csv) did not include them. A citation can establish a correction link while leaving its content unknown.

| Source row | Report | Evidence for follow-up |
|---|---|---|
| 172 | [Pediatric asthma trial](https://pubmed.ncbi.nlm.nih.gov/14712884/) | Randomized comparison with morning peak flow as the primary measure. The correction ID remains unresolved. |
| 71 | [Exercise-induced bronchoconstriction](https://pubmed.ncbi.nlm.nih.gov/11421506/) | Randomized crossover during regular treatment. One candidate notice. |
| 625 | [Baseline treatment strata](https://pubmed.ncbi.nlm.nih.gov/21586508/) | Analysis within a randomized study. The publisher identifies the correction. |
| 150, 895, 935, 974 | [Acute response](https://pubmed.ncbi.nlm.nih.gov/1346562/), [tolerance](https://pubmed.ncbi.nlm.nih.gov/7587422/), [challenge](https://pubmed.ncbi.nlm.nih.gov/8358180/), [crossover](https://pubmed.ncbi.nlm.nih.gov/8970342/) | Short-term randomized comparisons. No assigned correction ID in the frozen inventory. |
| 157 | [Airway challenge](https://pubmed.ncbi.nlm.nih.gov/1430708/) | Randomized indexing, allocation unclear from the abstract. |

## Three page checks

**625.** The publisher’s Crossref records for the [article](https://doi.org/10.1177/1753465811407236) and [corrigendum](https://doi.org/10.1177/1753465812453517) link each other as a correction. The notice abstract identifies the paper without describing the change.

**71.** The [corrigendum](https://doi.org/10.1053/rmed.2001.1183) matches volume 95, issue 9, page 769 and all seven surnames and first initials in order after normalization. Its Crossref record lacks a target relation and references. Treat this as a candidate.

**172.** Two items start on page 728 of volume 58, issue 7. One concerns [clock drawing](https://doi.org/10.1111/j.1368-5031.2004.00277.x). The [letter](https://doi.org/10.1111/j.1368-5031.2004.00279.x) cites the trial, but the indexed record separately lists it as [a comment](https://pubmed.ncbi.nlm.nih.gov/15311734/) alongside an unkeyed erratum. Neither item establishes the correction ID.

## Scope and limits

Of [1,029 direct references](../unkeyed/references.csv) from 994 papers, 166 from 161 papers had a clinical trial publication type or a registry link classified as a reported result. Matching PMID and citation, including grouped CT entries, found 108 references from 106 papers in the earlier audit. That includes access-limited assessments. The remaining 58 references cover 55 papers. Of these, 28 references from 27 papers carry randomized indexing. The study roles in the table and CSV reflect a manual abstract screen. They do not count distinct trials.

The [registry table](registry.csv) covers all associations in the [link inventory](../../registries/links.csv) for the 994 papers, including 78 papers linked to 125 registrations. Of 19 entries marked `RESULT` at source, 16 were classified as reported result links and three lacked abstracts. For nine of those 16 links, spanning six papers, the publication year precedes the recorded study start year. These links alone cannot establish that a paper reports the registered trial. For row 625, the frozen inventory classifies [NCT00463866](https://clinicaltrials.gov/study/NCT00463866) as candidate only. The [publisher-deposited abstract](https://api.crossref.org/works/10.1177/1753465811407236) explicitly names that registration, strengthening the link independently. Background citations alone do not qualify. Rows 65 and 299 illustrate secondary analyses cited as background. Row 240 describes a post hoc analysis without a registry link here.

Frozen statuses remain visible alongside [later notice links](../pmc-crosswalk/links.csv). See [HIST-S2-05](../../notices/historical/historical_recovery.csv#L16) for row 469, [EXTD-069](../../notices/extension/extension_dispositions.csv#L68) for 621 and [HB-014](../../notices/historical-broad/historical_broad_recovery.csv#L15) for 679. Row 790’s 2014 citation is distinct from [two later notices](../actions.csv#L88-L89). Index notes and article access flags do not establish correction content or current availability.

Run `python3 check.py` here to verify the selection and registry counts. With retained files, add `--direct DIR --crossref DIR` for the numbered Europe PMC cache and the seven listed JSON receipts. These checks run offline. The three page checks cover deposited metadata only.
