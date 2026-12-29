# Repeated numerical results in additional PubMed abstracts

Through 2,072 files, 372,798 requests yielded 372,793 records and **323,863 article abstracts**. We found 539 pairs, including 148 with direct records. The [source inventory](../pubmed-coverage/README.md) also counts 87 book abstracts. Combining the article abstracts with earlier searches gives text for 418,586 of the 509,346 original broad-only IDs.

| PubMed files | New article abstracts | Added pairs | With a direct record |
|---|---:|---:|---:|
| [0 to 119](#files-0-to-119) | 20,264 | 37 | 14 |
| [120 to 359](#files-120-to-359-on-29-december-2026) | 40,378 | 83 | 30 |
| [360 to 719](720/README.md) | 60,710 | 105 | 38 |
| [720 to 1,079](1080/README.md) | 60,688 | 95 | 25 |
| [1,080 to 1,439](1440/README.md) | 60,832 | 106 | 19 |
| [1,440 to 1,799](1800/README.md) | 57,961 | 87 | 16 |
| [1,800 to 2,071](2072/README.md) | 23,030 | 26 | 6 |

[Batch counts and hashes](batches.csv) · [Reproduction](#reproduction) · [Kidney and fracture comparisons from files 360 to 719](../pubmed-comparisons/README.md)

## Across all seven batches

The 539 pairs involve 935 distinct records. Of the 148 pairs involving the direct search, 135 are short matches between different measures. The other 13 comprise six likely related reports, three linked preprints, two shared projects, a shared cohort and a comment on a review. These are record pairs, so a single study can contribute more than once.

Five requests returned no record. The screen uses the main article abstract only. Across the combined searches, 90,760 original broad-only IDs still lack text under this rule. Missing text, reordered numbers and different rounding can all prevent detection. The matches alone cannot establish why results recur.

## Files 0 to 119

The first 120 files yielded **37 pairs**, including 14 with a [direct search](../number-overlap/README.md) record. Thirteen direct pairs matched short runs for different measures. One matched follow-up details in two studies using the same cohort. We found no matching asthma effect in that run.

[Pair decisions](120/pairs.csv) · [Record links](120/records.csv) · [Coverage by request](120/coverage.csv)

### Direct comparisons

**20 · Add Health.** The [positive affect paper](https://pubmed.ncbi.nlm.nih.gov/38564500/) and [loneliness paper](https://pubmed.ncbi.nlm.nih.gov/39831875/) describe the same longitudinal project and 41 outcomes. The nine shared numbers include follow-up times of 11.37 and 20.64 years, Wave IV and V sample sizes of 11,040 and 9,003 and the ages at assessment. The loneliness abstract gives the asthma relative risk separately, beyond the shared sequence. The counts alone do not establish which individuals contributed to each outcome.

**2 and 6.** A [hearing loss study](https://pubmed.ncbi.nlm.nih.gov/34641888/) gives two air pollution hazard ratios of 1.02, with limits of 1.01–1.03 and 1.01–1.04. The same numbers occur in [direct pair 100](../number-overlap/pairs.csv) for two different comparisons. One concerns advertising, medication sales and emergency visits, the other gestational particulate exposure and childhood asthma.

**15.** A [cardiac rehabilitation study](https://pubmed.ncbi.nlm.nih.gov/38037867/) and an [asthma screening study](https://pubmed.ncbi.nlm.nih.gov/42794301/) both give a 12% decrease, ratio 0.88, interval 0.78–0.99 and P of 0.036. One measures mortality hazards, the other the odds of uninterpretable spirometry. **31 and 32** link one healthcare use study to both records in [direct pair 449](../number-overlap/pairs.csv), a paper and its preprint.

### Other matches and limits

Of all 37 pairs, 25 were short matches between different measures, seven had indexed preprint links and two were likely related reports without such links in the sources checked. These two describe Brazilian COVID-19 registers (9) and a UK Biobank accelerometry sample of 59,078 (37). The remainder were the Add Health comparison, two publications of Radiology Case 309 (8, individual example omitted), and a probable index duplicate (24). The [first](https://pubmed.ncbi.nlm.nih.gov/39134364/) and [second](https://pubmed.ncbi.nlm.nih.gov/39964871/) records of the COPD mask study share a title, author sequence and 27 numbers, with the same DOI suffix under different prefixes.

The comparison uses indexed abstracts, author metadata and available publication links. It cannot establish intent, resolve every version history or exclude later corrections. No erratum, retraction or concern link appeared in the fields examined for these 72 matched records. Similar estimates can arise independently, and the rule can miss reordered or differently rounded results.

### First 120 files on 29 December 2026

The first 21,600 requests returned 21,599 records. **PMID 34665448** was absent from file 74. Among returned records, 20,264 had article abstracts. The remaining 1,335 include [PMID 35901227](https://pubmed.ncbi.nlm.nih.gov/35901227/), a book record. The broader inventory also counts its book abstract, which has no numerical tokens under this rule.

We joined the text of each `MedlineCitation/Article/Abstract/AbstractText` section with a space and collapsed whitespace, omitting labels and secondary abstracts. Of 17,433 records with numbers, 12,153 had at least six. The [earlier rule](../broad-extra-overlap/README.md#reproduction) found 33,186 qualifying starts in 4,081 IDs. Each qualifying window contains six consecutive normalized numbers with at least four distinct qualifying decimals.

Two pairs were internal to the new set, 14 involved direct records, 20 involved the [94-page screen](../broad-extra-94000/README.md) and one involved the [first broad selection](../broad-number-overlap/README.md). The 53 date additions were also compared. We excluded pairs of two earlier records. The new abstracts bring combined text coverage under this article rule to **114,987 of 509,346** original broad-only IDs.

## Files 120 to 359 on 29 December 2026

[Pair decisions](360/pairs.csv) · [Record links](360/records.csv) · [Coverage by request](360/coverage.csv)

The next 240 files added **83 pairs**, including 30 with direct records. Of these 30, 25 were short matches for different measures, two had indexed preprint links and three appear to be related reports. We found no repeated asthma effect attributable to two independent studies in this group.

**Asthma outcomes.** In pair 2 the [Melbourne study](https://pubmed.ncbi.nlm.nih.gov/16506437/) gives relative risks of 1.06 (1.01–1.11) and 1.05 (1.01–1.09) for nitrogen dioxide and admissions for COPD and asthma. The [other study](https://pubmed.ncbi.nlm.nih.gov/40369113/) reports the same numbers as odds ratios for early particulate exposure and general health at age 17. Pair 4 matches the estimate for [childhood asthma in girls after caesarean delivery](https://pubmed.ncbi.nlm.nih.gov/30266042/) to a [study of rurality and suicidal behavior](https://pubmed.ncbi.nlm.nih.gov/34792420/). In pair 74, the same ratio, limits and P value concern psychiatric diagnoses comparing [asthma with diabetes in children](https://pubmed.ncbi.nlm.nih.gov/39552816/) and [mortality with dexamethasone](https://pubmed.ncbi.nlm.nih.gov/39587481/). Two more tokens come from the name COVID-19.

**Likely related reports.** Pair 20 links a [survey](https://pubmed.ncbi.nlm.nih.gov/34002884/) and [preprint](https://doi.org/10.22541/au.160373189.96568590/v1) with the same five authors, 633 caregivers and odds ratios for wheeze and nose symptoms. The preprint names the International Study of Asthma and Allergies in Childhood questionnaire. Pair 30 links [reports](https://pubmed.ncbi.nlm.nih.gov/34667467/) of [high-flow treatment](https://doi.org/10.21203/rs.3.rs-111258/v1) with matching failure counts and prognosis estimates. In pair 43 both [article](https://pubmed.ncbi.nlm.nih.gov/35937158/) and [preprint](https://doi.org/10.21203/rs.3.rs-141245/v1) describe 728,282 COVID-19 patients in Latin America. The 22 shared tokens end at the obesity correlation. The preprint then reports an asthma correlation (r = 0.37, P = 0.54) absent from the indexed article abstract. The abstracts cannot establish what appears in the full article or why wording changed.

**Versions and short matches.** Across the 83 pairs, 63 were short matches, seven had explicit preprint links and seven were likely related without a confirmed link here. The other six comprise one shared DOI (13), three parallel journal records (19, 21, 31) and two probable index copies (1, 72). In pairs 13, 19, 21 and 31, one PubMed journal abbreviation identifies the English edition. In pair 31 the [first record](https://pubmed.ncbi.nlm.nih.gov/34720310/) and [second record](https://pubmed.ncbi.nlm.nih.gov/36272908/) both give Medicina intensiva, pages 23–33 and English as the language. They differ in journal abbreviation (Med Intensiva versus Med Intensiva (Engl Ed)), ISSN and DOI. We cannot tell from these fields whether the texts differ. We omit the example numbers for these six pairs. Even the 11-token match in pair 60 has different meanings. The [INSPIRE results](https://pubmed.ncbi.nlm.nih.gov/37999258/) give newborn metabolite fold changes, while the [other study](https://pubmed.ncbi.nlm.nih.gov/41649793/) gives odds ratios for healthcare visits after air pollution exposure. Their third upper limits diverge.

**Corrections.** In pair 11 the [PubMed record](https://pubmed.ncbi.nlm.nih.gov/33334858/) still gives 111,693 participants. [Correction 33782083](https://pmc.ncbi.nlm.nih.gov/articles/PMC8009240/) specifies 11,693 and removes volume units from two FEV1/FVC estimates. Neither amendment touches the shared run, which starts at the confidence limits for a later prevalence odds ratio. See [EXTNB225P1-029](../../notices/extension-next/extension_next_dispositions.csv). We have only indexed correction links for [52](https://pubmed.ncbi.nlm.nih.gov/36721167/), [57](https://pubmed.ncbi.nlm.nih.gov/37195669/) and [63 and 64](https://pubmed.ncbi.nlm.nih.gov/40201284/). Their impact was not established.

**Coverage.** Of 43,200 requests, 43,198 returned records. PMIDs 34701423 and 31648663 were absent from files 196 and 358 respectively. We found 40,378 article abstracts, excluding 17 book records. Of 34,693 records with numbers, 24,333 had at least six and 7,568 qualified with 62,147 starts. Six pairs were internal, nine involved earlier PubMed files, 35 involved the 94 pages, three the first broad selection and 30 the direct search. We used the original broad index for the publication year of PMID 35551494.

## Reproduction

Run `python3 -B research/abstracts/pubmed-overlap/check.py` to check the public coverage, classification counts and pair locators. Folders are named by the cumulative file count and contain only newly screened requests and their matches. File numbers start at zero. Starts and offsets are one-based. Pair numbers are local to each folder. The six-number example starts at the indicated offset within the longest shared run. Hashes of numbers use the space-separated normalized tokens.

A full offline replay requires the retained PubMed request list and XML files, the 94 Europe PMC core pages and the [earlier baseline](../broad-extra-overlap/README.md#reproduction). Keep the replay directory private. It includes eligible numerical sequences. No abstracts or case measurements are distributed here.

```sh
p=research/abstracts/pubmed-overlap
out=$(mktemp -d)
python3 -B "$p/screen_pm.py" --root "$PUBMED" --folder "$CORE" --baseline "$BASELINE" --out "$out" --through 2072
python3 -B "$p/check.py" --run "$out"
```

The script checks the request order, XML and gzip hashes against the receipts and verifies the batch page ledger, coverage and uncompressed sequence hashes against [batches.csv](batches.csv). For each extension, `--resume` reuses verified sequences from preceding batches in the same output directory.
