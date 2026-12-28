# Can the published rs20541 pools be reconstructed?

[Review, DOI 10.1111/iji.70018](https://onlinelibrary.wiley.com/doi/10.1111/iji.70018), §§2.1–2.4, 3.2–3.3, Tables 1–2. Checked 2026-12-28.

**The asthma estimate, interval and P value appear to come from different calculations.** A conventional calculation gives a nominal association for one genetic contrast. That association depends on phenotype selection and which studies are included. The review itself explicitly describes its asthma result as nonsignificant because the printed interval spans one. Excluding the Egyptian study alone barely changes the conventional asthma estimate. The clearest overlap in the broader atopy group is a nested Japanese sample, and the clearest duplicate in the review is in the separate cancer group.

## Why the asthma numbers disagree

For the six asthma rows, compare the A-carrier contrast (AA + GA versus GG).

| Calculation | OR | 95% CI | Two-sided P | Q test P |
|---|---:|---:|---:|---:|
| Table 2, asthma DOM column | 1.16 | 0.85–1.47 | .04 | .56 |
| Raw OR, weights from study interval widths | 1.159 | 0.853–1.465 | .308 | .556 |
| Log OR, conventional inverse variance | 1.293 | 1.016–1.645 | .037 | .288 |

The first reconstruction matches the printed estimate, interval and heterogeneity to within .01. The second matches the printed significance test. A two-sided normal test consistent with the published symmetric interval gives approximately .31. A rounding difference cannot move that to .04. The [five asthma comparisons](table2.csv) all give the printed P values to two decimals under log pooling with undefined rows omitted.

The contrast labels matter. Section 2.4 and the Table 2 footnote define DOM as GG + GA versus AA and REC as AA + GA versus GG. Literal DOM gives a conventional OR of 0.945 (0.586–1.524), P = .816 with one undefined row omitted. The numerical pattern in the DOM column instead fits AA + GA versus GG. The REC column fits AA versus GA + GG. The script keeps the numerical mapping for comparisons, with separate `literal_footnote` rows. The other three comparisons are A versus G, AA versus GG and AA versus GA.

This pattern extends beyond asthma. [Agreement counts](fit.csv) cover all 45 comparisons in the nine non-ethnicity rows of Table 2. For the 35 outside cancer, the raw-width method reproduces all 105 printed ORs and interval endpoints to within .01 and all 35 Q probabilities to within .005. Only 6 of its 35 effect P values agree to within .005, compared with 32 of 35 under conventional log pooling. Including cancer, the counts for effect P are 8 and 34 out of 45, respectively. These are diagnostic fits. The statistical files and exact software commands were unavailable, and these fits do not establish which operations the authors performed.

## Asthma sensitivity

All results below use conventional log pooling for the carrier contrast. The full set of leave-one-out calculations is in [pools.csv](pools.csv).

| Input change | OR | 95% CI | P |
|---|---:|---:|---:|
| Six printed asthma rows | 1.293 | 1.016–1.645 | .037 |
| Omit Hafez | 1.300 | 1.015–1.665 | .038 |
| Enter literal Hafez control counts, despite their sum of 28 | 1.287 | 1.011–1.638 | .040 |
| Combine Hafez asthma-only and dual-diagnosis cases | 1.259 | 0.991–1.599 | .059 |
| Omit Bottema | 1.148 | 0.880–1.496 | .309 |
| Omit Resende | 1.236 | 0.930–1.642 | .144 |

These are alternative analyses. The last two demonstrate influence without establishing grounds to exclude either study. Section 3.3 gives a general stability statement, with no subgroup-specific leave-one-out values available here for comparison. The printed asthma interval already includes one. The nominal log-scale result is one of several contrasts tested, with no multiplicity correction applied in this reconstruction.

[Hafez et al., Table 3](https://www.dovepress.com/article/fulltext_file/373098/aW1n/JAA_A_373098_t0003.jpg) report 27 subjects in each of four groups. The review uses 14/9/4 for asthma alone and 19/8/0 for allergic conjunctivitis alone, omitting 19/6/2 for concurrent asthma and conjunctivitis. The two included rows share 15/11/1 controls. The primary displays 15/12/1, totaling 28. An AG count of 11 follows from the stated n = 27, the homozygotes and both allele totals. Changing that count is a plausible reconciliation. No author clarification was verified. For the broader asthma definition, adding the two affected groups gives 33/15/6, against one control group. Whether the broader phenotype belongs depends on the target question.

The review requires age ≥18. The [primary Methods](https://doi.org/10.2147/JAA.S373098) give median ages of 32.73 for all allergic cases and 31.33 for controls. Tables 1–2 report means and SDs, including 39.30 ± 15.06 for asthma alone and 34.26 ± 12.43 for dual diagnoses. None establishes a minimum age. Adult-only eligibility for this source remains unverified. See [the primary-study arithmetic](../../abstracts/probabilities/followup.md) for the inconsistent age SDs. A mean and a median can legitimately differ.

## Denominators and overlap

[Table 1 transcription](table1.csv) covers 53 rows in 45 study entries. The following counts distinguish enrollment from genotyped observations. The final column counts identical controls only once within each entry. It leaves all case rows in place, including overlapping cases, so it cannot count unique people.

| Section | Narrative total | Narrative cases + controls | Difference from total | Table n sum | Genotyped cases | Controls by row | Controls once |
|---|---:|---:|---:|---:|---:|---:|---:|
| Atopy | 5,292 | 2,258 + 3,182 | +148 | 5,233 | 2,146 | 4,149 | 3,164 |
| Cardiopulmonary | 4,960 | 2,773 + 2,187 | 0 | 4,963 | 2,697 | 1,962 | 1,962 |
| Autoimmune | 18,642 | 6,550 + 12,239 | +147 | 18,642 | 6,478 | 19,191 | 12,198 |
| Cancer | 10,316 | 4,464 + 5,704 | −148 | 10,316 | 4,382 | 5,490 | 5,490 |

The opposite 148 differences do not show that individuals moved between categories. In [25 of 45 entries](studies.csv), the n column differs from summed case counts plus controls counted once. Missing genotype calls, exclusions, nested groups and full-study denominators can explain many. For instance, [Bottema](https://pubmed.ncbi.nlm.nih.gov/20484924/) enrolled 118 cases and 102 controls in its unrelated sample, versus 114 and 89 genotyped in the review. The [Mexican study](https://www.mdpi.com/2075-4418/10/5/273) supports 141 cases and 345 controls, which cannot fit its review n of 211.

- The [Miyake rhinoconjunctivitis study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3214177/) explicitly takes its 293 physician-diagnosed cases from the 393 main cases. Both rows use the same 766 genotyped controls. Adding 393 + 293 + 767 enrolled controls yields exactly the printed 1,453, counting the subset twice. The [eczema report](https://pmc.ncbi.nlm.nih.gov/articles/PMC3206833/) also draws from the same 1,492 consenting women. The exact overlap of analytic groups across reports is unknown.
- [Resende](https://pubmed.ncbi.nlm.nih.gov/27561723/) describes one group of 192 controls. Both disease rows reproduce that group's counts. Together with Hafez and Miyake the three repeat control vectors account for 985 extra atopy control observations. Section 2.2 expressly treats different disorders independently. Shared controls and nested cases violate the usual independence assumption if pooled together. The six-row asthma subset does not include these repeat comparisons.
- Keeping only the first atopy comparison per paper shifts the conventional AA versus GG result from 1.285 (1.008–1.639), P = .043 to 1.166 (0.838–1.622), P = .364. Excluding Hafez alone gives 1.254 (0.971–1.620), P = .082. These omit undefined cells. The first-row choice illustrates sensitivity, without estimating correlation between reports. The `one_Miyake` scenario additionally omits the eczema paper.
- [Row checks](row-checks.csv) identify two allele inconsistencies. Yang cases 193/218/82 imply 382 A alleles versus 342 printed. Broen controls 704/1107/435 imply 2,515 G and 1,977 A versus 2,516 and 1,976. All calculated control Hardy–Weinberg Pearson P values exceed .05. These checks use the published rows only.

## Separate cancer finding

The bibliography lists Jin, T., X. Li, J. Zhang and Tianbo, J., L. Xiaolan, Z. Jiayi with the same title, year, journal and volume. The [single original paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3655821/) is by Tianbo Jin and colleagues. Both Table 1 entries contain 41/21/10 and 134/133/35 with identical n, frequencies and quality score. This is a duplicated publication in the extraction table. The number of times it entered each final calculation cannot be proven from the table alone.

Using all five listed glioma rows, the conventional carrier comparison gives 0.513 (0.272–0.968), P = .039. Removing one duplicate gives 0.478 (0.202–1.131), P = .093. The corresponding all-cancer allele comparison moves from P = .046 to .063. These use the printed counts and cannot be substituted directly for the reported results.

A diagnostic omission of [Shamran](https://www.medsci.org/v12p0790.htm) while retaining both Jin entries matches the review's glioma ALL, DOM and HOM estimates, intervals and Q probabilities by raw-width pooling, and effect P values by log pooling, all within .01. For example, ALL then yields 0.815 (0.679–0.951), Q P = .848 on the raw scale and effect P = .018 on the log scale. Table 2 gives 0.82 (0.68–0.95), .85 and .02 with N = 5. Shamran's primary table supports its extreme printed counts. This exploratory match does not establish a reason for omission or demonstrate that an exclusion actually occurred.

## Reproduction and limits

Run `python3 -B audit.py` then `python3 -B test_audit.py`. Only the standard library and the two input CSVs are required. Five tests passed in a separate temporary copy with byte-identical regenerated outputs. The tests independently compare the restricted likelihood against a grid for five random-effects fits, check analytic tails, and reconstruct the asthma odds ratio from separate carrier counts.

The numeric line identifiers are local cross-references. In Table 1, g, h and a denote GG, GA and AA, with 1 for cases and 0 for controls. Blank n cells continue the preceding entry. Miyake1 and Miyake2 refer to the rhinoconjunctivitis and eczema papers. Both Hegab country rows are included. Section names and phenotype abbreviations follow the publication. One composite psoriasis subgroup uses Ps, PsA and PsV. The non-ethnicity summary rows in [table2.csv](table2.csv) preserve printed two-decimal probabilities, including values rounded to zero.

For cells a, b, c, d in case-exposed, case-reference, control-exposed, control-reference order, OR = ad/bc. Log variance is the sum of their reciprocals. `log` pools log odds ratios and exponentiates the limits. `width` pools untransformed odds ratios with standard error equal to the individual log-Wald interval width after exponentiation divided by 3.91993. This latter calculation tests an explanation for the output. It can yield invalid negative limits. Each uses inverse variance, its own Cochran Q, REML when Q P < .10, and a two-sided normal test against the appropriate null. The default allele analysis uses printed counts. `recount_log` derives alleles from genotypes. `omit` drops undefined comparisons and `half` adds 0.5 to all four cells of the affected comparison. The review does not specify this handling. Its underlying commands, supplement-level demographic inputs and individual records were not audited. Arithmetic discrepancies and analytical sensitivity alone do not establish fraud.
