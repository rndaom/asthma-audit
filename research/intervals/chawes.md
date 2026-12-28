# Chawes 2016 asthma counts and their use in later reviews

Checked 28 December 2026. [Chawes et al., JAMA 2016, Table 2 and Results under Asthma](https://jamanetwork.com/journals/jama/fullarticle/2484338) reports 69 diagnoses among 549 children at age three. Its arm counts sum to **79**. A control count of **37** reconciles the published total and all the displayed effect statistics. That count remains an inference. The inconsistency concerns a secondary outcome.

## Internal check

The paper gives 32/278 in the high-dose arm and 47/271 in the standard-dose arm. Each mother was prescribed 400 IU/day, with an additional 2400 IU/day in the high-dose group. The printed overall total and high-dose count imply 69 − 32 = 37 controls with asthma.

| Quantity | Reported | Using 47 controls with asthma | Using 37 controls with asthma |
|---|---:|---:|---:|
| Cases in both arms | 69 | 79 | 69 |
| Overall percentage | 13% | 14.39% | 12.57% |
| Control percentage | 14% | 17.34% | 13.65% |
| Control minus high-dose risk, percentage points (95% CI) | 2 (−3 to 8) | 5.83 (−0.03 to 11.70) | 2.14 (−3.41 to 7.69) |
| Odds ratio (95% CI) | 0.82 (0.50–1.36) | 0.620 (0.382–1.006) | 0.823 (0.496–1.364) |
| Two-sided Wald p, odds ratio | 0.45 | 0.0530 | 0.4495 |
| Risk ratio (95% CI) for later pooling | — | 0.664 (0.437–1.007) | 0.843 (0.542–1.312) |

Both count choices leave the individual comparison above p = 0.05. The displayed 47 makes the apparent relative reduction in risk roughly 34% instead of 16%. The neighboring primary outcome, persistent wheeze by age three, has 47/295 in the high-dose group and 57/286 controls. A copying error is possible. The matching number alone cannot establish the cause. The discrepancy does not change the reported primary outcome.

## Downstream calculations

The following checks change only the Chawes control count. They leave all other inputs as printed or reconstructed, including other open questions about follow-up and denominators. The intervals are 95% CIs for risk ratios.

| Review and location | Using 47 | Using 37 | Evidence for input |
|---|---|---|---|
| [Chinese Medical Journal 2022, Figure 3, pregnant women](https://pmc.ncbi.nlm.nih.gov/articles/PMC8812613/#F3) | 1.014 (0.815–1.262) | 1.096 (0.876–1.370) | [Plot explicitly shows 47/271](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/6e9d/8812613/2ac95f2049cb/cm9-135-276-g003.jpg) |
| [BMC Pulmonary Medicine 2023, Figure 2A](https://pmc.ncbi.nlm.nih.gov/articles/PMC10276459/#Fig2) | 0.924 (0.665–1.283) | 1.006 (0.804–1.258) | [Plot explicitly shows 47/271](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/18bd/10276459/25fc1ed2d55e/12890_2023_2514_Fig2_HTML.jpg) |
| [World Allergy Organization Journal 2025, Figure 4A](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174595/#fig4) | 0.936 (0.670–1.308) | 0.991 (0.736–1.333) | [The full reconstruction](40535465.md) matches the figure with 47/271. The figure prints effect estimates only. |

The 2023 point estimate moves across 1. Both intervals are compatible with either benefit or harm. No pooled comparison changes conventional statistical significance. Holding the Chawes count at 37 and also using the original six-year VDAART control denominator of 346 in the 2025 reconstruction gives 0.934 (0.766–1.140). All are sensitivity checks, not corrected clinical estimates.

## Source and correction checks

- The [publisher HTML](https://cdn.jamanetwork.com/article-minimal/2484338) and [indexed text of a paginated copy](https://www.academia.edu/52929046/Effect_of_Vitamin_D3Supplementation_During_Pregnancy_on_Risk_of_Persistent_Wheeze_in_the_Offspring) both show the 47 (14%) entry. The [publisher PDF endpoint](https://jamanetwork.com/journals/jama/articlepdf/2484338/joi150163.pdf) returned HTTP 403 on direct download. Its search preview resolved to publisher HTML. The original PDF pixels could not be independently checked.
- [ClinicalTrials.gov NCT00856947](https://clinicaltrials.gov/study/NCT00856947) and the [EU register](https://www.clinicaltrialsregister.eu/ctr-search/search?query=2008-007871-26) did not supply posted results to adjudicate the count. The [same Danish cohort's six-year report](https://jamanetwork.com/journals/jama/fullarticle/2727437) describes annual persistent wheeze or asthma and asthma at age six. Those endpoints cannot independently verify the exact age-three asthma-only numerators. This cohort is distinct from the US VDAART trial.
- No linked correction surfaced in [PubMed](https://pubmed.ncbi.nlm.nih.gov/26813208/), [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:26813208&resultType=core&format=json), [Crossref](https://api.crossref.org/works/10.1001/jama.2015.18318) or a targeted erratum search. A source frequency table for the 549 assessed children or a correction from the authors would resolve the actual count.

## Reproduction

Run with Python 3. Each row has the exposed cases, exposed total, control cases and control total. The 2022 check uses the printed fixed-effect Mantel–Haenszel method. Restricted maximum likelihood reproduces the 2023 plot's random-effects variance of 0.0530 and its pooled estimate. The linked 2025 check uses DerSimonian–Laird. To repeat that sensitivity analysis, replace 47 with 37 in its Chawes row and run both denominator scenarios.

```python
from math import erfc, exp, log, sqrt

def interval(ratio, variance):
  se = sqrt(variance)
  return (ratio, ratio*exp(-1.96*se), ratio*exp(1.96*se),
          erfc(abs(log(ratio))/sqrt(2*variance)))

def trial(c):
  a, b, d = 32, 278, 271
  diff = c/d - a/b
  width = 1.96*sqrt(c/d*(1-c/d)/d + a/b*(1-a/b)/b)
  print("Total, proportions, risk difference", a+c, (a+c)/(b+d), c/d,
        diff, diff-width, diff+width)
  print("OR", interval(a*(d-c)/((b-a)*c), 1/a+1/(b-a)+1/c+1/(d-c)))
  print("RR", interval(a*d/(b*c), 1/a-1/b+1/c-1/d))

def mh(rows):
  r = sum(a*d/(b+d) for a,b,c,d in rows)
  s = sum(c*b/(b+d) for a,b,c,d in rows)
  v = sum(((a+c)*b*d-a*c*(b+d))/(b+d)**2 for a,b,c,d in rows)
  return interval(r/s, v/(r*s))

def reml(rows):
  y = [log(a*d/(b*c)) for a,b,c,d in rows]
  v = [1/a-1/b+1/c-1/d for a,b,c,d in rows]
  lo, hi = 0, 10
  for _ in range(80):
    tau2 = (lo+hi)/2
    w = [1/(x+tau2) for x in v]
    m = sum(x*r for x,r in zip(y,w))/sum(w)
    score = sum(r*r*((x-m)**2+1/sum(w))-r for x,r in zip(y,w))
    if score > 0:
      lo = tau2
    else:
      hi = tau2
  return tau2, interval(exp(m), 1/sum(w))

for cases in (47,37):
  trial(cases)
  row = (32,278,cases,271)
  print("2022", mh([(23,274,18,268), row, (17,108,7,50), (74,361,59,346)]))
  print("2023", reml([(60,405,65,401), row, (74,361,59,349)]))
```
