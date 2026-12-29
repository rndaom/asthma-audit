# Follow-up of direct asthma papers with one or two discrepancies

[Paper-by-paper findings](papers.csv) · [Fixed queue](queue.csv) · [Original index](https://github.com/rndaom/asthma-audit/tree/05606c68a085120e06a4fbd26d923c6f8fb6fb0a/research/replications/direct-index)

The first 15 papers account for 30 discrepancies. All had a frozen conclusion-impact label of “no”. Two comparisons warrant a closer look. Neither check establishes a change in a clinical outcome.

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

## Later uses and limits

On 29 December 2026 UTC, Europe PMC listed six citations for [the adherence paper](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/36043978/citations?format=json) and four for [the rehabilitation paper](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/33059650/citations?format=json). Citation passages in five accessible articles for the first paper (PMC13714473, PMC12391683, PMC12293435, PMC12176870, PMC10525469) and two for the second (PMC11084422, PMC9843883) showed no clear reuse of these disputed comparisons. Three records lacked linked full text in this check. Citation coverage and indexing can change.

## Scope and reproduction

The queue takes nonempty `followup_gap` rows from the pinned index. Four papers under separate review were excluded (PMC13646851, PMC8169780, PMC7764376, PMC5673723). The 15 double entries come first, followed by 80 single entries in index order. The queue fixes the original selection even if the index is later updated.

The CSV keeps one row per paper. T, R and C count XML tables, rows and cells from one, including headings. Values in `calculation` use the frozen numerical inputs. Check `source_cells` for actual precision and the assessment for denominator conventions. Test fractions are conditional alternatives or cross-checks. Neither the index nor the source decisions change.

Run `python3 research/replications/direct-followup/check.py` from the repository root with Python 3.9 or later. It checks the queue, IDs and calculations offline. The exact tests sum tables with the same margins and probability no greater than observed. Use `--write` to refresh calculated fields or `--check-xml` to compare the cached version 1 XML digests and source cells. Interpretations require reading the linked papers.

The [version inventory](../../discovery/pmc/versions.csv), Europe PMC notice links and Crossref updates by DOI were checked on 29 December 2026 UTC. Only v1 was listed for these papers. No linked correction surfaced in this batch. This check cannot exclude unlinked changes.
