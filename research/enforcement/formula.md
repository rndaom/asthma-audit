# How the disputed five-year infant-feeding study affected an asthma estimate

A 2024 review gave the Chandra study **17.3% of the weight** in a three-study asthma comparison. Removing it changes the pooled risk ratio from **0.90 to 1.06**. Both 95% confidence intervals include 1. The point estimate changes direction, while the review’s conclusion of no statistically significant difference for this outcome holds.

## Publication history and review decisions

- The [1997 report](https://pubmed.ncbi.nlm.nih.gov/9144119/) describes asthma and eczema after five years. The journal issued an [Expression of Serious Concern in 2016](https://doi.org/10.1097/MPG.0000000000001327) ([PMID 27457779](https://europepmc.org/article/MED/27457779)). This is a formal warning. The separate [1989 eczema paper and its retraction](canada.md) concern a different study.
- The [2018 Cochrane review](https://pmc.ncbi.nlm.nih.gov/articles/PMC6517017/#CD003664-bbs2-0035) groups PMID 9144119 under “Chandra 1989b” in the excluded studies. Its exclusion table says the original data could not be verified. This was a review eligibility decision.
- The [2024 review, Table 1 and reference 38](https://pmc.ncbi.nlm.nih.gov/articles/PMC11063603/#tbl1), identifies the 1997 paper. [Figure 2B, subgroup 1.2.3](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/cf01/11063603/69008246b4fb/gr2b.jpg) shows its direct contribution to asthma in children over two years old. A [Europe PMC citation search](https://www.ebi.ac.uk/europepmc/webservices/rest/MED/9144119/citations?format=json&pageSize=1000) checked on 28 December 2026 returned 97 citing records, with no later direct citation identified. A review citing another publication from the same study could escape this search.

## Asthma only

Counts below come from [the 2024 forest plot, page 10](https://pmc.ncbi.nlm.nih.gov/articles/PMC11063603/pdf/#page=10). Each entry gives events over the denominator used in the review. The outcome excludes the separate wheeze and eczema rows.

| Study | Partially hydrolyzed formula | Conventional cow’s milk formula | Published weight |
|---|---:|---:|---:|
| Lowe 2011 | 47/206 | 52/206 | 39.9% |
| von Berg 2016 | 82/557 | 68/556 | 42.8% |
| Chandra 1997 | 7/72 | 16/72 | 17.3% |

The [Memorial committee report, printed page 25](https://retractionwatch.com/wp-content/uploads/2015/10/chandra_report_memorial.pdf#page=27) describes 72 initially allocated per formula group, then 68 whey and 67 cow’s milk participants in follow-up accounts. The plot uses 72 in both arms. The available evidence does not establish how missing outcomes were handled. Substituting the smaller denominators would assume the events came from precisely those participants. The sensitivity check instead removes the entire study and re-estimates between-study variance.

| Random-effects comparison | Risk ratio (95% CI) | Two-sided p | I² |
|---|---:|---:|---:|
| All three studies | 0.901 (0.595–1.365) | 0.623 | 64.6% |
| Without Chandra | 1.057 (0.798–1.398) | 0.700 | 34.4% |

The first row reproduces the plot using unrounded calculations. The second is an independent sensitivity analysis. With two remaining studies, the heterogeneity estimate is imprecise. This calculation cannot determine whether the original data were accurate or why the reviewers included the study.

## Reproduce the calculation

Python 3, standard library. The calculation uses log risk ratios, a Mantel–Haenszel center for Cochran’s Q, a DerSimonian–Laird estimate of between-study variance and normal intervals.

```python
from math import erfc, exp, log, sqrt

studies = [(47, 206, 52, 206), (82, 557, 68, 556), (7, 72, 16, 72)]
for rows in (studies, studies[:2]):
    effects = [log(a*m/(n*c)) for a, n, c, m in rows]
    variances = [1/a - 1/n + 1/c - 1/m for a, n, c, m in rows]
    fixed = [1/v for v in variances]
    center = log(sum(a*m/(n+m) for a, n, c, m in rows) /
                 sum(c*n/(n+m) for a, n, c, m in rows))
    q = sum(w*(y-center)**2 for w, y in zip(fixed, effects))
    df = len(rows) - 1
    tau2 = max(0, (q-df)/(sum(fixed) - sum(w*w for w in fixed)/sum(fixed)))
    weights = [1/(v+tau2) for v in variances]
    mean = sum(w*y for w, y in zip(weights, effects))/sum(weights)
    se = 1/sqrt(sum(weights))
    print(exp(mean), exp(mean-1.96*se), exp(mean+1.96*se),
          erfc(abs(mean)/(sqrt(2)*se)), 100*max(0, 1-df/q))
```
