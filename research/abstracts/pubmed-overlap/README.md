# Repeated numerical results in additional PubMed abstracts

The first 120 files yielded **37 pairs**, including 14 with a [direct search](../number-overlap/README.md) record. Thirteen direct pairs matched short runs for different measures. One matched follow-up details in two studies using the same cohort. We found no matching asthma effect in that run.

[Pair decisions](120/pairs.csv) · [Record links](120/records.csv) · [Coverage by request](120/coverage.csv) · [Batch totals and hashes](batches.csv)

## Direct comparisons

**20 · Add Health.** The [positive affect paper](https://pubmed.ncbi.nlm.nih.gov/38564500/) and [loneliness paper](https://pubmed.ncbi.nlm.nih.gov/39831875/) describe the same longitudinal project and 41 outcomes. The nine shared numbers include follow-up times of 11.37 and 20.64 years, Wave IV and V sample sizes of 11,040 and 9,003 and the ages at assessment. The loneliness abstract gives the asthma relative risk separately, beyond the shared sequence. The counts alone do not establish which individuals contributed to each outcome.

**2 and 6.** A [hearing loss study](https://pubmed.ncbi.nlm.nih.gov/34641888/) gives two air pollution hazard ratios of 1.02, with limits of 1.01–1.03 and 1.01–1.04. The same numbers occur in [direct pair 100](../number-overlap/pairs.csv) for two different comparisons. One concerns advertising, medication sales and emergency visits, the other gestational particulate exposure and childhood asthma.

**15.** A [cardiac rehabilitation study](https://pubmed.ncbi.nlm.nih.gov/38037867/) and an [asthma screening study](https://pubmed.ncbi.nlm.nih.gov/42794301/) both give a 12% decrease, ratio 0.88, interval 0.78–0.99 and P of 0.036. One measures mortality hazards, the other the odds of uninterpretable spirometry. **31 and 32** link one healthcare use study to both records in [direct pair 449](../number-overlap/pairs.csv), a paper and its preprint.

## Other matches and limits

Of all 37 pairs, 25 were short matches between different measures, seven had indexed preprint links and two were likely related reports without such links in the sources checked. These two describe Brazilian COVID-19 registers (9) and a UK Biobank accelerometry sample of 59,078 (37). The remainder were the Add Health comparison, two publications of Radiology Case 309 (8, individual example omitted), and a probable index duplicate (24). The [first](https://pubmed.ncbi.nlm.nih.gov/39134364/) and [second](https://pubmed.ncbi.nlm.nih.gov/39964871/) records of the COPD mask study share a title, author sequence and 27 numbers, with the same DOI suffix under different prefixes.

The comparison uses indexed abstracts, author metadata and available publication links. It cannot establish intent, resolve every version history or exclude later corrections. No erratum, retraction or concern link appeared in the fields examined for these 72 matched records. Similar estimates can arise independently, and the rule can miss reordered or differently rounded results.

## First 120 files on 29 December 2026

The first 21,600 requests returned 21,599 records. **PMID 34665448** was absent from file 74. Among returned records, 20,264 had article abstracts. The remaining 1,335 include [PMID 35901227](https://pubmed.ncbi.nlm.nih.gov/35901227/), a book record. The broader inventory also counts its book abstract, which has no numerical tokens under this rule.

We joined the text of each `MedlineCitation/Article/Abstract/AbstractText` section with a space and collapsed whitespace, omitting labels and secondary abstracts. Of 17,433 records with numbers, 12,153 had at least six. The [earlier rule](../broad-extra-overlap/README.md#reproduction) found 33,186 qualifying starts in 4,081 IDs. Each qualifying window contains six consecutive normalized numbers with at least four distinct qualifying decimals.

Two pairs were internal to the new set, 14 involved direct records, 20 involved the [94-page screen](../broad-extra-94000/README.md) and one involved the [first broad selection](../broad-number-overlap/README.md). The 53 date additions were also compared. We excluded pairs of two earlier records. The new abstracts bring combined text coverage under this article rule to **114,987 of 509,346** original broad-only IDs.

## Reproduction

Run `python3 -B research/abstracts/pubmed-overlap/check.py` to check the public coverage, classification counts and pair locators. Folders are named by the cumulative file count and contain only newly screened requests and their matches. File numbers start at zero. Starts and offsets are one-based. Pair numbers are local to each folder. The six-number example starts at the indicated offset within the longest shared run. Hashes of numbers use the space-separated normalized tokens.

A full offline replay requires the retained PubMed request list and XML files, the 94 Europe PMC core pages and the [earlier baseline](../broad-extra-overlap/README.md#reproduction). Keep the replay directory private. It includes eligible numerical sequences. No abstracts or case measurements are distributed here.

```sh
p=research/abstracts/pubmed-overlap
out=$(mktemp -d)
python3 -B "$p/screen_pm.py" --root "$PUBMED" --folder "$CORE" --baseline "$BASELINE" --out "$out" --through 120
python3 -B "$p/check.py" --run "$out"
```

The script checks the request order, XML and gzip hashes against the receipts and verifies the batch page ledger, coverage and uncompressed sequence hashes against [batches.csv](batches.csv). For each extension, `--resume` reuses verified sequences from preceding batches in the same output directory.
