# Checking the numbers in asthma abstracts

The [ratio screen update](markup-recovery/README.md) adds 21 flagged estimates in 20 records after recovering text lost at inequality signs. The revised total is 118 estimates in 99 records. That screen and the five checks below can overlap.

Five focused screens of the direct search raised 484 questions. Combining repeat flags for one method and record left [383 checks on 382 records](crosswalk.csv). One record appears under two methods. A preprint and journal article can describe the same study. Each screen has its own eligibility rules, so dividing the number of flags by all abstracts would give a misleading error rate.

| What was checked | Records checked after a flag |
|---|---:|
| [Counts and percentages](counts/README.md) | 80 |
| [Group totals](partitions/README.md) | 88 |
| [Probabilities and correlations](probabilities/README.md) | 152 |
| [Signed estimates and intervals](signed/README.md) | 44 |
| [Ratios, intervals and significance](significance/README.md) | 19 |

The [context review](context-recheck/README.md) revisited 19 pairs excluded from the original significance screen, including [15 mentions in eight meta-analyses](context-recheck/meta.md). An adjacent P value can test variation among studies or a difference between groups. These follow-ups are separate from the 383 checks above.

The [direct](direct-sign/README.md) and [broader](broad-sign/README.md) comparisons test how detached minus signs affect matches between abstracts. The [missing-text review](broad-text-gaps/README.md) checks full-text coverage and explains why a shared DOI alone cannot supply a missing abstract.

The [first source review](../clinical/independent-checks/report.md) and [follow-up](../clinical/independent-extension/report.md) assigned one assessment to every record within each method.

| Finding | Checks |
|---|---:|
| Discrepancy also visible in the underlying publication | 30 |
| Abstract discrepancy with the relevant result intact in the article | 20 |
| Abstract discrepancy, corresponding article result unverified | 138 |
| Explained by another method or convention | 128 |
| Software misread the text | 57 |
| Too little accessible evidence for a decision | 10 |

The 30 underlying-publication checks include minor reporting errors. The label `confirmed_material_in_primary` in the files means the discrepancy was present in source material. The strength and clinical relevance of each finding require a separate assessment. For example, four of the five follow-up cases in that category were minor. This review cannot establish intent. Results from a later check of the same article's tables must be linked by record before counting studies.

Run `python -B research/abstracts/reconcile.py` from the repository root to rebuild the links. The script stops on missing, duplicate or extra assessments. It checks coverage and leaves the underlying scientific interpretation to the linked reviews.
