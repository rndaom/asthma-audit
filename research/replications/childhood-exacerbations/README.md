# Can one subgroup have more children without an attack than the whole study group?

[Turner and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/) studied a genetic variant and recent asthma attacks in 4,226 children. In one of five cohorts, called PASS, the overall figures imply **95 children without a recent attack**. A single subgroup in the same cohort has **107**. The study's main finding still holds when we leave out PASS and combine the other four published estimates.

## A check you can do from two tables

For PASS, the Methods define a recent attack as at least one course of rescue oral steroids in the previous six months. The tables count children with at least one attack. A child with several attacks counts once. Other cohorts used different definitions or time periods, so this check stays within PASS.

1. [Table I](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/#T1) gives 390 children in PASS, 295 with a recent attack. Subtraction leaves **95 without**.
2. In [Table III](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/#T3), the last treatment group in the PASS column has 17 of 35, 58 of 101 and 48 of 94 with an attack. The three groups represent different genotypes. That adds up to 123 of 230, leaving **107 without**.

That comparison needs only a common definition and 230 distinct children drawn from the 390. Even allowing overlap between different treatments, 107 children cannot be a subset of 95. The [published Methods, page 108](https://dspace.library.uu.nl/bitstreams/3327d18c-f864-47e1-8d57-1a4d791d3b7d/download#page=3), give no separate definition for these two rows. A difference in which records were included, an earlier data version or a transcription error could account for the disagreement. The tables alone cannot identify which number to change.

### A second check using the full breakdown

The Methods describe five treatment categories. PASS had no children taking only a short-acting reliever. ICS means inhaled corticosteroid, LABA means long-acting beta agonist and LTRA means leukotriene receptor antagonist.

| PASS treatment group | Children with an attack in Table III | Children in Tables I and III | Children in Table II |
|---|---:|---:|---:|
| ICS | 10 | 28 | 28 |
| ICS and LABA | 49 | 96 | 96 |
| ICS and LTRA | 14 | 24 | 24 |
| All three | 123 | 230 | 169 |
| **Sum** | **196** | **378** | **317** |

If each child belongs to just one category, 12 children remain unlisted. Even giving every one of them an attack would bring the total only to 208. **At least 87 of the reported 295 remain unexplained under this assumption.** This is the same underlying discrepancy seen in the first check.

Table I also pairs 96 and 24 with 33% and 8%. Using 390 as the denominator gives 24.6% and 6.2%. The printed percentages across the categories sum to 107%. In [Table II](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/#T2), the smaller count of 169 for all three medicines explains how the paper gets its [abstract](https://pubmed.ncbi.nlm.nih.gov/26774659/) total of 569 in that analysis. Using 230 would give 630. An adjusted analysis could use fewer children than a descriptive table. We could not trace the difference of 61 to an explicit exclusion rule.

## Does the result depend on PASS?

The headline result concerns children taking **ICS and LABA**, a different row from the 230 versus 169 discrepancy. All three tables give 96 for PASS in that row. The article reports higher odds of a recent attack for each additional copy of the A allele at rs1042713 among these children.

| ICS and LABA | Children | Odds ratio per A allele | 95% confidence interval |
|---|---:|---:|---:|
| Published, all five cohorts | 637 | 1.52 | 1.17 to 1.99 |
| Recalculated from the five printed estimates | 637 | 1.523 | 1.166 to 1.990 |
| Recalculated without PASS | 541 | 1.624 | 1.200 to 2.197 |

The confidence interval stays above 1. For each of the other four treatment categories the interval includes 1 with or without PASS. This checks the influence of one cohort on the reported associations. The separate [all-treatment estimate](precision.md#sensitivity-of-the-separate-all-treatment-estimate) sits closer to 1 and is more sensitive to rounding. This calculation cannot validate the original records, establish that a medicine caused an attack or tell a patient which medicine to use.

We followed the paper's fixed-effect method. For each adjusted odds ratio we estimated the standard error of its logarithm as `log(upper / lower) / (2 × 1.959964)`. We averaged log odds ratios with weights equal to the inverse squared standard error, then exponentiated. Rounding of published limits affects the last digits. The [15 calculations](pool_check.csv) include the authors' analysis excluding GALA II for comparison. Reconstructing the estimates does not require choosing a replacement for any count.

## The other four cohorts

- BREATHE and GALA II reconcile for both children and attacks.
- PAGES lists 321 of 692 with an attack across the treatment groups, compared with 323 of 695 overall. Two of the three unlisted children could have had an attack.
- PACMAN prints 1 of 0 (11%) in the GG column for ICS and LTRA. Tables I and II give 23 children. If 5 and 9 are in the first two genotypes, that leaves 9. Using 1 of 9 as a scenario restores the total of 760. The [source rows](groups.csv) preserve the printed zero.

Across the five cohorts the Table II treatment counts add to 4,150. The Table III denominators sum to 4,211 with the PACMAN scenario, leaving the 3 PAGES and 12 PASS children described above relative to 4,226. See [counts by cohort](counts.csv) and [conditional checks on the precision of the estimates](precision.md).

## Sources and reproduction

These checks use the public [version 1 manuscript XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC4931969.1/PMC4931969.1.xml) and [PMC tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC4931969/). We also checked the [version of record](https://dspace.library.uu.nl/handle/1874/464792) for [Turner et al., 2016](https://doi.org/10.1016/j.jaci.2015.10.045). The journal PDF on pages 109–111 confirms the disputed counts. The appendix provides a separate estimate for all treatments on page 113.e3. The SHA-256 digest of the Utrecht PDF, including its cover, is `afa6e7ae46ed4f52bbe29e7aef951799e0479179ada7509a0f784be05f6727a7`. PubMed links a [comment](https://pubmed.ncbi.nlm.nih.gov/29523418/) and [reply](https://pubmed.ncbi.nlm.nih.gov/29523419/). We could not verify their full text or whether either discusses these numbers. We found no linked correction on the article's PubMed record at the check on 28 December 2026, US Eastern time.

Run from this directory with Python 3. The first command verifies all calculated files offline using [cohort totals](cohorts.csv), [treatment rows](groups.csv), [published summaries](printed_pools.csv) and a [separate transcription of Table E2](table_e2.csv). The second also checks the source file's digest, extracts the three input tables and compares them with the saved inputs. It does not read the separate Table E2 PDF. Use `--write` to regenerate the calculated files.

```sh
python3 -B audit.py
python3 -B audit.py --xml /path/to/PMC4931969.1.xml
```

A table of children with and without recent attacks by treatment and genotype, plus counts excluded from each adjusted analysis and the endpoint definition for each table, would allow a more decisive check. No individual records are needed for this reconciliation.
