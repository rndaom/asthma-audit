# Which review contributed the seventeenth estimate?

The seventeenth row of [Xiao et al., Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12162592.1/fmed-12-1573596-g002.jpg) is labelled Jinfeng Li (2019). Its reported risk ratio is 0.63 (0.53–0.74). The likely source is [Li et al., reslizumab](https://pubmed.ncbi.nlm.nih.gov/27435534/), published online in 2016 and in print in 2017. The year conflicts. Three details support this match.

1. In the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12162592.1/Data_Sheet_1.docx), Table S4 puts Jinfeng Li in position 13. Row 13 in [Table 1 of the paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12162592/) cites Li, reference 8. The other Liu reviews have their own entries.
2. Figure S3A places this estimate with the anti-IL-5 or anti-IL-5 receptor therapies, consistent with reslizumab.
3. Figures S4A and S4B show 0.16 (0.10–0.23) for lung function and −0.26 (−0.36 to −0.16) for asthma control. All six numbers match the Li abstract. That abstract labels them standardized mean differences. The plots label them mean differences. The matching numbers alone cannot resolve the underlying units.

## Could rounding and a change of measure explain the ratio?

Li reports an odds ratio of 0.46 (0.35–0.59). Xiao section 2.6 describes recalculation when source measures differed. For a binary outcome and fixed control risk p, the corresponding risk ratio is OR / (1 − p + p × OR). This relationship does not in general convert an odds ratio into an event rate ratio for recurrent attacks.

Using the exact printed numbers and p = 0.50 gives 0.63 (0.52–0.74). Allowing each number its two-decimal rounding interval makes all three matches possible. For instance, use p = 0.505 and a log-symmetric odds ratio interval with endpoints 0.354 and 0.590. Its center is 0.457012. The converted values are 0.629674 (0.525402–0.744057). Both triples round to the published values.

This is a constructed example. Neither the control risk nor the conversion method was recovered. Different underlying trials, time windows, aggregation or outcome definitions could also matter. The numerical difference alone does not demonstrate a mistake.

Run this check in Python 3.

```python
from math import sqrt
low, high, risk = 0.354, 0.590, 0.505
odds = (sqrt(low * high), low, high)
ratios = tuple(x / (1 - risk + risk * x) for x in odds)
assert tuple(round(x, 2) for x in odds) == (0.46, 0.35, 0.59)
assert tuple(round(x, 2) for x in ratios) == (0.63, 0.53, 0.74)
```
