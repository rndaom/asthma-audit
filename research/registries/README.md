# Asthma trial registrations and reported outcomes

Snapshot checked 28 December 2026 UTC. Start with [dispositions.csv](dispositions.csv) for one row per registration and [inventory.csv](inventory.csv) for dates, sponsor, enrollment, status and study URL. The [international review](international/README.md) uses additional sources. Registrations, independent trials and publications have different denominators.

## ClinicalTrials.gov coverage

| Search | Records | Posted results | Primary rows in results | All outcome rows | Statistical comparisons |
|---|---:|---:|---:|---:|---:|
| Asthma condition | 5,347 | 1,042 | 2,159 | 9,634 | 8,083 |
| Additional primary or secondary outcome mentioning asthma | 249 | 33 | 109 | 732 | 512 |

The condition cohort includes 3,849 interventional studies, 1,495 observational studies and three expanded access records. A separate title search outside that cohort returned zero. The [wider context review](context/README.md) covers another 1,945 free-text matches, including 18 other-outcome records. The outcome supplement includes other diseases. A flag in a general health, allergy or safety outcome need not bear on asthma treatment.

Of 2,387 completed interventional records in the main cohort with primary completion recorded before 2025, 845 had posted results. Among the other 1,542, the identifier and reference search found possible publication links for 578 and none for 964. A targeted search of the ten largest in the latter group recovered seven probable or direct reports. [Recovery and submission history](unlinked/README.md) shows why search failure does not establish nonpublication. Across all completion years, 459 of 2,683 completed interventional records were first submitted to this registry after the recorded primary completion day or month. Dates were insufficient in 148. Other registries may precede US registration. These counts do not measure legal compliance.

## Findings that affect interpretation

- [PERFORM](PERFORM.md) excluded a site from its main analysis. The supportive tables add 113 lung function contributors and 43 questionnaire responders despite the reported timing of withdrawal. The analysis plan does not explain the difference. Effect estimates have similar direction across analysis sets. The [quality review](duplicates/QUALITY.md) separates author-reported concerns from numerical discrepancies.
- [Overlapping cohorts](duplicates/README.md) include 25 repeated pooled endpoint pairs. Counting KALOS and LOGOS twice would artificially narrow an interval across the null. The [stopped study review](stopped/README.md) reconciles 462 of 462 old records and nine additional stops. It documents apparently overlapping GLITZ cohorts with inconsistent event reports.
- [Biologics](biologics/README.md) covers 61 records. In P043, the per-protocol interval fits the stated equivalence limits. The intention-to-treat interval extends beyond the favorable boundary. [Iranian registration](international/iran/README.md) predates enrollment. The public registration does not settle analysis priority.
- [Five LABA safety trials](safety/README.md) show matching counts in the four individual publications, with an unresolved denominator for the stopped Foradil trial. [Controller and reliever trials](controllers/README.md) include a MANDALA significance difference explained by the two reported analyses.
- [Missing primary measures](missing/README.md) covers all 85 primary rows with no directly parsed numeric value, including four main-cohort rows affected by comma separators. One additional study reports six apparent baseline numbers as day-eight values. [Adverse events](events/README.md) covers 82,308 event cells and all 23 flags. [Measurement review](bounds/README.md) distinguishes two unordered quartile reports from fields that may belong to a different statistic.
- [Statistical checks](STATISTICS.md) cover all 37 range and threshold flags, including a negative p-value, a reproducible doubled directional tail above one, and a risk ratio labeled as an odds ratio. No flag by itself establishes misconduct.

## Search and linkage

[ClinicalTrials.gov API](https://clinicaltrials.gov/api/v2/studies?query.cond=asthma&pageSize=1000&countTotal=true) version 2.0.5, dataTimestamp 2026-12-28T10:00:05. See [fetch.py](fetch.py) for exact AREA expressions, pagination and count checks. Numeric locators in CSV files are one-based within each study and then within each outcome, starting from resultsSection.outcomeMeasuresModule.outcomeMeasures. Append the ID to [the API study path](https://clinicaltrials.gov/api/v2/studies/) for the source JSON. Reference numbers are positions in protocolSection.referencesModule.references. [Registered primary measures](registered-primary.csv) compare current protocol titles to current results after stripping punctuation and case. They cannot test historical outcome switching. For the supplemental cohort use files prefixed additional-.

[Links](links.csv) contains 12,459 study/reference pairs, including background. The search retrieved 8,803 distinct PMIDs from main-cohort references, checked other linked PMIDs and used [PubMed ESearch and EFetch](https://www.ncbi.nlm.nih.gov/books/NBK25501/) with OR batches of up to 90 registry identifiers and 150 articles. All main IDs, supplemental IDs and 19 listed aliases were queried. Main reverse search returned 2,274 PMIDs, including 223 outside the initial list. Raw titles, abstracts and secondary source IDs were searched for identifiers. Registry RESULT, DERIVED and explicit mentions are leads, including reviews, protocols, unrelated citations and pooled reports. BACKGROUND alone is excluded from candidate counts even though misclassification is possible. The PubMed text field combines title and abstract. Unnumbered citations use a local ref number. A paper missing an abstract, an unresolved identity or a number absent from an abstract remains unverified. [Manual links](manual-links.csv) supplement the automated search across six review tables for 82 studies, including unresolved source checks. Other case reports provide further links. Column case_files in the disposition index lists focused tables and does not imply full-text review of every record.

The [shared search](../../data/README.md) yielded 11,607 field mentions of 8,468 IDs. Of those, 1,845 mentions of 1,103 unique IDs directly matched the main cohort before alias resolution. [Outside IDs](external-ids.csv) records all 7,365 other IDs. Of these, 65 matched the asthma stem in outcome fields and all were already in the supplement. The condition stem hit was *nonasthmatic* bronchitis. Of 27 unreturned IDs, two were listed aliases within the cohort, six more resolved individually elsewhere and 19 returned HTTP 404. See [aliases](aliases.csv). A [text versus index discrepancy](index-differences.csv) for EXTRA is discussed in the biologics review.

[Other trial links](other-trial-links.csv) expands 52 study/paper pairs to 64 alternative ID rows. In 38 pairs the paper year predates study start. The remaining 14 have unresolved linkage to another study or cohort. [Publication notices](publication-notices.csv) records PubMed correction relationships for 290 publications, separate from the older asthma index flag in links.csv. Eight retracted and three additional concern-linked publications in this search occurred as background references only. The same paper may have several notices. No conclusion about the validity of a citing study follows from citation alone.

[Abstract comparisons](abstract-checks.csv) screened 15,090 analysis/paper combinations across 284 studies with linked abstracts and numeric estimates and limits. A loose search found 203 triplets within 0.00501 per number, accepting an intervening 90, 95 or 99. The separate [95% interval search](interval-links.csv) required an explicit interval label, study link and compatible printed precision. It allowed scale conversions for differences. It found 104 candidate matches in 70 studies, 57 with paired p-values on the same side of 0.05. These screens overlap, miss formatting variants and may match another population or endpoint by chance. They do not certify agreement. Direct comparisons appear in the focused reports above.

## Reproduction

Run from this directory using Python 3.10 or newer. Use the [shared data](../../data/) files from the same snapshot. Raw downloads stay in scratch directories. The public services are live. Use a fresh directory to repeat a search on a different date. The snapshot validator intentionally rejects count drift.

```sh
python fetch.py
python outcomes.py
python check_statistics.py
python expansion.py
python aliases.py
python inventory.py
python identifiers.py
python crosscheck.py
python consolidate.py
python validate.py
```

The last two steps use the accompanying focused CSVs. Each subdirectory describes its own extraction and review. Full archived histories, inaccessible papers, unindexed studies, attachments and records without usable links remain limits. The complete searches described here are narrower than a full-text or participant-level reanalysis.
