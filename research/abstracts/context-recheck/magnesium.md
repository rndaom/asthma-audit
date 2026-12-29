# Which group is in the numerator?

Checked 29 December 2026. Two reviews of intravenous magnesium in childhood asthma use different comparisons. The trial tables help distinguish a change in comparison direction from a change in the counts.

## Aminophylline versus magnesium

The [review abstract](https://pubmed.ncbi.nlm.nih.gov/40562457/) describes fewer admissions and less need for additional medication with magnesium, alongside two risk ratios above one. The [review Results](https://adc.bmj.com/content/early/2025/06/25/archdischild-2024-327838) identify one trial of 131 children for this comparison. Both directions make sense with **aminophylline first**. There are also two differences in the inputs.

The [trial](https://www.scielo.cl/pdf/andesped/v92n3/en_2452-6053-andesped-andespediatr-v92i3-2969.pdf#page=5) reports 66 children receiving aminophylline and 65 receiving magnesium. Table 3 on page 371 places magnesium first. The table below reverses the order for comparison with the review. Each pair gives events divided by the group size. Intervals are 95% log-Wald limits.

| Outcome | Trial counts in review order | RR from those counts | Review RR | Counts in indexed supplement |
|---|---|---|---|---|
| Hospital admission | 63/66 vs 42/65 | 1.48 (1.22–1.78) | 1.52 (1.26–1.84) | [63/65 vs 42/66](https://adc.bmj.com/content/archdischild/early/2025/06/25/archdischild-2024-327838/DC2/embed/inline-supplementary-material-2.pdf?download=true#page=8) |
| Secondary failure | 32/66 vs 5/65 | 6.30 (2.62–15.17) | 6.30 (2.62–15.17) | No separate input check |
| Transfer to intensive care | 7/66 vs 3/65 | 2.30 (0.62–8.50) | 1.72 (0.53–5.61) | [7/66 vs 4/65](https://adc.bmj.com/content/archdischild/early/2025/06/25/archdischild-2024-327838/DC2/embed/inline-supplementary-material-2.pdf?download=true#page=10) |

The admission denominators switch places in supplementary Figure 2. Supplementary Figure 4 has one more intensive care event in the magnesium group. The indexed rows reproduce both review ratios and all four limits. The trial text on pages 369 and 371 agrees with Table 3 on the counts. Neither difference changes which intervals include one.

On page 369 the trial describes switching treatment after three hours for persistent severe symptoms and lists the need for another drug at 180 minutes among secondary outcomes. Its secondary failure counts reproduce the review's additional medication result. The numerical match does not establish that the outcome definitions are interchangeable.

We could read indexed text for the review and supplement, including sections 1.1.2 and 1.3.1 of the plots. The study label in both indexed rows differs in spelling from the citation in the review text. The year, comparison and sample size agree. We could not check the original plot images. The cause of the differences remains unresolved.

## Magnesium versus control

The [other abstract](https://pubmed.ncbi.nlm.nih.gov/40562459/) gives a risk ratio of 0.17 (0.15–0.54) for non-invasive ventilation. The [review Results](https://adc.bmj.com/content/early/2025/06/25/archdischild-2024-327486) give **0.05** for the lower limit. The [trial Results, page 294](https://www.sap.org.ar/docs/publicaciones/archivosarg/2012/v110n4a03e.pdf#page=4), give 3/76 versus 16/67. Those counts yield 0.17 (0.05–0.54), P = 0.003. The trial labels the arms A and B in opposite orders in its summary and Methods. We followed the treatment descriptions in Results. The totals of four and 22 also include invasive ventilation.

Separately, the abstract labels 0.70 (0.54–0.90) for hospitalization a mean difference. The Results label the same numbers a risk ratio. We did not reconstruct that pool.

## Recheck

Run `python3 -B research/abstracts/context-recheck/magnesium.py`. The script uses the standard error of the log risk ratio for two independent groups and a normal multiplier of 1.96. Adding `--cache .local/direct` checks the retained abstract page and the absence of indexed correction links there. Later updates remain possible. The calculations address reporting consistency and do not compare treatment options across trials.

See [checks within the two trial reports](trials.md) for the baseline comparisons, score intervals and adjusted estimates.
