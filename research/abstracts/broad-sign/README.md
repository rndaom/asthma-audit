# Detached minus signs in the broad search

All **216 pairs between the direct and broad-only searches** kept the same longest numerical match. Joining separated minus signs added three pairs among broad-only records. Two come from a previously examined comparison and the third links two versions of a study. No pair was lost.

[Pair comparison](pairs.csv) · [Changed inputs](changed.csv) · [Direct-only results](../direct-sign/README.md)

## Three additional pairs

* [Yadav et al.](https://pubmed.ncbi.nlm.nih.gov/32143673/) and their [indexed preprint](https://europepmc.org/article/PPR/PPR133431) describe self-management in 238 people with COPD and other conditions in rural Nepal. All nine numbers match, including the mean score 45.31 and coefficients −0.43 and −5.22. Only the journal record separates these signs from the numbers. The preprint links to the article. Count them together.
* The [Zhang journal abstract](https://pubmed.ncbi.nlm.nih.gov/34983482/) now matches six numbers in both [its preprint](https://doi.org/10.21203/rs.3.rs-312327/v1) and the [2019 Xiong abstract](https://pubmed.ncbi.nlm.nih.gov/31694093/). Those two already matched. The six numbers describe one estimate. The [sleep apnea comparison](../nonmed-respiratory/README.md) checks the tables and explains why participant overlap and the reason for the match remain unresolved.

The retained fields checked on 29 December 2026 showed no indexed correction for those five records. Later or unlinked changes remain possible. Among the other matches, [PMID 37507580](https://pubmed.ncbi.nlm.nih.gov/37507580/) has two indexed erratum links ([37612533](https://pubmed.ncbi.nlm.nih.gov/37612533/) and [41071367](https://pubmed.ncbi.nlm.nih.gov/41071367/)). Their effect on that comparison is unknown.

## What changed

The earlier ledgers contain 1,440 rows and 1,429 distinct unordered pairs. Eleven rows repeat pairs across searches. Of the 19 pairs involving a changed record, eight longest runs stayed identical, six lengthened, one shortened and four changed signs at the same positions. Ten revised matches link preprints to articles. The other links two preprints of [one article](https://pubmed.ncbi.nlm.nih.gov/35840908/). Counting the three additions gives **1,432 record pairs**. Separate records need not represent independent studies.

The [sign rule](../nonmed-respiratory/sensitivity.py) joins a detached ASCII or Unicode minus after an equals sign, opening parenthesis or opening square bracket. The [six-number rule](../number-overlap/README.md) and markup handling stay fixed. The [journal record](https://pubmed.ncbi.nlm.nih.gov/33546711/) and [preprint](https://europepmc.org/article/PPR/PPR275964) that shortened from 13 to 12 numbers illustrate a limit. The rule recognizes the detached minus before a day count in the journal but misses a nonbreaking hyphen in the preprint.

## Coverage and checks

We used [429,125 broad-only IDs with text](../pubmed-recheck-overlap/README.md) and the 223,698 original direct records as references. We excluded direct-only comparisons, self-matches, date additions and unlisted IDs. The 432,991 broad inputs preserve earlier versions and section boundaries. We kept the [first selection](../broad-number-overlap/README.md) and the first occurrence per ID on [94 additional pages](../broad-extra-94000/README.md), including 3,147 IDs with earlier text. We joined [main article sections](../pubmed-overlap/README.md), kept [secondary and book sections](../pubmed-other/README.md) separate and retained the [non-MED exclusions](../nonmed-overlap/README.md), including 2,377 repeats. Previously discarded variants could respond differently.

The rule changed 2,279 signs in 1,023 broad inputs from 990 IDs. Qualifying six-number windows gained 28 starting positions and lost three (570,513 to 570,538). The same 71,175 broad IDs qualified. For each rule we compared all eligible variants of changed IDs to each other and to unchanged eligible inputs, keeping the longest run per unordered pair. Ties favor earlier positions in sorted ID order, then the run digest.

Run `python3 -B research/abstracts/broad-sign/check.py` from the repository root to reconcile the aggregate counts and earlier matches. The CSVs record zero-based pages or first-selection source hashes and section numbers, one-based token positions and SHA-256 digests of space-separated values. The check uses the archived ledgers and the changes tabulated here. Repeating the text extraction requires the original snapshots.
