# Repeated numbers in indexed abstracts

Four pairs warrant checking before treating their estimates as independent evidence. Two describe different asthma studies, one changes the outcome labels in a shared survey and one concerns childhood pneumonia. The screen found **489 record pairs involving 936 records**. Most involve versions or related reports. A numerical match alone establishes neither a common dataset nor how the numbers arose.

[Pairs and reasons](pairs.csv) · [Record links and notices](records.csv) · [Coverage by ID](coverage.csv) · [Source files and hashes](sources.csv)

## Where the numbers need clarification

**98 · Steroids, appetite and weight.** [Berthon et al.](https://pubmed.ncbi.nlm.nih.gov/25640664/) report a 10-day oral prednisolone versus placebo crossover in 55 adults. [Kakavas et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12299733/) describe a 14-day before-and-after inhaled treatment study in 35 adults. They cite Berthon as reference 14. Their abstract and Results present the earlier coefficients, limits and P values as changes in the pilot.

| Measure | Both abstracts, estimate (95% CI) and P | Later Table 2, overall change and P |
|---|---|---|
| Leptin, ng/mL | 0.13 (−3.47 to 3.72), .945 | 0.8 (−3.47 to 3.72), .207 |
| Appetite | −4.93 mm (−13.64 to 3.79), .267 | 0.1 visual score, .473 |
| Energy per day | 255 kJ (−380 to 891), .431 | 34.6 kcal, .079 |

The energy change converts to 144.8 kJ/day. Leptin increases from 10.4 to 11.2 in the table, but the interval midpoint is 0.125. Appetite scales may differ. Beyond the 15-number run, both abstracts also give weight change −0.38 kg (−0.81 to 0.05), P = .083. Table 2 gives +0.01 kg, P = .901. None of these P values crosses .05 between versions. The pilot's exact changes remain unresolved. Only the indexed abstract was checked for the earlier trial.

**46 · School surveys.** The [Haryana abstract](https://pubmed.ncbi.nlm.nih.gov/11284174/) reports five schools, 2,000 screened and 40 cases. The [Sonapur report](https://www.kumj.com.np/issue/20/484-487.pdf) describes three schools, 2,000 screened and 120 symptomatic children. Both name Pokharel PK and Pandey RM. Both abstracts and the latter's Table 3 (p. 486) give the same multivariable odds ratios and 95% limits for passive smoking 3.33 (1.85–7.65), pets 5.5 (1.04–29.15) and absence of windows 4.03 (1.17–13.79). Shared methods could explain similar reporting. The abstracts describe different sites and case counts. Marginal counts cannot reconstruct the adjusted results.

**101 · Mine proximity survey.** The same authors describe 1,499 exposed and 898 comparison residents in 11 communities. [Table 3 in 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4406017/) gives adjusted odds ratios of 1.38 (1.07–1.77) for pneumonia and 2.01 (1.73–2.54) for wheeze. [Table 7 in 2016](https://scielo.org.za/pdf/samj/v106n3/24.pdf) gives those results for emphysema with arrhythmia and emphysema with myocardial infarction, respectively. Both tables also agree on crude ratios, limits and P values. In the later paper, Table 4 gives exposed versus comparison counts of 31/1,468 versus 20/878 and 12/1,487 versus 7/891 (yes/no). The simple crude ratios are **0.927 and 1.027**. Table 7 prints **1.25 and 1.96**. Subsets or weighting could affect that comparison. The shared survey alone does not resolve the outcome labels.

**166 · Childhood pneumonia.** [Bazie et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7718693/) describe Dessie in February–April 2019 (148 cases, 296 controls). [Chanie et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8152354/) describe 28 Amhara health centers in June–July 2018 (296 cases, 592 controls). Both list Wollo University affiliations. The author lists differ. The abstracts repeat three adjusted estimates and limits with different maternal age and occupation descriptions. Table 5 in each paper places 0.03 on age 18–24 and 0.19 on government employment.

* Across 16 rows, 25 of 32 case/control counts double. The seven exceptions are three diarrhea counts and all four parental asthma counts. All 10 nonreference rows retain the same crude and adjusted ratios and limits, 60 numbers in total.
* For absence of a separate kitchen, doubling all four counts preserves the crude ratio 16.43. An ordinary independent-count log interval narrows from 8.05–33.55 to 9.92–27.22. Both tables print 8.05–33.55.
* For diarrhea, later Table 5 lists only 74 + 259 = 333 controls. Using those cells gives 2.29. Substituting the 518 from Table 4 gives 4.58. The printed 4.02 agrees with the earlier counts.
* For parental asthma, the simple crude intervals are 2.08–6.19 and 2.44–5.31. Both tables print 2.08–6.19.

These calculations cannot distinguish reporting errors, weighting or other dependencies. The repeated numbers concern pneumonia risk factors.

## What accounts for the other matches?

| Primary disposition in the ledger | Pairs |
|---|---:|
| Indexed preprint link / possible preprint relationship | 210 / 125 |
| Likely cross-index copies / same DOI without a more specific link | 30 / 10 |
| Updates / reprints / commentary | 21 / 4 / 2 |
| Conference reports / theses | 5 / 2 |
| Parallel reports including possible translations / related studies / reviews | 14 / 16 / 11 |
| Index mismatch / correction / retraction | 1 / 1 / 1 |
| Short runs around rounded estimates and intervals | 32 |
| Different designs, sites, outcomes or samples discussed above | 4 |

* **120** has identical indexed abstracts for two adjacent articles. The journal shows [chronic rhinosinusitis](https://lceh.whuhzzs.com/article/doi/10.13201/j.issn.1001-1781.2018.19.004) on pp. 1459–1463 and [gene expression in allergic rhinitis](https://lceh.whuhzzs.com/article/id/6346288dbe0ce10128993575) on pp. 1464–1468. Only the first fits the indexed text. These journal pages were read online on 29 December UTC and have no local file hashes. The source of the mismatch is unknown.
* **103** repeats three mite associations in [2,661 children](https://pubmed.ncbi.nlm.nih.gov/26404109/) and [3,192 children](https://pmc.ncbi.nlm.nih.gov/articles/PMC7804989/) (Table 4). The reports share an author and similar cohort names. **121** has the same authors but different sample totals. Subset overlap remains possible. **169** reports 614 of 825 in both papers, with four matching areas under the curve in [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7732177/) and [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7860218/). The fifth measure changes. The later reference lists in 103 and 169 lack an exact title or DOI match to the earlier paper.
* The 14 parallel pairs include ten possible translations or edition pairs, two possible DOI changes (163 and 374), and a German report across journals (117). **204** has nearly identical abstracts, the same authors and Table 1 group totals, but separate [July](https://pmc.ncbi.nlm.nih.gov/articles/PMC8294894/) and [August](https://pmc.ncbi.nlm.nih.gov/articles/PMC8376319/) publication records.
* Eight review pairs share author names. **129** matches five pooled outcomes across different author lists. [He and Xu](https://pubmed.ncbi.nlm.nih.gov/31892440/) and [Han and Shi](https://pmc.ncbi.nlm.nih.gov/articles/PMC8501420/) report four trials and June 2019 in their abstracts. The latter's Methods say September. The first trial list was unavailable for comparison. **303** has only one matching surname (Li Y versus Li J) and the same four trials and arm sizes in [preprint Table 1, p. 4](https://assets-eu.researchsquare.com/files/rs-674694/v1/ca2f2d8d-06b7-4931-9ce4-5916ceeb28b7.pdf?c=1642410603) and [journal Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC9837591/), totaling 175. Shared trial inputs can explain repeated summaries.
* **185** has a [correction](https://doi.org/10.18332/tid/141989). It is the only pair here sharing a table fingerprint in the [earlier whole-table screen](https://github.com/rndaom/asthma-audit/blob/a6d17539eac97e35ee962c81628ffe95b31647ad/research/fulltext/patterns/matches.csv) (Table 1). **391** has a [retraction notice](https://www.mdpi.com/2072-6694/17/12/2032) explicitly identifying the paired article. **373** remains a preprint link with a [retraction link](https://pubmed.ncbi.nlm.nih.gov/43225283/) on the journal record.

## Scope and replay

| Europe PMC records | Total | Abstract present | Any numbers | At least six | Eligible | Qualifying windows | Matched IDs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed direct index, 28 December 2026 UTC | 223,698 | 185,293 | 153,204 | 103,097 | 22,292 | 170,224 | 936 |
| [Broad date additions](../../discovery/date-check/README.md), checked 29 December UTC | 53 | 50 | 44 | 36 | 11 | 126 | 0 |

The extension includes only final-window IDs missing from both fixed inventories. It does not enlarge the direct index. The 38,405 direct records without abstract text contribute no windows. Across both sets, 166,945 distinct qualifying strings occurred.

After a four-page pilot (4,000 records, no cross-record hits), we fixed this rule before the full scan. Match six consecutive numbers in abstract order, including at least four distinct signed values with two or more decimal places after trimming trailing zeros. Exclude absolute values .05, .01, .005, .001, .0001 and .025 from the four. Keep them, integers and labels such as 95 in the sequence. Compare strings exactly without rounding. A second implementation reproduced every pair, offset and run length.

[scan.py](scan.py) decodes HTML entities, removes short tags, bracketed integer citations and URL/DOI strings, separates digit-to-digit ranges and drops plain unsigned years 1900–2099. It normalizes minus signs, grouping commas, leading zeros and signed zero. Words, units and inequality signs do not participate. Decimal commas, scientific notation, reference text, subscripts and removed dates or citations can create or conceal matches. No pair was attributed solely to a bibliography in the indexed abstract. No separate reference section was searched. Short matches of six to eight numbers can include two 95 labels and parts of adjacent intervals. We did not estimate chance probabilities or infer intent.

* Coverage uses source and ID with zero-based cache page or `date`. Pairs retain each distinct record combination once, including versions. The longest exact run containing a qualifying window wins, then the earliest one-based numeric offsets in A and B. SHA-256 covers the normalized run joined with single spaces. `uncommon` counts distinct qualifying values across that run.
* The pair evidence includes matching nonempty DOIs, normalized title equality, distinct shared surnames, literal abstract equality and direct indexed links in either direction. Title and surname keys use lowercase decomposed alphanumerics. Shared surnames do not establish identity. Categories and reasons are reading judgments. Without a cited full text, comparisons stop at indexed metadata and abstract context. Unlinked preprint candidates have overlapping titles, author names or abstract wording. Publication and cohort relationships can remain unknown.
* Notices reflect linked errata, retractions and concerns in the cached metadata. On 29 December UTC a second Europe PMC lookup of both IDs for pairs 46, 98, 101, 103, 120, 121, 129, 166, 185, 204 and 391 returned the linked erratum for 185 and retraction for 391. Notice coverage is incomplete and a notice need not affect the matched numbers.

Run `python -B research/abstracts/number-overlap/check.py` from the repository root. It reconciles the ledger to the public indexes, tests normalization, verifies example digests and calculates crude odds ratios and 95% log-Wald intervals. Raw abstracts stay outside the repository.

To reproduce the search with the frozen [inventory cache](../../../scripts/inventory.py), use a private output directory for the additional lookup and scan. The optional `--sources` argument to the checker verifies local copies named as in the source ledger and compares both Table 5s. Fresh queries can change membership, metadata and hashes.

```sh
p=research/abstracts/number-overlap
OUT=$(mktemp -d)
curl --fail --output "$OUT/additions.json" "$(python -B "$p/scan.py" --lookup)"
python -B "$p/scan.py" --extra "$OUT/additions.json" --out "$OUT"
python -B "$p/check.py" --run "$OUT"
```
