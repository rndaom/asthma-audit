# Do the participant counts add up?

Across 225 Europe PMC pages, 223,698 records yielded 185,213 nonempty abstracts after excluding 80 records already in the interval review. Specific sentence patterns gave 906 comparisons in 848 records. Of these, 92 comparisons in 88 records failed simple addition. Reviewing the sentences left two unresolved group splits, ten demographic discrepancies and one asthma study where the journal tables resolve the abstract error but introduce further discrepancies. One apparent trial allocation gap was explained by trial reporting. No unexplained randomized treatment allocation gap emerged in this screen.

## Pediatric asthma study with multiple printed discrepancies

[Su et al., PMID 27001656](https://pubmed.ncbi.nlm.nih.gov/27001656/) studied age and allergen sensitization in southern Taiwan. The [journal PDF](https://apjai-journal.org/wp-content/uploads/2016/10/5.-AP0475.pdf) contains the following discrepancies. Table cells were checked visually. The cached record had no linked erratum, and a targeted DOI search for corrections found none. A later or unindexed change remains possible.

| Printed location | Check |
|---|---|
| Abstract, p. 206 | The preschool, school and adolescent counts sum to 360 + 213 + 41 = 614 against 620. Results on p. 207 and Table 2 give 366 preschool children, restoring 620. |
| Methods, p. 207 | The stated study end date of November 31, 2006 does not exist. The intended date is unknown. |
| Table 2, p. 208, non-atopic phenotype | The overall cell gives 320 (45.2%). Age strata yield 199 + 73 + 8 = 280. Sex strata independently sum to 103 + 177 = 280. The complement of 340 atopic children in 620 also gives 280 and 45.2%. |
| Table 2, location | Rural counts of 129, 67, 14 and urban counts of 237, 146, 27 give Pearson χ²(2) = 0.8652, p = 0.64883 for association with age group. The printed p is below 0.001. |
| Table 3, p. 209, D. farinae | School-age count 162 of 213 gives 76.1% versus 62.0% printed. Across ages, 150 + 162 + 33 = 345 versus 315 overall. The count 132 reconciles both fields. |
| Table 3, Grass Mix | 6 + 5 + 0 = 11 versus 10 overall. The reported 1.8% agrees with 11/620, while 10/620 gives 1.6%. |

The location check assumes the same across-age comparison as the surrounding rows. The paper specifies chi-square for phenotype and allergen comparisons and leaves the location hypothesis unclear. An overall urban versus rural comparison against equal frequencies would answer a different question. Under the across-age interpretation, all expected location counts exceed five. The same calculation reproduces the gender row (p = 0.895) and the main phenotype row (p ≈ 5 × 10⁻⁸). The age association for atopic phenotype survives this check. These are inconsistencies in the published report. The inferred values are arithmetic reconciliations only. Individual data and intent remain unknown.

## Other records

- [PMID 11263346, Methods](https://pubmed.ncbi.nlm.nih.gov/11263346/) describes 124 people with chronic cough in a diagnostic study of cough-variant asthma. Bronchial hyperresponsiveness positive and negative counts sum to 35 + 33 = 68, leaving 56 unexplained in the English abstract. The original-language article and possible selection after testing remain unverified.
- [PMID 21821338, Results](https://pubmed.ncbi.nlm.nih.gov/21821338/) reports 923 evaluated and 247 asthma cases plus 671 controls, totaling 918. Five participants remain unaccounted for in that sentence. Full-text exclusions or transcription could explain this.
- [PMID 26632627, preschool wheeze](https://www.ncbi.nlm.nih.gov/books/NBK327178/) lists 1,358 randomized and arm counts totaling 669 + 677 = 1,346. The [EU results register](https://www.clinicaltrialsregister.eu/ctr-search/trial/2009-015626-11/results) accounts for 11 refusals of data use and one child without data. The abstract conflates stages. This was a wheeze population.
- Two demographic gaps have asthma in the title. The healthy reference group in [PMID 19484671](https://pubmed.ncbi.nlm.nih.gov/19484671/) has 23 + 29 = 52 of 64. [PMID 12125503](https://pubmed.ncbi.nlm.nih.gov/12125503/) has 2,342 + 1,385 = 3,727 of 3,817. Sex may be unreported for some people. The other eight demographic flags include mixed populations and incidental asthma mentions. Their full texts were outside this check.

## Coverage and reproduction

[checks.csv](checks.csv) contains the arithmetic. [unequal.csv](unequal.csv) adds a disposition for every failed comparison. Of the 88 distinct records, 39 compared different stages or subsets, 25 picked another cohort, subgroup or group identifier as a count, six mixed stages or studies, three captured only some arms, and one explicitly stated missing demographic information. The remaining 14 records are discussed above. The 45 unequal comparisons with a trial publication tag include repeated records. Tags and title matches are screening aids. A zero difference establishes arithmetic agreement only.

The screen tests positive integer totals of at least ten followed by selected participant terms. It seeks same-sentence case and comparison pairs, parenthesized sex counts, or allocation language with parallel-group cues and two to six labeled counts or explicit two-group patterns. Each part must be smaller than the proposed total. It omits control-only denominators, spelled-out totals, many punctuation variants and cross-sentence comparisons. It can miss real problems and pair unrelated numbers. Overlapping outcomes cannot be assumed additive. Rates from this selected set cannot estimate the prevalence of errors or misconduct.

Run the commands in this directory with the same cached pages and interval queue. The first two regenerate the local CSV and count files. The last command works from the published files alone and checks synthetic parsing examples, arithmetic, coverage and the journal cells transcribed above.

```sh
python -B scan.py
python -B review.py
python -B verify.py
```

Pages and within-page indexes start at zero. Sentence numbers start at one after markup removal and punctuation splitting. Difference equals sum of parts minus proposed total. The digest in [counts.json](counts.json) covers concatenated decompressed page bytes in numeric order. Review decisions are specific to that snapshot.
