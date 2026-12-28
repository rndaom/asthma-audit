# Rechecking the asthma rows in the prenatal vitamin D review

[Review and methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174595/) · [Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174595/#fig4) · [Main reconstruction](40535465.md)

## What the published totals identify

The [six-year VDAART report, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7444088/#T2) gives 74/361 versus 59/346 for active asthma, a secondary outcome. These yield a crude risk ratio of **1.202 (95% CI 0.883–1.637)**. The review's Figure 4A shows **1.41 (1.03–1.92)**. Using 59/405 for controls reproduces that row, including the interval. The review's own [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174595/#tbl1) lists 346 for that arm.

Three checks narrow the explanation.

1. With 74/361 and 59 events fixed, 405 is the only integer denominator producing all three plotted values to two decimals under the ordinary log-risk-ratio Wald method. The point estimate alone restricts the denominator to 405–407. With both totals fixed at 361 and 346, no pair of positive integer event counts reproduces all three displayed numbers.
2. [Table 2 of the review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174595/#tbl2) gives 233 events in 1,127 controls. Subtracting the shared Goldring controls once, Chawes and the original three-year VDAART controls gives 1,127 − 50 − 271 − 401 = **405** and 233 − 7 − 47 − 120 = **59**. The [three-year VDAART trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC7479967/#T3) reports 401 controls, although review Table 1 says 400. With 346 instead of 405, the same summed control denominator would be 1,068.
3. These inputs reproduce all five weights, heterogeneity and the overall estimate by [the published-row reconstruction](40535465.md). Holding that structure fixed, replacing 405 with 346 changes the pooled RR from 0.936 to 0.895. Both pooled intervals include 1.

The row alone would be ambiguous if additional cells could change. For example, 75/361 versus 59/400 gives the same rounded row. Even if 405 was used, the source of that number cannot be identified from the published summaries. It is the baseline vitamin D arm size. It also equals 346 + 59, consistent with entering a control total in a field for controls without the event. The extraction sheet and meaning of its columns would distinguish these possibilities.

## Follow-up and eligibility

The [2016 trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC7479967/#T3) counts asthma **or** recurrent wheezing by the third birthday (98/405 versus 120/401). The [2020 follow-up](https://pmc.ncbi.nlm.nih.gov/articles/PMC7444088/) explicitly continues that randomized cohort. Its corresponding cumulative composite by age six was 176/405 versus 184/401. The active asthma comparison in Figure 4A concerns a different outcome with different denominators. The two VDAART rows account for 58.65% of the weight, yet represent one randomization. Summing their denominators does not count distinct children.

The review explicitly says its main model treats follow-up times as independent and reports checking one time point at a time. This is a disclosed analysis choice. The [supplement, Figures S1 and S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12174595.1/mmc1.docx) shows 12-comparison sensitivity plots with the respiratory infection study list. Figure S4 displays respiratory infections, with only the 2016 report in panel A and only 2020 in B despite the panel descriptions. I found no corresponding asthma-only sensitivity figure there. That does not establish whether one was calculated.

The eligibility criteria specify prenatal supplementation, randomized comparisons and relevant outcomes. They give no upper age limit for offspring. The search cutoff in Methods was September 30, 2024. [A 2019 six-year follow-up of the Danish trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC6439670/) appears relevant. It reported asthma in 23/274 versus 18/268, with medication use required for its definition. The trial was unblinded at age three. This report was absent from review Table 1 and I could not identify its title in supplementary Table S2. The review also says all included studies reported respiratory infections. Requiring that primary outcome, a restriction absent from the stated eligibility list, could explain the difference. The screening log would clarify whether the report was assessed and why it was omitted.

## A second ambiguity in the original Danish paper

[Chawes et al., Table 2 and the results paragraph on asthma at age three](https://cdn.jamanetwork.com/article-minimal/2484338) report 69 cases in 549 children. The two listed arm counts, 32 and 47, add to 79. The control percentage, overall count, odds ratio, interval and p-value all agree with **37** rather than 47 under ordinary unadjusted calculations.

| Control cases out of 271 | Control proportion | Total with 32/278 treated cases | Odds ratio (95% CI) | Two-sided p |
|---|---:|---:|---:|---:|
| 47 as printed | 17.34% | 79 | 0.620 (0.382–1.006) | 0.0530 |
| 37 as a sensitivity check | 13.65% | 69 | 0.823 (0.496–1.364) | 0.4495 |
| Published summary | 14% | 69 | 0.82 (0.50–1.36) | 0.45 |

The count of 37 is an inference. A verified correction or primary data would be needed to replace the published value. Figure 4A agrees with the printed 47. This discrepancy appears in the original trial report itself.

## Why the choice matters at three years

For a separate exploratory analysis, keep only age-three results and use each randomized cohort once. [Goldring et al., Tables 2–4](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066627) allow combining the two dose groups as 15/107 versus 7/50, avoiding repeated controls. Their outcome is wheezing with a positive asthma predictive index. The other outcomes are the Danish asthma classification and the VDAART composite. Keep those differences in mind.

| Danish control count | Pooled RR (95% CI) | Two-sided p |
|---|---:|---:|
| 47 | 0.784 (0.645–0.952) | 0.0141 |
| 37 | 0.825 (0.678–1.005) | 0.0561 |

This three-year sensitivity check crosses the conventional 0.05 threshold. The effect estimates remain close. This calculation does not overturn the published all-ages pooled conclusion or demonstrate a clinical benefit. The three outcomes are clinically different, the dose groups are combined, and the time restriction is exploratory.

## Calculation

The following Python code uses positive counts, ordinary log-Wald intervals and inverse-variance DerSimonian–Laird weights. The estimated between-study variance truncates to zero in both three-year scenarios.

```python
from math import erfc, exp, log, sqrt

z = 1.95996398454

def row(a, n, b, m):
  r = (a / n) / (b / m)
  v = 1/a - 1/n + 1/b - 1/m
  return log(r), v

def summary(y, v):
  h = z * sqrt(v)
  return exp(y), exp(y-h), exp(y+h), erfc(abs(y) / sqrt(2*v))

def matches(a, n, b, m):
  y,v = row(a,n,b,m)
  if v == 0:
    return False
  values = summary(y,v)
  return tuple(round(x, 2) for x in values[:3]) == (1.41,1.03,1.92)

print([m for m in range(405,408) if matches(74,361,59,m)])
print([(a,b) for a in range(1,362) for b in range(1,347) if matches(a,361,b,346)])
print(matches(75,361,59,400))

for b in (47,37):
  odds = (32/246) / (b/(271-b))
  print("Danish odds ratio", summary(log(odds), 1/32+1/246+1/b+1/(271-b)))
  data = [row(15,107,7,50), row(32,278,b,271), row(98,405,120,401)]
  w = [1/v for y,v in data]
  fixed = sum(y/v for y,v in data)/sum(w)
  q = sum((y-fixed)**2/v for y,v in data)
  tau2 = max(0, (q-2)/(sum(w)-sum(x*x for x in w)/sum(w)))
  var = 1/sum(1/(v+tau2) for y,v in data)
  effect = var*sum(y/(v+tau2) for y,v in data)
  print("Age-three risk ratio", summary(effect,var))
```
