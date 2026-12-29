# Follow-up of direct asthma papers with one or two discrepancies

[Paper-by-paper findings](papers.csv) · [Fixed queue](queue.csv) · [Original index](https://github.com/rndaom/asthma-audit/tree/05606c68a085120e06a4fbd26d923c6f8fb6fb0a/research/replications/direct-index)

This review covers **95 papers and 110 discrepancies**. All had a frozen conclusion-impact label of “no”. Some individual comparisons deserve qualification. The checks below do not establish a change in a clinical outcome.

## Adherence in adolescents

In [Table 1 and the abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC9534243/), the three asthma control groups contain 48, 30 and 9 adolescents. The well-controlled group has 17/48 with low adherence and 8/48 with high adherence on the Test of Adherence to Inhalers (TAI). Those shares are 35.4% and 16.7%. The printed 32% and 20% offset each other. The discussion repeats 20%.

The abstract and Results attach P=.049 to **medium** TAI adherence. The table places .0491 on the **high** row. Comparing each category against all other responses across the three groups gives the following two-sided checks.

| Category | Counts | Printed P | Pearson P | Conditional exact P |
|---|---|---:|---:|---:|
| TAI low | 17, 13, 4 | .7381 | .7381 | .7645 |
| TAI medium | 23, 16, 4 | .8537 | .8537 | .8609 |
| TAI high | 8, 1, 1 | .0491 | .1991 | .1997 |
| MMAS-8 medium | 11, 19, 4 | .0017 | .0017 | .0012 |

Pearson reproduces three rows. The exact check allows for small cell counts. Neither check supports .049 for either TAI row. The paper also describes rank tests. The underlying scores and the precise contrast used for .049 are unavailable. The overall count of 10/87 with high TAI adherence still adds up.

## Rehabilitation and asthma control

[Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7559596/) reports 52/139 and 84/139 with adequate asthma control. These give 37.41% and 60.43%. The heading gives 150 participants, which yields 34.67% and 56.00%. Truncation gives the printed 34.66% at baseline. The discussion uses 35% and 56%.

The table compares follow-up with 34/78 controls and gives P=.03. Holding both event counts fixed illustrates why the denominator matters.

| Rehabilitation denominator | Pearson P | Continuity-corrected P | Conditional exact P |
|---|---:|---:|---:|
| 139 | .0168 | .0246 | .0228 |
| 150 | .0752 | .1011 | .0936 |

The baseline continuity-corrected comparison with 28/78 gives .9402 at 139, matching .94. At follow-up, .02457 rounds directly to .02, or to .03 after first rounding to .025. That is a possible reporting path. It does not identify the test. The larger denominator assumes no extra qualifying participants among the additional 11. Only the binary between-group comparison is tested here. Paired score changes and adjusted estimates require other data.

## Hospitalization counts and group totals

[Table 1 in the Shenzhen asthma study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13067144/) labels the hospitalization row Y/N. The two groups have 42 and 361 participants. Reading both cells as yes and no counts accounts for every participant.

| Group | Yes / no | Yes as a share of the group | Printed |
|---|---:|---:|---:|
| Thunderstorm-associated asthma | 7 / 35 | 16.7% | 16.7% |
| General asthma | 121 / 240 | 33.5% | 68.4% |

The chest CT row uses the same convention. A continuity-corrected comparison of 7/42 and 121/361 gives P=.04084, matching .041. A 68.4% share would require 247/361 and give P below .001. The abstract, Results and Discussion repeat 68.4%. The same percentage fits the separate antibiotics row exactly at the displayed precision (247 yes, 114 no). A transfer between rows is possible. The counts and P value support a smaller difference in the same direction. The source records would be needed to settle the numerator.

[One citing review](https://doi.org/10.1007/s12016-026-09194-y) appeared in Europe PMC. Its abstract gives no matching admission comparison. Full-text reuse remains unknown.

## When the denominator changes between rows

In a [severe asthma cohort](https://pmc.ncbi.nlm.nih.gov/articles/PMC10540395/), Table 2 gives 57, five and one patient with one, two and three previous lines of treatment. These sum to the 63 previously treated patients. The last row’s 1.6% is consistent with 1/63, while the first two rows use all 204.

In [Table 2 of the oral steroid analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9234857/), six of 16 patients in one group had a reduction. The ten without a reduction make up 62.5%, compared with 53.3% printed. The six with a reduction still give the reported 37.5%. The two rows are complements.

## Two denominators under the same heading

A [study of children with asthma and COVID-19](https://pmc.ncbi.nlm.nih.gov/articles/PMC10768388/) shows why checking the other tables matters. Table 1 gives 128/169 (47.6%) male in its first group. With the other groups held at 26/57 and 38/64, that fraction gives 75.7%, Pearson P below .001 and Cramér’s V of .256. **Using 128/269 reproduces all three printed values** at 47.6%, P=.199 and V=.091.

Table 3 lists 269 for both age rows under a heading of 169. The text also reports 57/290 vaccinated, consistent with the smaller grouping because 169 + 57 + 64 = 290. Different subsets could contribute to the conflict. If both numerator and denominator can change, 127/267 also fits the three rounded summaries. The calculation assumes three independent groups and does not identify membership. A [later citation](https://pmc.ncbi.nlm.nih.gov/articles/PMC12521845/) discusses the larger cohort without reproducing this disputed comparison.

## When different tables imply different comparisons

In the [childhood asthma survey](https://pmc.ncbi.nlm.nih.gov/articles/PMC6966973/), Table 4 compares incorrect home management by asthma action plan use. Table 3 instead divides the same 122 caregivers into 31 correct and 91 incorrect responses. Of these, 18 and 63 used an action plan. That implies 81 users and 41 nonusers. The following alternatives illustrate how much the choice matters.

| Reading | Users | Nonusers | Pearson P | Exact P |
|---|---:|---:|---:|---:|
| Table 4 counts | 63/80 | 24/42 | .012 | .020 |
| Table 4 nonuser percentage of 64.3% | 63/80 | 27/42 | .084 | .128 |
| Preserve 91 incorrect and Table 4 group sizes | 63/80 | 28/42 | .145 | .189 |
| Reconstruct Table 3 | 63/81 | 28/41 | .256 | .277 |

The last exact comparison matches Table 3’s .28. Table 4 gives .17. The figures do not establish a unique table. Other reported comparisons of visits and hospitalizations use different outcomes.

Two additional checks affect individual comparisons. In [Table 1 of the onset study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7062758/), 27/48 versus 56/83 female participants give Pearson P=.199 under the stated categorical test, compared with .002 printed. In the [five-study subgroup](https://pmc.ncbi.nlm.nih.gov/articles/PMC5270317/), Table 3 and the text give an odds ratio of 1.31 for CT versus CC, outside 1.08–1.19. Using Tables 1 and 2 and inverse sampling variances of the five log odds ratios gives **1.134 (1.079–1.192)**. Mantel–Haenszel pooling gives 1.134 (1.079–1.192) as well. Both reproduce the printed limits at two decimals. The magnitude changes while the direction remains the same. The calculation assumes independent strata and uses published counts only.

## A count that can be checked three ways

In [Table 3 on prenatal smoke exposure](https://pmc.ncbi.nlm.nih.gov/articles/PMC4189933/), the male GSTM1-null subgroup gives 32/129 alongside 26.4%. Against 20/57 in the exposed group, 32 cases give 24.8%, a crude odds ratio of 1.639 and Pearson P=.150. Using 34 instead gives 26.4%, 1.510 and .227, matching all three printed summaries. Both unadjusted intervals span one.

The eight denominators in Table 3 sum to **605**. The numerators sum to 138 with the printed count of 32, or 140 with 34. Table 1 gives 49/156 and 89/435, totaling **138 among 591**. The count of 32 preserves the overall number of cases. Neither choice reconciles both tables. The analysis populations would need clarification before changing the count.

## Later uses and limits

On 29 December 2026 UTC, Europe PMC listed six citations for [the adherence paper](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/36043978/citations?format=json) and four for [the rehabilitation paper](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/33059650/citations?format=json). Citation passages in five accessible articles for the first paper (PMC13714473, PMC12391683, PMC12293435, PMC12176870, PMC10525469) and two for the second (PMC11084422, PMC9843883) showed no clear reuse of these disputed comparisons. Three records lacked linked full text in this check. Citation coverage and indexing can change.

The [queue](queue.csv) gives the row numbers used here. In a targeted search for later uses, we checked available citing abstracts for rows 8–10, 13, 16, 19, 22, 33, 35, 49, 58, 61, 73, 74, 83, 86, 87, 90 and 94. Searches for distinctive numbers and descriptions did not establish reuse of the disputed comparisons. Some citing articles lack an abstract or accessible text. The search cannot rule out reuse of rounded or reformatted values. For the action plan survey, the three retrieved citing texts ([one](https://pmc.ncbi.nlm.nih.gov/articles/PMC11380063/), [two](https://pmc.ncbi.nlm.nih.gov/articles/PMC9452955/), [three](https://pmc.ncbi.nlm.nih.gov/articles/PMC8429661/)) gave no clear match for the contested counts. For the five-study comparison, only nine of fourteen citing records yielded searchable full texts here. A [later dust-exposure review](https://pmc.ncbi.nlm.nih.gov/articles/PMC11563806/) used the larger groups of 656 and 113 for lung function. That does not establish reuse of the disputed asthma percentage in row 83.

## Scope and reproduction

The queue takes nonempty `followup_gap` rows from the pinned index. Four papers under separate review were excluded (PMC13646851, PMC8169780, PMC7764376, PMC5673723). The 15 double entries come first, followed by 80 single entries in index order. The queue fixes the original selection even if the index is later updated.

The CSV keeps one row per paper. T, R and C count XML tables, rows and cells from one, including headings. Values in `calculation` use the frozen numerical inputs. Check `source_cells` for actual precision and the assessment for denominator conventions. Test fractions are conditional alternatives or cross-checks. For intervals, the sorted gap is the distance of the point from the interval after ordering its endpoints. A zero gap can still accompany reversed limits. The script tests whether half a unit of rounding on each number can restore lower ≤ estimate ≤ upper in the printed order, using the signs in the original review. A missing decimal or sign would be a separate explanation. It prints the arithmetic center for coefficients and the geometric center for ratios. It also reflects each endpoint about the point estimate on the corresponding scale. These are symmetry checks. The original values remain unresolved unless another source supplies them. Profile intervals and other asymmetric methods need not satisfy them. The original index and decisions remain unchanged.

Run `python3 research/replications/direct-followup/check.py` from the repository root with Python 3.9 or later. It checks the queue, IDs and calculations offline. Odds ratio checks use unadjusted two-by-two counts with log Wald limits unless otherwise specified. The exact tests sum tables with the same margins and probability no greater than observed. Use `--write` to refresh calculated fields or `--check-xml` to compare the cached version 1 XML digests and source cells. Interpretations require reading the linked papers.

We also matched selected entries to the published PDFs for queue rows 5, 11, 16, 19, 22, 33, 35, 39, 49, 58, 61, 73, 74, 83, 86, 87, 90, 94, 95. The [version inventory](../../discovery/pmc/versions.csv), Europe PMC notice links and Crossref updates by DOI were checked on 29 December 2026 UTC. Only v1 was listed for these papers. The [correction for row 75](https://pmc.ncbi.nlm.nih.gov/articles/PMC5564667/) concerns affiliations. No other linked correction surfaced. This check cannot exclude unlinked changes.
