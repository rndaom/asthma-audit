# International asthma trial registrations

Checked 28 December 2026 UTC. [WHO inventory](who/inventory.csv) contains every exported representative for the regular asthma search. [Registry index](registry-index.csv) links non-US identifiers across WHO and the focused searches below. Use the original identifier, source file and one-based data row for verification. The [US inventory](../inventory.csv) is separate. Neither register IDs nor paper counts should be summed across sources to estimate unique trials.

## Coverage and cross-checks

[WHO ICTRP](who/README.md) grouped 11,676 records into 9,763 representatives across 19 registries. The 1,913 additional records were not separately exported. Among 4,923 direct and alias matches to the US cohort, 755 had results on both sources, 3,976 had neither and 192 had US results without a WHO flag. US posting was later than WHO refresh in 191 and on the refresh date in one. The comparison does not establish missing reporting. See [record-level dates](who/availability.csv).

The index has 6,909 normalized international identifier strings. Of these, 4,763 are represented in the WHO export after removing US IDs and merging country suffixes on EudraCT numbers. The other 2,146 come from additional searches. They include incidental references, historical identifiers and possible duplicates. For example, the broad Iranian search alone contributes 1,322 outside the WHO representative set. Only twelve of those are additional native title hits in the focused Iranian review.

The crosswalk has a single candidate in the US inventory for 926 identifiers, a single outside candidate for 106, multiple candidates for three and no indexed US candidate for 5,874. Lack of a candidate may reflect absent identifiers, title changes, WHO grouping or different indexing. Related studies, registry errors and umbrella protocols can generate false matches. Follow case-level judgments before combining or excluding studies.

- [Outside WHO links](outside.csv) checks 31 WHO NCT records outside the main US inventory plus one NCT reference from ISRCTN. Only one had posted US results, a COPD study. Many matched through organizations or incidental language. Two had asthma in outcome descriptions. Neither had results.
- [Broader outside links](additional-us.csv) checks all 108 distinct additional US candidates in the combined index, overlapping the first file. Of 46 with posted results, only NCT04851964 contained a literal asthma stem in a result title. The [WAYPOINT comparison](../context/README.md) confirms the week 52 values against EU results. Searches of selected fields cannot rule out mentions elsewhere.
- [PubMed reverse search](reverse-papers.csv) screened 638 articles for registry codes. [Identifier review](identifier-review.csv) covers all 45 initially unparsed hits, including 19 with no complete code in the checked fields. [Registry-cited papers](paper-ids.csv) and [US secondary IDs](secondary-ids.csv) are additional leads. The scripts retain the exact search terms. A detected code can be a citation to a different trial.

## Focused searches

| Source | Screening unit | Linkage and outcome checks |
|---|---|---|
| [EU Clinical Trials Register](euctr/README.md) | 1,247 keyword IDs, 767 legacy document references, 17 further IDs | 935 keyword results links. [SALTO](euctr/SALTO.md) reports secondary recurrent exacerbation p=.0029 versus .09 in the paper. Dispersion treatment and differing analysis counts deserve separate consideration. |
| [CTIS](ctis/README.md) | 162 applications | 33 with results summaries and an additional errata review. The PRESERV report discloses an interruption in random allocation. The broader respiratory composite is only partly asthma related. |
| [ISRCTN](isrctn/README.md) | 217 direct asthma titles, 404 combined ID strings | PAXAMA, ELEVATE and ViDiAs illustrate rate versus binary outcomes and inconsistent primary labels. Direct export access failed. WHO and Crossref supplied coverage. |
| [ANZCTR](anzctr/README.md) | 418 candidates from 29,202 records | 80 outside the WHO representative set. All 16 basic results attachments checked. Novel START reverses a p-value inequality while retaining the effect and interval. |
| [German DRKS](drks/README.md) | 118 candidates from 23,299 distinct IDs | The DuoResp attachment supplies results missing from the US record. Treatment satisfaction instruments need reconciliation. |
| [Netherlands](netherlands/README.md) | 354 WHO representatives | The adult Davos and pediatric inhalation-posture papers point to apparently different studies. Alternative records match multiple design details. |
| [Japan](japan/README.md) | 651 distinct IDs across UMIN, the portal and WHO | CSJ117 shows why a reported standard deviation must be checked against the standard error. VATHOS primary outcomes differ by regulator. See also the [regulatory follow-up](../../trial-followup/vathos.md). |
| [India](ctri/README.md) | 957 CTRI representatives | Sponsor and regulator checks distinguish disclosed amendments from unresolved primary-timepoint differences. Native service timed out. |
| [Iran](iran/README.md) | 1,572 native records, 254 condition or title hits | Earlier registration resolves P043 chronology. [Numerical checks](iran/findings.md) include a pediatric integer-count inconsistency and the direction of an admission contrast. |
| [China](china/README.md) | 569 ChiCTR and 100 ITMCTR representatives | Thirty cross-register pairs. A [published risk ratio](china/FINDINGS.md) reverses exposure and outcome, while the reviewed synthesis uses the correct cell counts. |
| [Other WHO sources](who/CLINICAL.md) | Nine represented registers screened in a separate 759-ID search, overlapping the rows above | Additional checks include a lung function p-value in a Thai-registered study and conflicting pediatric baseline figures in Brazil. |

The national reports distinguish selected numerical checks from automated search coverage. A case-level concern is evidence about a particular reported field or comparison. It cannot establish motive or show that another study is invalid.

## Reproduction

After the [parent steps](../README.md), run `python crosswalk.py` and `python pubmed.py` here. The former extracts registry identifiers from US records and retrieved literature. The latter uses [PubMed](https://pubmed.ncbi.nlm.nih.gov/) title and abstract terms plus secondary source identifiers. Produce WHO and focused tables following the subdirectory reports or use their dated CSVs. Run `python reconcile.py`, `python index.py`, `python exceptions.py` and `python additional_us.py` here. The index normalizes case, removes JPRN and CTIS prefixes and strips country suffixes from EUCTR numbers. It retains candidate links, applies reviewed ISRCTN exclusions and uses selected CTRI matches. Outside candidate rows receive separate lookups. Raw downloads, including aggregate source documents, are local to scratch directories. Service changes can alter results.
