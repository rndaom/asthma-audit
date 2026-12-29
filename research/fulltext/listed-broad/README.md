# Additional versions from the broader search

The [selection rule](../listed.md) identified 45,004 possible file versions outside the direct-search list and the reserved first-version lists. A match can involve a distant reference to asthma. The counts below refer to files and table entries. Versions of a single paper may have identical entries.

## Files 1 to 1,200

The first 1,200 requests covered 1,176 PMCIDs. The screen parsed 1,195 files and skipped five case reports. Of 886 files with tables, 185 contributed 4,866 comparisons. We checked all ten flagged entries in seven papers using the [source locations and file digests](adjudications.csv).

Seven entries in five papers contain numerical discrepancies. Three other entries are compatible with balancing percentages to 100 or rounding in two steps. None of these ten entries measures an asthma outcome. Four entries repeat earlier checks in a different version of the same paper. The earlier review identifiers are BREV0000-196, BREV10000-046, BREV10000-047 and BREV20000-242. Counting all versions together would count those four questions twice.

One **non-asthma secondary comparison** changes direction if the displayed fractions are used. [Table 3 and Results of a study of admission to intensive care after delivery](https://pmc.ncbi.nlm.nih.gov/articles/PMC13458534/#T3) compare intrapartum cesarean births with severe maternal morbidity in patients with and without a comorbidity. The printed rates are 33.8% and 38.8%. The fractions give 2,395/7,078 = 33.84% and 290/1,324 = 21.90%. Dividing 290 by all 748 intensive care admissions in the second column gives 38.77%, an alternative denominator that answers a different question. In the other column 1,757/7,760 similarly reproduces 22.6% for vaginal births instead of 1,757/7,165 = 24.52%. The two columns reconcile by birth type for both admissions and totals. The comparison concerns the deposited manuscript. The typeset article and individual records were not checked.

The seven papers matched the PMID and DOI pairs in PubMed. No linked correction was found there in this check. The published version lookup listed the three version 2 files as current and only version 1 for the other four papers. These checks cannot rule out later or unindexed corrections. The [file ledger](files.csv) includes all requests, including files with no eligible comparisons.

## Files 1,201 to 2,400

The next 1,200 requests covered 1,181 different PMCIDs. Six files were case reports. Of 916 files with tables, 194 contributed 5,156 comparisons. Checks against the deposited manuscripts found 18 numerical discrepancies in 12 papers. One additional entry in a thirteenth paper could reflect rounding in two stages. The earlier and later versions of [the study of pain and cognition](https://pmc.ncbi.nlm.nih.gov/articles/PMC12404075/) both contain the two Table 2 discrepancies. Its Results give a negative estimate where the table shows a positive one.

The asthma-related entry concerns maternal education, a baseline characteristic. [Table 1 of the childhood wheeze paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3056274/) shows 35/102 as 35.4%. That percentage fits 35/99, consistent with the 35 and 64 responses in Table 2. A separate check of that paper found a difference in the prevalence of current wheeze. The abstract gives 21.6%, while Tables 1 and 3 give 19 children with wheeze and 82 without, or 18.8%. The 21.6% also appears for maternal asthma (22/102). The reason for the discrepancy remains unknown. This comparison does not establish a change in the association with exhaled nitric oxide.

Outside asthma, two [frailty estimates in Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11219267/) sit above their printed intervals. Both estimates appear in the Results. Impact in those review rows refers to the reported size of those secondary associations. It does not establish a reversal of the paper’s overall conclusion. In [the risk score paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13390298/), the numbers in Table 4 do not establish whether the ranking in the abstract would change.

The thirteen PMID and DOI pairs matched PubMed. The check found linked correspondence for PMID 37495014 and no linked correction for the thirteen. The version inventory covers deposited files only. Publisher updates could be missing.

## Recheck from the repository root

```sh
python3 research/fulltext/listed.py broad verify
python3 research/fulltext/verify_reviews.py listed-broad 0 2400 listed-broad
```

The first command checks the export against the selection order. The second compares each reviewed entry with the flagged rows and file fingerprints. Neither command retrieves patient data or re-reads the articles. To check an original table, open the exact XML address in the review row, verify its SHA-256 digest and count rows from one including headers.
