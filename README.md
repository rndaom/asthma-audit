# Asthma research integrity audit

[Coverage and queue](COVERAGE.md) · [Trial results](research/registries/README.md) · [Publication notices](research/notices/REPORT.md) · [Vitamin D reviews](research/clinical/vitamin-d/report.md) · [Supplement inventory](research/supplements/README.md) · [Review criteria](PROTOCOL.md)

The goal is to examine every discoverable asthma research record, record which checks were possible and document each unresolved limit. The initial inventory uses records indexed through 28 December 2026. Newly discovered sources and later updates get separate counts. A search result, a substantive review and a finding are three different things.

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
| [Why do 43 responders reappear?](research/registries/PERFORM.md) | A trial team reported falsification evidence at one site. An alternative analysis adds 113 lung-function records and 43 responders despite reported early withdrawal. [Timing and visit definitions](research/enforcement/perform-timing.md) remain unresolved. The main analysis excluded this site. |
| [What happened at VESTRI?](research/enforcement/us.md) | A criminal case is linked to one participating clinic. Removing a [109-participant center](research/enforcement/vestri-site.md) did not change the event counts. Its identity remains unconfirmed. |
| [Did a review overstate a benefit?](research/intervals/40535465.md) | A prenatal vitamin D review prints an estimate outside its own interval. That number leads to 125 fewer cases per thousand in its table. The results section implies about 13 fewer, with uncertainty spanning benefit and harm. |
| [Do pediatric study results add up?](research/replications/column-c/README.md) | In one study 45 of 46 reported test pairs disagree under standard assumptions. [Three more studies](research/ratios/report.md) passed a separate immune ratio check, while one had a different statistical problem. |
| [Did retracted findings travel?](research/citations/README.md) | In a selected set of 44 citation links, one review counted a retracted study in a narrative synthesis. Some citations could only be checked at reference level. |
| [Does the FDA briefing agree with its slides?](research/montelukast/README.md) | The montelukast denominator is unclear in one passage. [A subgroup](research/montelukast/challenge.md) could explain the discrepancy. Two events are insufficient to infer a drug effect. |
| [Do South Korean pregnancy counts match Table 2?](research/replications/pregnancy/README.md) | In 1,381,845 deliveries, Figure 2 and Table 1 disagree by 41,455 deliveries, S4 reports more multiple pregnancies (25,753) than full Table 1 (22,110), and four Table 2 P-values cannot be reconciled under ordinary count rounding. See also [independent challenge checks](research/replications/pregnancy-challenge/README.md). |
| [Are annual reliever-inhaler averages feasible?](research/replications/canisters/README.md) | All 22 published annual canister means (and SDs) fall below the mathematical minimum for the printed counts in every year; coding the six bins 0–5 matches 22/22 means and 21/22 SDs. Access limits prevent checking three of seven citing articles in full. |
| [Does one eosinophil point double biologic switching?](research/replications/switch-effect/README.md) | In 116 omalizumab users, both printed sputum-eosinophil odds ratios (1.91 and 1.53) exceed their own confidence intervals (1.035–1.158 and 1.032–1.212); exponentiating the coefficients gives 1.09 and 1.12. Two citing reviews could not be verified in full. |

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
- **Full-text and regression checks:** All 41,432 eligible direct open-access articles (`research/fulltext/review-0000/` through `review-40000/`) have been screened and adjudicated: 1,093 flagged items across 399 documents (554 discrepancies across 303 articles, including 187 direct asthma articles; 231 ordinary explanations; 268 parser mismatches; 40 unresolved). [Regression column checks](research/replications/regression-columns/README.md) distinguish a transformed univariate SE column in `PMC8339740` (leaving 12/12 multivariate rows consistent) from irreconcilable multi-column contradictions in `PMC7027329` Table V. Separate audits cover [emergency-visit meta-analysis tables](research/replications/pollution-visit-review/README.md), [autoimmune and immunotherapy supplementary tables](research/replications/autoimmune-asthma-review/README.md), [mental-health review recalculations](research/replications/mental-health-review/README.md), and [vaccine-aluminum cohort tables](research/replications/x122/README.md) (where the linked social-media post is truncated behind login).
- **Notices, directories and synthetic datasets:** Final broad notice screening ([broad-0700](research/notices/broad-0700/BROAD_0700_REPORT.md)) closed at 733,039 unique records (2,768 notice flags), [historical broad recovery](research/notices/historical-broad/HISTORICAL_BROAD_REPORT.md) recovered 10 of 36 unchecked asthma notices (12 metadata-only, 8 reCAPTCHA-blocked, 6 without public scans), and [unmatched withdrawal follow-up](research/discovery/withdrawn/followup/README.md) checked 50 remaining Retraction Watch links (7 metadata-only due to publisher limits). The [PaperFlags join](research/discovery/paper-flags/README.md) covers all 24,152 records and 60 asthma-query items. Synthetic-data checks cover [student ratings](research/replications/student-ratings/README.md), the [full random-number crosswalk](research/datasets/rng-crosswalk/README.md) (22 rows, 18 unique papers), [Kaggle synthetic asthma dataset reuse](research/datasets/synthetic-kaggle/README.md), [oversized supplement metadata](research/supplements/size-review/README.md), and [batch10000 supplementary tables](research/supplements/batch10000/README.md) (675 newly listed keys; 3,010 assigned through 10k).
