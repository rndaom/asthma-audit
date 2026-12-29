# Five asthma-related papers with a probability above one

Each of these five articles prints a number greater than 1 in a field explicitly labeled as a p-value. A probability cannot exceed 1. We checked the original table cells, nearby rows and plausible alternative readings. The errors differ in importance. Two baseline comparisons in a vitamin D study look materially different when recalculated. In a diet study, a separate precision problem concerns **atopy**, a predisposition to allergic disease. The main asthma result passes that width check, although its interval is asymmetric on the log scale.

These checks cannot establish how the numbers arose or what the authors intended. They provide no basis for changing treatment.

## What each number describes

| Study and table | Printed p | What can be checked |
|---|---:|---|
| [S1 · Food consumption and incident allergic disease, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC13646851/#all70378-tbl-0003) | 1.04 | Allergic asthma, highest versus lowest third of intake, before adjustment. The ratio is 2.06 with wide limits of 0.49–8.89. |
| [S2 · Vitamin D and lung function, Table I](https://pmc.ncbi.nlm.nih.gov/articles/PMC5673723/#T1) | 1.04 | Age before treatment. A two-sample test gives about 0.36. The two groups also appear to start with different vitamin D and lung function values. |
| [S3 · Breathing measurements, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7764376/#sensors-20-07134-t002) | 2.63 | The ratio of time breathing in to time breathing out, second method. A missing exponent is possible. The published summaries do not identify the intended number. |
| [S4 · Airway responsiveness in adolescents, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8103044/#t1-cep-2020-01585) | 1.002 | Body mass index. A pooled test gives 0.790. A different part of the same table may have a misplaced column. |
| [S5 · Vitamin D status in children with asthma, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8169780/#Tab3) | 1.20 | Other illnesses. Counts of 8/29, 8/16 and 6/15 give about 0.313 by Pearson's test and 0.328 by an exact test. |

The [table checks](table_checks.csv) and [alternative explanations](alternative_explanations.csv) give the underlying summaries and assumptions. The calculations below use rounded aggregate values. Each result is a check under a specified interpretation, not a proposed replacement for the authors' analysis.

## S1 · Comparing earlier and later reports

The [13 November 2025 preprint](https://doi.org/10.22541/au.176303724.43004653/v1) already contains the allergic-asthma value 1.04 in Table 3, [PDF p. 10](https://d197for5662m48.cloudfront.net/documents/publicationstatus/290423/preprint_pdf/fd42daa205993c2c36443ec55cce0e8d.pdf#page=10). The corresponding value and interval match the [published article](https://doi.org/10.1111/all.70378). The preprint also has the crude atopy result in Table 5 on p. 11. We compared the available indexed lines of the preprint. Direct retrieval via the DOI was restricted. Agreement on these two rows establishes their presence in both versions only.

Using the width of the allergic-asthma interval to approximate a standard error on the log scale gives a two-sided p near 0.33. The separate crude atopy estimate in Table 5 is 1.21 (0.76–1.91), p = 0.81. Its approximate test statistic rounds to 0.81, with a corresponding p near 0.42. Coincidence or a different testing method remains possible.

**A second inconsistency concerns how many events support the atopy estimates.** Table 2 lists 20, 10, 8, 7 and 4 new cases by year, a total of 49 among 508 at risk. The crude and adjusted atopy intervals in Table 5 are narrower than a conventional two-group Cox analysis of these 49 events permits. Even allowing rounding, their widths would require at least 71 and 63 events respectively under the assumptions in the [precision check](precision.md). These are minimum counts under those assumptions, not estimates of how many events occurred. All ten intervals for the other five outcomes pass this width test.

The two atopy intervals include 1. This check therefore gives no basis to claim that the direction or statistical interpretation of the main asthma association changed. An additional denominator discrepancy concerns aeroallergen sensitization. Table 5 labels 658 participants as 95.9% of the cohort, while 658/691 is 95.22%. An outcome-specific denominator of 686 would fit 95.9%, but the heading specifies the total cohort.

## S2 · Why the starting measurements matter

With 50 participants per group, interpreting each reported spread as a standard deviation gives the following comparisons before treatment.

| Starting measurement | Group A | Group B | Printed p | Pooled two-sided p |
|---|---:|---:|---:|---:|
| Vitamin D | 14.23 ± 1.66 | 15.30 ± 2.05 | 0.23 | 0.0051 |
| Lung function (FEV1) | 64.35 ± 3.16 | 62.35 ± 2.16 | 0.95 | 0.00036 |

Welch's test also gives p below 0.006 for both. The separate follow-up comparisons retain the same decisions at 0.05. They cannot resolve change from baseline or treatment effects without the appropriate design and within-person data. The paper uses both case-control and random allocation language. The [comparison with a later article](../vitamin-d-overlap/README.md) traces repeated table entries, including age. The repeated age value here and in S1 alone carries no evidence of a link between S1 and S2.

## S3 · What was paired

The report describes 550 windows derived from 22 people, five breathing rates and five folds. The Methods specify paired tests. The [ten comparisons](windows.csv) use Table 3 agreement limits to estimate the SD of the differences as the interval width divided by 3.92. The reported bias divided by that SD and multiplied by √550 gives a paired t statistic if all 550 differences were independent.

For the 2.63 entry this calculation gives roughly 0.00000061. Treating the two sets of windows as independent samples also gives a small probability. **Neither calculation accounts for repeated observations within people.** The intended p cannot be recovered from these summaries.

Of the ten reported p entries, four are within conservative rounding bounds for the paired calculation and eight for an independent pooled test. For example, the two breathing-rate entries of 0.17 and 0.07 track the independent test. This pattern cannot identify the actual procedure. We allowed half a unit in each displayed last decimal and treated inequality signs as bounds. Passing an outer bound does not prove that all unrounded values can coexist.

The Table 3 column headed r² includes −0.04. The text refers to Pearson correlation. All ten entries fit the range for r inferred from the two SDs and the SD of their difference. None fits the squared range under the same assumptions. Specifically, r = (a² + b² − d²)/(2ab), where a and b are marginal SDs and d is the difference SD. The calculation allows rounding at each corner and any stationary point on an edge.

## S4 · Testing the column alignment

The BHR-negative column has 96 ± 13.7 on a heading and a missing value at the last category. Moving five values down one row gives plausible units and 58 + 44 = 102 participants. The [alignment calculation](alignment.csv) allows each integer mean to vary by half a unit and each SD by 0.05. For the FEV1/FVC ratio, pooled testing at the displayed means gives p = 0.121, while the allowable marginal range is about 0.020–0.439. The printed 0.042 fits that range. This supports a possible formatting explanation. The original table or analysis output would be needed to establish it.

## S5 · Which categorical tests agree

We used the counts because Table 3 changes the denominator for percentages after the other-diseases row. The [categorical checks](categories.csv) cover one sex comparison in Table 2 and sixteen binary comparisons in Table 3. We examined an ordinary Pearson test, a likelihood-ratio test, a two-sided exact test with fixed margins and a one-degree-of-freedom linear trend test using equally spaced scores. The exact test sums the probabilities of all tables no more probable than the observed one, including ties. The trend calculation uses (n − 1)r².

Eleven of the sixteen Table 3 entries agree with at least one test to the printed precision. All four double-dagger entries agree with ordinary Pearson testing with two degrees of freedom. The footnote also mentions a linear trend, which is a different test. Neither parent's education row, supplement use, other illnesses nor dairy consumption matched any of these four checks. For supplements, counts of 5, 0 and 4 give an exact p of 0.0684 versus 0.499 printed. Both values exceed 0.05. The authors also describe multiple-comparison corrections. No assumption of equal prevalence across vitamin D groups was made.

## Records and limits

The [notice and citation ledger](notices_and_citations.csv) covers the five target records and 19 PubMed citing links identified on 28 December 2026. The initial check reached fifteen citing XML texts and four abstracts. The [separate check of the Cochrane review](../vitamin-d-overlap/citations.csv) subsequently located the S2 exclusion. We did not find the five invalid p-values being relied on in those checked passages. Abstracts cannot establish what a full text says. Citation totals from different indexes are snapshots, and their differences do not identify which papers are missing. A missing notice link or a single listed version cannot rule out a later correction.

The input identifiers point to earlier [direct-screen files](../../fulltext/direct/files.csv). Locations count XML rows and cells from one, including headers. The checks above used these exact file versions.

| Study | PubMed | Public XML | File SHA-256 |
|---|---|---|---|
| [S1 · REV0-32](../../fulltext/review-0000/adjudications.csv) | [42086485](https://pubmed.ncbi.nlm.nih.gov/42086485/) | [PMC13646851.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13646851.1/PMC13646851.1.xml) | `8c47a9b786a8dbcb2a82ad6face58a681faab00502b754f020cb64fd7bfe13f8` |
| [S2 · REV27500-008](../../fulltext/review-27500/adjudications.csv) | [29142554](https://pubmed.ncbi.nlm.nih.gov/29142554/) | [PMC5673723.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC5673723.1/PMC5673723.1.xml) | `201c2efc979624ae42f0265a6e3bcd86e88571d525cd006d71b75f31c828b5a8` |
| [S3 · REV22500-062](../../fulltext/review-22500/adjudications.csv) | [33322776](https://pubmed.ncbi.nlm.nih.gov/33322776/) | [PMC7764376.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC7764376.1/PMC7764376.1.xml) | `18c38d66f40fba0df1d02632c7c12af0dfbcc215024d10658ef6b0cde6007d4c` |
| [S4 · REV20000-034](../../fulltext/review-20000/adjudications.csv) | [33445828](https://pubmed.ncbi.nlm.nih.gov/33445828/) | [PMC8103044.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8103044.1/PMC8103044.1.xml) | `11d4cd08c7a6a77c2c44f16ebea79d735476b4f57c3f53d7b242144ba28a5a00` |
| [S5 · REV20000-042](../../fulltext/review-20000/adjudications.csv) | [34075181](https://pubmed.ncbi.nlm.nih.gov/34075181/) | [PMC8169780.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8169780.1/PMC8169780.1.xml) | `57fb73fe57159c7c3b0e1eb832bf525cbb6d0db765d6de3a9604cd2751c200c4` |

## Reproduction

Run from the repository root. All scripts use the Python standard library and embedded aggregate inputs. The outputs reproduce the calculations and indexing snapshot without live requests. To compare a source, verify the file digest before checking the cited row.

```sh
p=research/replications/direct-asthma-p-range-2
python3 -B "$p/check_direct_asthma_p_range_2.py"
python3 -B "$p/additional.py"
python3 -B "$p/precision.py"
```
