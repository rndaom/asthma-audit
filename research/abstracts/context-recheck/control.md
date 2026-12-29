# Asthma control counts differ between two forest plots

Checked 29 December 2026. In [this five-study meta-analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9930770/), Table 1, Table 6 and Figure 5 support the same direction for the pooled odds ratio. Figure 5 has the time labels in the opposite order to Table 1. Figure 4 uses two different numerators. Both comparisons use denominators totaling 4,412.

| Row in Table 1 and plots | Available | Before in Table 1 | During in Table 1 | Controlled in Figure 4 | Figure 4 count as % | Table 5 % |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2,220 | 723 | 1,496 | 1,496 | 67.4 | 67.4 |
| 2 | 85 | 49 | 64 | 50 | 58.8 | 58.8 |
| 3 | 1,363 | 421 | 850 | 850 | 62.4 | 62.4 |
| 4 | 618 | 354 | 383 | 383 | 62.0 | 60.0 |
| 5 | 126 | 68 | 71 | 57 | 45.2 | 45.2 |
| Total | 4,412 | 1,615 | 2,864 | 2,836 | | |

Figure 5 calls the column totaling 2,864 “before” and the one totaling 1,615 “during”. For example, the first row gives (1496/724) divided by (723/1497) = 4.28. All five Table 6 odds ratios agree at two decimals with during versus before as defined by Table 1. The [second study's abstract](https://pubmed.ncbi.nlm.nih.gov/31038269/) reports risk-domain control of 75.3% versus 57.7%, close to 64/85 versus 49/85. Table 1 notes that 38 of those 85 received the specific combination under review. The group of 85 should not be assumed to represent only that treatment.

## What the calculations reproduce

Using the Table 1 counts, the [aggregate replay](control.py) gives **2.214 (1.292–3.795)** and I² of 96.44%. The two-sided normal test for the pooled log odds ratio gives P = 0.00385. The heterogeneity test gives Q = 112.26 on four degrees of freedom, P < 0.001. Figure 5 prints P < 0.001 beside I². The abstract and Results also attach P < 0.001 to the improvement claim. The plotted heterogeneity test cannot establish that effect P value.

As a separate check on Table 5, the Figure 4 counts reproduce the fixed and random pooled percentages (64.4% and 60.6%), all ten printed weights and I² of 87.78% using inverse variances of the untransformed proportions. The Methods describe a Freeman–Tukey transformation. The agreement alone cannot identify the software settings. Row 4 gives 383/618 = 61.97%, compared with 60.0% in the table.

The odds ratio replay uses inverse-variance weighting on log odds ratios, DerSimonian–Laird between-study variance and a normal interval. It treats the two margins as independent for this calculation. Four of five random-effects weights match Table 6 at one decimal. The fourth is 21.248% against 21.3% printed.

Substituting the Figure 4 counts for the during column while retaining Table 1's before counts gives **1.77 (0.97–3.23)** under the same calculation. This is a sensitivity check only. The paper uses multiple definitions of control. The displays do not establish that the two sets of counts describe interchangeable endpoints. Marginal counts alone also cannot reconstruct the paired transitions or determine the appropriate uncertainty for repeated observations. Neither calculation establishes a causal treatment effect.

Run `python3 -B research/abstracts/context-recheck/control.py` from the repository root. This review concerns P values on the same side of 0.05 and is separate from the [threshold screen](meta.md).
