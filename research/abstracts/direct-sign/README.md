# Detached minus signs in the direct search

Joining a separated minus sign to its number retained **all 489 original pairs** and added **one pair**. The new match links two versions of one study. Three existing matches grew longer. This sensitivity check leaves the [original screen](../number-overlap/README.md) unchanged.

[Changed records](changed.csv) · [Old and new matches](pairs.csv) · [Original pair decisions](../number-overlap/pairs.csv)

## What the additional match means

The [6 June 2022 preprint, version 2](https://doi.org/10.21203/rs.3.rs-1657224/v2) and [30 September 2022 article](https://pubmed.ncbi.nlm.nih.gov/36180514/) by Tashiro et al. describe a retrospective study at Saga University Hospital with 193 participants with asthma and 2,159 without. The title and eight authors agree. [Europe PMC](https://europepmc.org/article/PPR/PPR502843) links the versions in both directions based on title and first author. Count the reports together.

The eight matching numbers include two correlations with body mass index among participants with asthma. For forced expiratory volume in one second (FEV1), r = −0.21 and P = 0.003. For forced vital capacity (FVC), r = −0.15 and P = 0.04. Both indexed abstracts separate the first minus from its number, and only the journal record separates the second. The other tokens include FEV1 subscripts, a P threshold and 95. Compare the [preprint PDF](https://assets-eu.researchsquare.com/files/rs-1657224/v2/04eb3910-8089-4be3-8eef-d1c538671253.pdf?c=1654535654), pages 2, 5 and 18–19, Figure 3a,b, with the [journal Results and Figure 3a,c](https://pmc.ncbi.nlm.nih.gov/articles/PMC9525285/#Fig3). The journal adds panels for percent predicted. Both correlations permit the printed P values under ordinary two-sided Pearson tests assuming all 193 observations.

A separate adjusted FVC comparison within the asthma group differs across versions. The preprint abstract puts the coefficient outside its interval even allowing for two-place rounding.

| Source | FVC coefficient (L) | 95% interval | P |
|---|---:|---:|---:|
| Preprint abstract, page 2 | 0.11 | 0.01–0.02 | 0.02 |
| Preprint Results and Table 4, pages 5 and 7 | 0.11 | 0.01–0.21 | 0.02 |
| Journal abstract, Results and [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9525285/#Tab4) | 0.12 | 0.02–0.22 | 0.02 |

The preprint adjusts for age, sex and smoking history (pages 12–13). The journal adds inhaled corticosteroid dose. The corresponding FEV1 estimate remains 0.13 L, with the upper limit changing from 0.21 to 0.22 L. We cannot attribute the changes to one factor or recover the fit from these summaries. The [earlier check](../../replications/rounding-followup/README.md) concerns a different Table 5 percentage. We found no indexed correction link among the matched records in the retained fields checked on 29 December 2026. Later or unlinked updates remain possible.

## Scope and limits

We used the 223,698 original direct records, including 185,293 with nonblank abstract fields. We excluded the 53 date additions and all broad-only records. The [sign rule](../nonmed-respiratory/sensitivity.py) joins a detached ASCII or Unicode minus only after an equals sign, opening parenthesis or opening square bracket. Markup, section handling and the six-number rule stay fixed. Other detached signs can still be missed, including the interval limits after “CI” and “to” in pair 178.

The change assigned 447 minus signs across 227 records. Qualifying windows changed in 90 records. Their total across the search rose from 170,224 to 170,228. Eligible records rose from 22,292 to 22,293. [PMID 41399491](https://pubmed.ncbi.nlm.nih.gov/41399491/) gained eligibility because −0.47 and 0.47 now count separately. It had no match.

Of the 489 original pairs, 482 involved no changed record. In the remaining seven, pairs 171, 178 and 289 grew from 25 to 28, 14 to 16 and 8 to 18 numbers respectively. Four longest matches were unchanged. All seven involve preprints. For 178 and 215 similar titles and overlapping authors suggest related versions, but the cached fields gave no explicit link. Numerical agreement alone cannot identify shared participants or explain why results agree.

## Reproduction

Run `python3 -B research/abstracts/direct-sign/check.py` from the repository root. It checks the two frozen input files, coverage, affected pairs, prior positions and digests, and the conditional Pearson calculation. Append `--direct "$DIRECT"` to replay from the original private direct pages `00000.json.gz` through `00224.json.gz` with their `.json.meta` files. No date supplement or network access is needed.

The replay compares changed streams with one another and with unchanged eligible streams separately under each rule. It checks all changed-record rows and both sets of longest runs against the CSV files. Page numbers start at zero and token positions at one. Hashes use space-separated normalized numbers. A blank original pair number means a newly matched pair. Blank relation fields indicate no indexed link between the records in the snapshot.
