# Exhaled nitric oxide thresholds in BREATHE

[Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC10026007/#TB5) compares four groups within each asthma severity category. Two of the 16 fractions at the 25 and 50 ppb thresholds disagree with their percentages. The choice of which number to retain changes whether one comparison meets the paper's stated cutoff of 0.0001.

| At least 50 ppb | Printed | From the fraction | What else fits |
|---|---|---|---|
| Severe asthma, elevated blood eosinophils only | 3/8 (13%) | 37.5% | 1/8 gives 12.5%, or 13% with half-up rounding. |
| Mild-to-moderate asthma, both blood and sputum eosinophils elevated | 17/40 (39%) | 42.5% | No integer count out of 40 rounds to 39%. A nearby fraction, 16/41, gives 39.02%. |

The severe group has the same 3/8 count one row up, at 25 ppb, where the paper gives 38%. The continuous summary immediately above that gives a median of 17 and upper quartile of 39 ppb. If three of eight observations were at least 50, the sixth ordered observation would be at least 50. An upper quartile calculated from observations six and seven, including ordinary linear interpolation, would then be at least 50. This check assumes the same eight observations and a compatible quartile convention. Copying the count from the adjacent row is one possibility. Neither the summary nor the percentage establishes a corrected count.

## Do the tests agree?

| Severity and threshold | Printed P | Recalculation from the printed fractions |
|---|---|---|
| Severe, 25 ppb | 0.0004 | 0.0003663 by Fisher's exact test |
| Severe, 50 ppb | <0.0001 | 0.0000804 by Fisher's exact test |
| Mild-to-moderate, 25 ppb | <0.0001 | 0.0001128 by Pearson's chi-square test |
| Mild-to-moderate, 50 ppb | <0.0001 | 0.00000176 by Pearson's chi-square test |

Replacing three positives with one in the severe 50 ppb row gives P = 0.0001243. The sputum-only denominator also changes from 16 in the header to 14 in this row. Keeping all 16 and the same two positives gives P = 0.0001082 with one blood-only positive, or 0.0000618 with three. These scenarios cross the displayed threshold. All remain below 0.001.

In the mild-to-moderate group, the 50 ppb comparison stays below 0.0001 using 17/40, the header denominator of 42, or 16/41. For the 25 ppb row, Pearson's statistic is 20.8549 with three degrees of freedom. A likelihood-ratio test gives P = 0.0001548. Neither supports a strict inequality below 0.0001. Display rounding or different analysis inputs remain possible. The comparisons test differences across all four groups and cannot establish a specific pairwise effect.

## Reproduction and limits

Checked 29 December 2026 UTC against [version 1 XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC10026007.1/PMC10026007.1.xml), Table 5 rows 3 and 23–25, including the test symbols in the footnote. The [initial screen](../../fulltext/review-12500/adjudications.csv) records the two fraction flags as REV12500-45 and REV12500-46. The [archive catalog](../../discovery/pmc/versions.csv) lists one version. The [Europe PMC record](https://europepmc.org/article/MED/36949964) and the Crossref updates search for [the paper's DOI](https://doi.org/10.1183/23120541.00483-2022) returned no linked correction. Unindexed changes, missing measurements and the actual calculation settings remain unverified.

Run `python -B research/replications/breathe-feno/check.py --out tests.csv` and compare with [the saved results](tests.csv). Add `--online` to verify the XML hash, header totals, threshold cells and the severe blood-only quartiles. The four columns are neither elevated, both elevated, sputum only and blood only. Each test uses a two-by-four table of counts meeting and falling below the threshold. The exact test fixes both margins and sums tables with probability no greater than the observed table, including ties. The chi-square tests use three degrees of freedom without a continuity adjustment. Alternative inputs are sensitivity checks only.
