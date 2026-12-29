# Asthma research integrity audit

[Coverage and queue](COVERAGE.md) · [Trial results](research/registries/README.md) · [Publication notices](research/notices/REPORT.md) · [Vitamin D reviews](research/clinical/vitamin-d/report.md) · [Supplement inventory](research/supplements/README.md) · [Review criteria](PROTOCOL.md)

The goal is to examine every discoverable asthma research record, record which checks were possible and document each unresolved limit. The initial inventory uses records indexed through 28 December 2026. Newly discovered sources and later updates get separate counts. A search result, a substantive review and a finding are three different things.

## Latest work done

**29 December 2026**

- [Childhood asthma and rhinitis](research/replications/childhood-tables/README.md) — In the age-nine study, all 15 asthma percentages matched the counts. A rhinitis odds ratio of 0.36 fell outside its printed 95% interval of 0.53 to 8.45.
- [Emergency visits in New York City](research/replications/ed-visit-shares/README.md) — For March 7–June 7 in 2020 versus 2019, asthma visits ending in discharge fell 76.5% among patients under 21 in the study. Their share fell from 4.58% to 3.76%, a relative decline of 18.1%. All four asthma ratios matched the table.
- [Asthma at five years](research/replications/asthma-follow-up/README.md) — The per-protocol counts support the reported 13.9 percentage point difference, which falls outside the printed 95% interval of 1.3 to 7.9. A normal approximation gives 1.3 to 26.5 points. The [two-year counts](research/replications/asthma-follow-up/fieldwork.md) give an unweighted difference of 1.35 points versus the reported 0.2. Both two-year intervals include zero.
- [Network meta-analysis](research/supplements/content-next/network/README.md) — The recalculation matched all seven summary rows and 42 comparisons. Counting a repeated control group once reproduced the published total of 10,892 participants.
- [Broader literature screen](research/fulltext/broad-review-255000/README.md) — Reached 260,000 retrieval attempts. The latest 5,000 yielded 161 flags in 49 articles. The review found 122 numerical or table discrepancies in 41 articles. One misplaced column heading accounted for 37 flags. None of the flagged entries measured asthma separately.
- [Additional article versions](research/fulltext/listed-broad/README.md#files-38401-to-39600) — The latest 1,200 of 39,600 file requests yielded 26 flags in 16 files from 15 papers. The review found 21 discrepancies in 12 papers.
- [Records without retained abstract text](research/abstracts/broad-text-gaps/README.md) — Among 80,221 such records unique to the broader search, the full-text screen parsed XML for 12,595 and compared numbers for 627. These counts use the 225,000 and 30,000 request cutoffs.
- [Supplement inventory](research/supplements/README.md) — Of 4,397 listed spreadsheets, 306 were opened and 303 had at least one check. [Rounding twice](research/supplements/content/regression/README.md) can explain a borderline result in one table. In another, the [reported p-value cutoff](research/supplements/content/event-counts/README.md) remains incompatible with two rank-sum calculations under the stated assumptions.

## Check the findings

Start with [pregnancy counts in Table 1 and Figure 2](research/replications/pregnancy/figure.md) or [annual inhaler prescriptions](research/replications/canisters/README.md). Both checks use published aggregate numbers. Discrepancies alone cannot establish intent.

The [direct article screen](research/fulltext/direct/summary.json) attempted 41,432 files and made at least one numerical comparison in 6,938. The [review breakdown](research/fulltext/direct/reviewed.csv) identifies 187 directly asthma-related articles with at least one discrepancy, including minor reporting issues. The checks cover selected table formats and cannot estimate the error rate across all asthma research.

## Work in progress

- **Literature** — collect Europe PMC identifiers, expand with other indexes and citation links, and reconcile overlaps. Retain records with incidental mentions for relevance screening.
- **Trials** — compare registration, outcomes and linked publications in [registries](research/registries).
- **Publication notices** — link corrections, withdrawals, expressions of concern and retractions to original papers in [notices](research/notices).
- **Clinical synthesis** — check denominators, pooled estimates and use in [reviews and guidelines](research/clinical).
- **Replication** — recalculate published summaries, look for alternative explanations and record negative checks in [replications](research/replications).

## Evidence standard

Keep the source link, identifier, precise location, inputs, method, disputed claim, possible ordinary explanations and unresolved evidence for each case. Independent calculations should be reproducible. A mismatch can justify a correction request. Intent requires separate evidence. Retraction, missing results, poor reporting and criminal misconduct are different categories. Do not generalize selected findings to the entire field or use these checks to change medical care.

Keep public metadata, aggregate calculations and original commentary here. Exclude patient-level records, credentials, private communications, downloaded articles and unreviewed working material. A publisher access flag alone does not establish that every copy is inaccessible. Record a failed source, reason and recovery route before closing any access question.

## Findings to read first

A [dupilumab review](research/clinical/dupilumab-check.md) converted seven trial comparisons in a way that exactly fits a mix-up between two logarithms at the precision shown. In one comparison, the original trial reported 47.7% fewer severe attacks per year. The review plot implies 24% fewer. [Three later publications](research/clinical/dupilumab-citations/README.md) repeated estimates from this review. Removing its row from the 2025 synthesis of multiple drugs barely moved the pooled ratio, from 0.554 to 0.549. The original calculation files would be needed to establish how the numbers were produced.

The [pediatric inhaler comparison](research/clinical/inhalers-check.md) gives an unusually precise lung-function difference. Using the two trials’ adjusted contrasts, the approximate difference is −0.023 L and its interval includes zero. This test addresses a difference between the inhalers. The original trials also asked a separate question about noninferiority.


| Question | What the evidence shows |
|---|---|
| [Which deaths did the review count?](research/replications/cardiovascular-mortality/README.md) | Five of 14 entries appear to measure whether heart conditions predict death from any cause among people with asthma. The review asked whether people with asthma were more likely to die of cardiovascular disease than people without asthma. Removing the five leaves a positive association, with more uncertainty in some comparisons. |
| [Are these two independent studies?](research/replications/vitamin-d-overlap/README.md) | Two vitamin D reports describe different sites and years. All 40 numbers across eight distinct comparisons match, including a p-value above 1. The later report cites the earlier one. |
| [Can a subgroup be larger than the whole?](research/replications/childhood-exacerbations/README.md) | One childhood asthma cohort has 95 children without a recent attack overall but 107 in a single subgroup. The main association still appears when we leave that cohort out. |
| [Why do 43 responders reappear?](research/registries/PERFORM.md) | A trial team reported falsification evidence at one site. An alternative analysis adds 113 lung-function records and 43 responders despite reported early withdrawal. [Timing and visit definitions](research/enforcement/perform-timing.md) remain unresolved. The main analysis excluded this site. |
| [What happened at VESTRI?](research/enforcement/us.md) | A criminal case is linked to one participating clinic. Removing a [109-participant center](research/enforcement/vestri-site.md) did not change the event counts. Its identity remains unconfirmed. |
| [Did a review overstate a benefit?](research/intervals/40535465.md) | A prenatal vitamin D review prints an estimate outside its own interval. That number leads to 125 fewer cases per thousand in its table. The results section implies about 13 fewer, with uncertainty spanning benefit and harm. |
| [Do pediatric study results add up?](research/replications/column-c/README.md) | In one study 45 of 46 reported test pairs disagree under standard assumptions. [Three more studies](research/ratios/report.md) passed a separate immune ratio check, while one had a different statistical problem. |
| [Did retracted findings travel?](research/citations/README.md) | In a selected set of 44 citation links, one review counted a retracted study in a narrative synthesis. Some citations could only be checked at reference level. |
| [Does the FDA briefing agree with its slides?](research/montelukast/README.md) | The montelukast denominator is unclear in one passage. [A subgroup](research/montelukast/challenge.md) could explain the discrepancy. Two events are insufficient to infer a drug effect. |
| [Do South Korean pregnancy counts match Table 2?](research/replications/pregnancy/README.md) | In 1,381,845 deliveries, Figure 2 and Table 1 disagree by 41,455 deliveries, S4 reports more multiple pregnancies (25,753) than full Table 1 (22,110), and four Table 2 P-values cannot be reconciled under ordinary count rounding. See also [independent challenge checks](research/replications/pregnancy-challenge/README.md). |
| [Are annual reliever-inhaler averages feasible?](research/replications/canisters/README.md) | All 22 published annual canister means (and SDs) fall below the mathematical minimum for the printed counts in every year; coding the six bins 0–5 matches 22/22 means and 21/22 SDs. Access limits prevent checking three of seven citing articles in full. |
| [Does one eosinophil point double biologic switching?](research/replications/switch-effect/README.md) | In 116 omalizumab users, both printed sputum-eosinophil odds ratios (1.91 and 1.53) exceed their own confidence intervals (1.035–1.158 and 1.032–1.212); exponentiating the coefficients gives 1.09 and 1.12. Two citing reviews could not be verified in full. |
| [Do SCIT trial tables match 90 participants?](research/replications/scit-rct-review/README.md) | In a 2014 immunotherapy trial (`PMC3919950`), Tables I–II match `n=30/30` (`df=58`) rather than the stated `N=90` (`df=88`), and 10 post-baseline `t,P` pairs fail standard and one-sided bounds. The trial is cited by the 2020 EAACI guide and 2020 NAEPP asthma guidelines. |

## Sources and scope

[Search methods and coverage](data/README.md) · [Registry inventory](research/registries/inventory.csv) · [Published interval checks](research/intervals) · [Dataset overlap](research/datasets) · [Inhaler identifiers](research/product)

[US federal findings](research/enforcement/ori.md) · [Canada](research/enforcement/canada.md) · [UK](research/enforcement/uk.md) · [Japan](research/japan) · [Spanish and Portuguese records](research/latam) · [Financial disclosures](research/disclosures-gina) · [Selective reporting studies](research/disclosure)

## Additional checks

- The [never-smoker analysis](research/replications/tyg/README.md) tests whether one study’s event counts and hazard ratios can describe the same groups. The [correction pairs](research/relations/paired/README.md) and [erratum references without IDs](research/relations/unkeyed/README.md) distinguish confirmed links from search leads.

- [Clinical reviews and guidelines](research/clinical/README.md) include an independent [zinc sensitivity analysis](research/clinical/zinc-sensitivity/report.md). Its conclusions depend on which studies and uncertainty methods are used.
- The [international trial index](research/registries/international/README.md) links 9,763 WHO representatives to national records. The 4,923 matching WHO rows refer to 4,918 distinct US IDs after aliases are merged.
- [Notice reconciliation](research/notices/reconciliation/RECONCILIATION_REPORT.md) separates corrections, false matches and missing data. An [article-side check](research/relations/README.md) found further journal warnings, including one for an [infant feeding study included in a 2024 meta-analysis](research/enforcement/formula.md). The [citation follow-up](research/notices/downstream/DOWNSTREAM_REPORT.md) distinguishes references from affirmative use. A bibliography entry cannot tell us what the authors believed.
- [Unusually narrow intervals](research/precision/README.md) and [aggregate spreadsheet checks](research/supplements/content/README.md) are separate screens. [Table retrieval](research/recovery/README.md) shows how the version number can account for apparently missing papers.

- The [publication notice ledger](research/notices/REPORT.md) covers 645 initial records and 102 additional candidates. These include corrections and false matches. Some classifications rest on metadata. The validation log identifies 86 dates recorded at partial or nonstandard precision.
- The [registry audit](research/registries/README.md) separates the 5,347 asthma condition records from 249 more records with asthma outcome measures. See [safety and validity exclusions](research/registries/duplicates/QUALITY.md) for the underlying sources.
- The [three-year trial](research/intervals/chawes.md) reports 69 asthma diagnoses while its two groups sum to 79. The [six-year trial check](research/intervals/vdaart-check.md) traces another discrepancy through a review. Neither reconstruction establishes the cause of the discrepancy.

## Find a paper or check the counts

| Question | Where to look |
|---|---|
| Which papers triggered a table check? | [Paper index](research/replications/direct-index/papers.md) and [downloadable table](research/replications/direct-index/papers.csv) |
| What does a flag mean? | [Methods and limits](research/fulltext/README.md) and [direct review totals](research/fulltext/direct/reviewed.csv) |
| How far has the broader search progressed? | [Retrieval totals](research/fulltext/broad/summary.json) and [reviewed batches](research/fulltext/broad/reviewed.csv) |
| Which flagged cells actually involve asthma? | [First 100,000 broad records](research/replications/broad-asthma-cells/README.md) · [100,001–170,000](research/replications/broad-asthma-cells-100001-170000/README.md) · [170,001–200,000](research/replications/broad-asthma-cells-170001-200000/README.md) · [200,001–215,000](research/replications/broad-asthma-cells-200001-215000/README.md) · [215,001–230,000](research/replications/broad-asthma-cells-215001-230000/README.md) · [230,001–245,000](research/replications/broad-asthma-cells-230001-245000/README.md) |
| Which abstract results were checked? | [Original interval checklist](research/intervals/queue.csv), [estimates recovered after text cleanup](research/abstracts/markup-recovery/README.md) and [broad-only text coverage](research/abstracts/pubmed-recheck-overlap/README.md) |
| What does the P value next to an interval test? | [Abstract context](research/abstracts/context-recheck/README.md) and [meta-analysis figures and endpoints](research/abstracts/context-recheck/meta.md) |
| What if a notice lacks a PubMed identifier? | [Reference checks](research/abstracts/pubmed-unkeyed/README.md), [Thorax](research/relations/thorax-16055613/README.md) and [European Respiratory Journal](research/relations/erj-corrections/README.md) |
| Which records fell outside the abstract checks? | [Missing text and shared DOIs](research/abstracts/broad-text-gaps/README.md), [notice links outside the PubMed queues](research/abstracts/med-links/README.md) and [notice types](research/abstracts/med-links-review/README.md) |
| What about manuscripts and later versions? | [First 830 additional paths](research/fulltext/direct-versions/README.md), [expanded inventory](research/fulltext/listed.md), [direct checks](research/fulltext/listed-direct/README.md) and [broader checks](research/fulltext/listed-broad/README.md) |
| Which supplementary tables were checked? | [File listing status](research/supplements/article-status.csv), [spreadsheet inventory](research/supplements/objects.csv) and [review methods](research/supplements/README.md) |

The first direct pass raised 1,093 flags in 399 papers. Source checks classified 554 as numerical or table discrepancies, 231 as having plausible explanations and 268 as misread tables. The initial review left 40 unresolved. The 554 discrepancies appeared in 303 papers, including the 187 directly related to asthma. One table can trigger several checks.

Through 260,000 retrieval attempts, the [broader review ledger](research/fulltext/broad/reviewed.csv) records 9,897 flags in 3,109 articles. Of these flags, 5,957 were numerical or table discrepancies in 2,533 articles, 1,283 had plausible explanations, 2,593 were parsing errors and 64 remained unresolved. These are counts from selected tables across many topics. They cannot be used to estimate an error rate in asthma studies.

**Asthma variables account for 48 flagged cells in 41 papers.** Of those, 31 cells in 28 papers had discrepancies, six had plausible explanations and 11 were parsing errors. Only one flagged regression used asthma as the outcome.

| Retrieval attempts | All flags | Cells reporting asthma separately | Discrepancies | Plausible explanations | Parsing errors |
|---|---:|---:|---:|---:|---:|
| [1–100,000](research/replications/broad-asthma-cells/README.md) | 3,852 | 24 | 16 | 3 | 5 |
| [100,001–170,000](research/replications/broad-asthma-cells-100001-170000/README.md) | 3,137 | 9 | 8 | 0 | 1 |
| [170,001–200,000](research/replications/broad-asthma-cells-170001-200000/README.md) | 986 | 6 | 2 | 2 | 2 |
| [200,001–215,000](research/replications/broad-asthma-cells-200001-215000/README.md) | 671 | 5 | 4 | 1 | 0 |
| [215,001–230,000](research/replications/broad-asthma-cells-215001-230000/README.md) | 509 | 1 | 1 | 0 | 0 |
| [230,001–245,000](research/replications/broad-asthma-cells-230001-245000/README.md) | 339 | 3 | 0 | 0 | 3 |
| 245,001–260,000 | 403 | 0 | 0 | 0 | 0 |

The [first](research/fulltext/broad-review-245000/README.md), [second](research/fulltext/broad-review-250000/README.md) and [third](research/fulltext/broad-review-255000/README.md) batches in the last row had no flags reporting asthma separately. One flagged row combined COPD and asthma.

The three flags from attempts 230,001–245,000 come from one [occupational study](research/fulltext/broad-review-240000/README.md#asthma-and-respiratory-outcomes). The table uses a slash to separate “no” and “yes” counts. For example, 106/8 means eight of 114 respondents reported diagnosed asthma, matching the printed 7%.

Attempts 215,001–230,000 yielded one standalone asthma flag. A [baseline comparison](research/fulltext/broad-review-215000/README.md#asthma-and-the-version-overlap) gives 4/28 as 15% (calculated 14.29%). The [same entry in version 2](research/fulltext/version-overlap/README.md) counts once across versions.

In the [maternal age comparison](research/fulltext/broad-review-200000/README.md#clinical-asthma-variables), 10/29 gives 34.48% versus 15.9% printed. The other group had 29/154 (18.83%). Using the count instead of the printed percentage reverses which group has the higher observed proportion. The counts give a two-sided Fisher P of 0.0814, consistent with the reported 0.08.

The 986 flags in 341 articles from attempts 170,001 to 200,000 include six cells in five rows reporting asthma separately. Two cells have discrepancies. In the [surgical risk table](research/fulltext/broad-review-170000/README.md), a positive coefficient appears alongside an odds ratio below one. A reversed sign or contrast could reconcile the figures. In the [anaphylaxis study](research/fulltext/broad-review-185000/README.md), the table and Results give 10.2% for asthma while 137/1,411 gives 9.71%. Neither row estimates a treatment effect on asthma.

Rounding in two steps gives [3.9% for 3/78](research/fulltext/broad-review-190000/README.md) and [12.4% for 10/81](research/fulltext/broad-review-195000/README.md). The screen misread two cells in [another table](https://pmc.ncbi.nlm.nih.gov/articles/PMC10414638/). The slash in “0 / 2” separates counts by sex. The percentages agree with 2/60 and 2/30.

## Further source comparisons

- [Repeated flags across versions](research/fulltext/version-overlap/README.md) — Across 85 papers, 228 flags in later versions matched 223 distinct first-version entries. Adding the two ledgers would double-count some entries.
- [Cohort denominators](research/replications/cohort-odds/README.md) — All eight crude odds ratios for asthma or wheeze and their 95% intervals matched when calculated with the number of children who had data for each outcome.
- A [pediatric intensive care follow-up](research/replications/admission-tables-7212209/README.md) checked how group size affects the comparisons after a table reported a p value of 2.25.
- [3Mg trial follow-up](research/abstracts/context-recheck/nebulized.md) — Reproduced two different pooled estimates by distinguishing any hospital admission within seven days from a subsequent admission. Both confidence intervals include one.
- [Regression column checks](research/replications/regression-columns/README.md) distinguish a transformed univariate SE column in `PMC8339740` (leaving 12/12 multivariate rows consistent) from irreconcilable multi-column contradictions in `PMC7027329` Table V. See also [immunotherapy and later versions](research/replications/scit-rct-review/README.md) and [screening and smoking-group labels](research/replications/lung-screening/README.md).
- [Emergency visit review](research/replications/pollution-visit-review/README.md), [autoimmune and immunotherapy supplements](research/replications/autoimmune-asthma-review/README.md), [mental health review](research/replications/mental-health-review/README.md) and [vaccine cohort tables](research/replications/x122/README.md).
- [Repeated table values](research/fulltext/patterns/matches.csv) and [pair-by-pair review](research/replications/direct-table-reuse/README.md). The 15 matches across 22 articles include five corrections or reprints, four repeated deposits or co-publications, three cited cohort or reference tables and three overlaps with authors in common.

<details>
<summary>Detailed comparisons by topic and batch</summary>

| Topic | Reports |
|---|---|
| Possible changes to a conclusion | [1](research/replications/direct-asthma-yes-1/README.md) · [2](research/replications/direct-asthma-yes-2/README.md) |
| Multiple flags in one paper | [1](research/replications/direct-asthma-multiflag-1/README.md) · [2](research/replications/direct-asthma-multiflag-2/README.md) · [3](research/replications/direct-asthma-multiflag-3/README.md) · [4](research/replications/direct-asthma-multiflag-4/README.md) · [5](research/replications/direct-asthma-multiflag-5/README.md) |
| Regression results | [1](research/replications/direct-asthma-regression-1/README.md) · [2](research/replications/direct-asthma-regression-2/README.md) · [3](research/replications/direct-asthma-regression-3/README.md) · [4](research/replications/direct-asthma-regression-4/README.md) · [5](research/replications/direct-asthma-regression-5/README.md) |
| Out-of-range probabilities | [1](research/replications/direct-asthma-p-range-1/README.md) |
| Broad search follow-ups | [1](research/replications/broad-high-signal-1/README.md) · [2](research/replications/broad-high-signal-2/README.md) · [3](research/replications/broad-high-signal-3/README.md) |
| Supplement follow-ups | [1](research/replications/batch12000-followup/README.md) · [2](research/replications/batch14000-followup/README.md) |
| Selected broad batches | [First 5,000](research/fulltext/broad-review-0000/README.md) · [75,001–80,000](research/fulltext/broad-review-75000/README.md) |

</details>

## Notices and datasets

The [broad notice screen](research/notices/broad-0700/BROAD_0700_REPORT.md) covered 733,039 unique records and identified 2,768 possible notices. The [historical search](research/notices/historical-broad/HISTORICAL_BROAD_REPORT.md) recovered 10 of 36 older notices selected for inspection. A [recheck of the archived HTML](research/notices/historical-broad/recheck.md) brought that count to 14 of 36, leaving 22 unresolved. The [PMC crosswalk](research/relations/pmc-crosswalk/README.md) matches 114 correction references to 111 notices. These sets overlap. The [withdrawal follow-up](research/discovery/withdrawn/followup/README.md) checked 50 remaining Retraction Watch links (7 metadata-only due to publisher limits). The [PaperFlags join](research/discovery/paper-flags/README.md) covers all 24,152 records and 60 asthma-query items.

Updates to the extension ledger address [a quiz correction and trial evidence](research/notices/linked-clarifications/README.md) and [a childhood asthma correction recorded in XML back matter](research/notices/extension/notice-8593551.md). The [back matter check](research/notices/extension/back-matter.md) identifies two further notices. A [trial amendment](research/clinical/correction-trials/ct-106/README.md) distinguishes four corrected citations from changes to results.

The [trial follow-up](research/relations/trial-gaps/README.md) examines 58 correction references outside the earlier trial review, including a [comparison of rate ordering](research/relations/trial-gaps/rates/README.md) and [eleven citation checks](research/relations/trial-gaps/locators/README.md). Two [archived trial abstracts](research/notices/historical/abstracts/README.md) retain figures that differ from the journal corrections.

Dataset checks cover [student ratings](research/replications/student-ratings/README.md), the [full random-number crosswalk](research/datasets/rng-crosswalk/README.md) (22 rows, 18 unique papers) and [Kaggle synthetic asthma dataset reuse](research/datasets/synthetic-kaggle/README.md).

[Review of larger spreadsheets](research/supplements/size-review/README.md). Supplementary spreadsheet reviews by inventory checkpoint include [4000](research/supplements/batch4000/README.md) · [6000](research/supplements/batch6000/README.md) · [8000](research/supplements/batch8000/README.md) · [10000](research/supplements/batch10000/README.md) · [12000](research/supplements/batch12000/README.md) · [14000](research/supplements/batch14000/README.md) · [16000](research/supplements/batch16000/README.md) · [18000](research/supplements/batch18000/README.md) · [20000](research/supplements/batch20000/README.md) · [26000](research/supplements/batch26000/README.md) · [32000](research/supplements/batch32000/README.md) · [34000](research/supplements/batch34000/README.md). Batch labels refer to inventory checkpoints and do not count downloaded spreadsheets.

## License

The [MIT License](LICENSE) covers original code and accompanying documentation. Original research write-ups and analysis are also available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party publications, excerpts, metadata and datasets remain subject to their source terms.
