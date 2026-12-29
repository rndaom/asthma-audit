# A recurrence ratio that repeats the lower limit

In a [review of vitamin D and childhood asthma](https://www.sciencedirect.com/science/article/pii/S0882596321002098), the [abstract](https://pubmed.ncbi.nlm.nih.gov/34366195/) gives **RR 0.35 (95% CI 0.35–0.79), P = 0.002** for asthma recurrence. A later [umbrella review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13210331/) gives **0.53** with the same limits.

The later [supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC13210331/#nutrients-18-01560-s001) helps identify the comparison. Its reference 13 matches reference 23 in the main article by title, journal, year and pages.

* Table S3, PDF page 12, attributes the recurrence estimate to the 2022 review. It lists six trials, 802 children, RR 0.53 (0.35–0.79), P = 0.002 and I² = 16%.
* Table S5, PDF page 17, gives group sizes of 410 and 392 without the recurrence event counts. These are distinct from the four trials in the asthma control row on PDF page 13.
* Table S6, PDF page 20, gives no recurrence definition for the review as a whole. It lists a six-month definition for one included trial.

## Arithmetic check

For a symmetric interval on the log scale the geometric midpoint is 0.52583, which rounds to 0.53. The displayed limits imply a two-sided normal P near 0.0020 at the midpoint. At 0.35 the same interval width implies P near 0.00000043. Rounding the displayed limits cannot place the midpoint near 0.35.

```python
from math import erfc, log, sqrt

low, high = 0.35, 0.79
se = log(high / low) / 3.92
for ratio in (low, sqrt(low * high), 0.53):
    print(ratio, erfc(abs(log(ratio)) / (sqrt(2) * se)))
assert sqrt((low - 0.005) * (high - 0.005)) > 0.51
```

Checked 29 December 2026. The abstract's 18.4% and 35.9% give a crude ratio near 0.51. A pooled ratio need not equal that quotient. The later review supports a possible duplication of the lower limit in the earlier abstract. Its extraction and occasional recalculation procedures do not establish which value appeared in the original forest plot. We could not verify that plot or reconstruct the six trials from these totals. No correction link appeared in the retained record for the earlier review.
