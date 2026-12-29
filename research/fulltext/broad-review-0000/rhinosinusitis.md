# Treatment comparisons in chronic rhinosinusitis

**Correction, 29 December 2026 Eastern time.** The [original review](README.md) overstated the agreement of the P values. Two mepolizumab rows in [PMC12680772, version 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12680772.1/PMC12680772.1.xml) give two-sided P values above 0.001 when calculated from the reported t statistics and degrees of freedom. Both remain below 0.05. The [article’s Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC12680772/) apply P < 0.001 to all four comparisons with dupilumab.

| Mepolizumab row | Estimate | SE | t | df | Reported P | Recalculated P |
|---|---:|---:|---:|---:|---:|---:|
| Table 3, nasal polyp score | 1.397 | 0.395 | 3.530 | 86.3422 | <0.001 | 0.000669 |
| Table 4, smell identification | −1.376 | 0.454 | −3.025 | 87.5931 | <0.001 | **0.003263** |
| Table 5, peak nasal inspiratory flow | −26.661 | 11.950 | −2.231 | 85.029 | <0.001 | **0.028313** |
| Table 6, smell rating | 2.665 | 0.540 | 4.934 | 225.010 | <0.001 | 0.000002 |

Each comparison uses XML row 6 and the two-sided Student t probability `2 × Pr(T_df ≥ |t|)`. Substituting estimate divided by SE gives 0.003206 for Table 4 and 0.028310 for Table 5. Even increasing the absolute t statistics by 0.001 leaves both P values above 0.001. These rows concern smell and nasal airflow. The paper reports asthma control separately in Table 2.

The [seven original flags](adjudications.csv) (BREV0000-189 through 195) concern differences between t and estimate divided by SE. For each flag, dividing the displayed estimate by the displayed t gives a possible SE that truncates to the printed three decimals. For example, 1.376 / 3.025 = 0.454876, which truncates to 0.454. This possible display convention does not explain the P values. The exact fitted output is unavailable.

Table 4 corresponds to BREV0000-194. Table 5 surfaced during follow-up. The seven original verdicts and the batch counts remain unchanged. The original notice checks found no linked correction. This follow-up used the same archived XML and did not refresh notice searches.
