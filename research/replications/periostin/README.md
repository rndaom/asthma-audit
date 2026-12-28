# Periostin and IL-13 in asthma and allergic conjunctivitis

The four clinical groups support the reported asthma-versus-control periostin comparison. The subsequent genetic summaries cannot all describe the same complete case series as printed. Inclusion of controls explains several IL-13 numbers unusually well, but leaves other cells unresolved. None of these checks establishes why they differ.

Sources are the [journal article](https://doi.org/10.2147/JAA.S373098), [public full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/) and [PubMed 35923761](https://pubmed.ncbi.nlm.nih.gov/35923761/). A targeted DOI and title search, [Crossref record](https://api.crossref.org/works/10.2147/JAA.S373098) and [Europe PMC record](https://europepmc.org/article/MED/35923761) yielded no linked correction on 2026-12-28. Coverage can be incomplete.

## What reproduces

The Participants section and [Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/#t0004) distinguish allergic conjunctivitis alone (AC), asthma alone, both diagnoses and healthy controls, 27 each. They total 81 allergic patients and 27 controls. Counting the combined group twice would change the estimand and break this partition.

| Table 4 comparison | Periostin, ng/mL | IL-13, pg/mL |
|---|---:|---:|
| Recomputed four-group F(3,104) | 3.924 | 8.243 |
| Published F | 3.919 | 8.240 |
| Recomputed omnibus p | .01067 | .0000568 |
| Tukey p, AC vs control | .1493 | .00240 |
| Tukey p, asthma vs control | .00533 | .07518 |
| Tukey p, both vs control | .2449 | .0000412 |

These follow the stated ordinary ANOVA and Tukey HSD, with printed means and sample SDs. Rounding can account for both F differences. Treating every SD as an SE divides each reconstructed F by 27, breaking the agreement. The small control SDs make equal variance an important assumption. The findings concern group differences. They do not measure diagnostic accuracy or establish causation.

## Can the patient groups be reconciled?

[Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/#t0005) specifies 81 allergic patients. Pooling each biomarker separately gives the following mean ± sample SD. The two genotype partitions use their respective counts from [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/#t0003), which themselves disagree.

| Partition | Periostin | IL-13 |
|---|---:|---:|
| Table 4, cases | 23.720 ± 10.522 | 19.463 ± 12.622 |
| Table 5, GG/AG/AA with 52/23/6 | 21.998 ± 9.521 | 16.872 ± 8.262 |
| Table 5, GG vs carriers with 49/32 | 22.248 ± 9.563 | 16.810 ± 11.888 |
| Table 4, cases plus controls | 22.168 ± 9.618 | 16.805 ± 11.888 |
| Table 5, hypothetical inclusion of controls with 64/44 | 22.293 ± 9.597 | 16.810 ± 11.892 |

- **Cases only.** No weighted average of 16.83 and 16.78 in the dominant IL-13 rows reaches 19.463. Even reweighting the three disease groups cannot resolve the internal Table 5 issue. The pooled periostin mean of 24.48 for AA+AG exceeds both 20.79 and 24.41. The same GG group has different means and SDs in the genotype and dominant blocks for both markers. SD versus SE changes no mean. A common unit conversion or decimal shift cannot reverse these inequalities.
- **All 108.** The dominant IL-13 mean and SD almost exactly match the full sample. The periostin mean misses by 0.126. Searching every integer split of 108 for common membership of both assays gives no dominant split matching both means within ±0.010, the combined rounding allowance. The closest split, 68/40, misses periostin by 0.01083, so this last exclusion is sensitive to truncation. The three-genotype rows permit exactly one split, 65/36/7, matching both means. Yet that gives IL-13 SD 8.477 versus 11.888. This count search tests hypothetical splits only. The allele rows also fit both full-sample means at 48/168 if each subject contributes two copies. Allele copies from one person are dependent.
- **Selection.** Suppose Table 4 measured all 81 cases, with only the dominant IL-13 analysis losing patients. Even allowing arbitrary group sizes, at least **11** would have to be absent. Taking the printed case counts 49/32 as upper bounds raises this to **12**, or **13** with 52/29 from collapsing genotypes. These bounds say nothing about how many observations actually went missing. They cease to apply if Table 4 also has missing measurements, the populations differ, the cells are mistranscribed or the dispersions are not sample SDs.

For that bound, let k be the retained count, d the difference between its mean and the full case mean, and W the sum of the two retained strata's within-group sums of squares. The full case sum of squares must be at least W + 81k d²/(81−k). This ignores the nonnegative variation between retained strata and within omitted observations. The calculation maximizes the full sum of squares over rounding endpoints, minimizes W and reduces d in favor of compatibility.

## Counts and tests

- **Table 3.** Control GG/AG/AA counts 15/12/1 sum to 28. A hypothetical AG count of 11 restores 27 and both allele counts. Asthma-only 14/9/4 collapses to 14/13, versus the printed dominant 11/16. The dominant Pearson χ² changes from 6.750 to 3.263 when only that split is restored. Neither crosses the 5% threshold with three degrees of freedom. The genotype χ² is 8.371 from printed counts or 7.768 after the hypothetical control edit. The abstract's impossible p of 7.053 matches Table 3's statistic. Even taking 7.053 as χ² with six degrees of freedom gives p = .316 versus .287 printed. Small expected cell counts and the Methods allowance for exact tests limit interpretation of that last discrepancy.
- **Table 5.** The reported rank-test statistics broadly reproduce their tail probabilities. In particular |z| = 2.398 gives two-sided p ≈ .01648. The published means and SDs cannot reconstruct ranks, test membership or show that the highlighted carrier comparison would survive a changed grouping.
- **[Figure 2 caption](https://pmc.ncbi.nlm.nih.gov/articles/PMC9342469/#f0002) and Results.** For the reported Pearson r = .352 and n = 81 the usual two-sided p is .001271. Even r from .3515 to .3525 gives .001249–.001292, above the printed p < .001. Using 108 gives .000187. A one-sided test or comparing a rounded p to the threshold could also change the label, although Methods specifies two tails. The correlation still passes .05 under either denominator.

Run `python -B check.py` for aggregate calculations using only the standard library. The script integrates the Pearson and F null distributions and evaluates the studentized range on two grids. No participant observations are used. The most informative missing details are per-assay denominators and exclusions by group, whether controls entered Table 5 or Figure 2, and the genotype cross-tabulation underlying the rank tests.
