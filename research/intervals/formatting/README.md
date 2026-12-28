# Spaces within decimal numbers

The [check](check.py) covers the first eight complete direct index files, 0000 through 0175, totaling 200,000 records. It compares estimates extracted from the original abstract with those extracted after joining digit sequences separated by a period and a space. Run `python research/intervals/formatting/check.py` from the project root with the matching direct cache.

The [comparison](comparison.csv) contains only changed extractions. It has 11 original and 43 joined entries across 37 records. A change can introduce an additional match or replace an existing one. The rule can also merge numbers across sentences. It is a sensitivity check, so the archived primary results remain unchanged.

Only one original alert changed. [PMID 10796600](../11676894.md) gives the upper limit as `0. 79`. The screen retained 0. Joining the decimal yields 0.79, which contains the reported estimate of 0.55 when paired with the lower limit of 0.38. No joined entry in this comparison triggered the ordering or containment check.
