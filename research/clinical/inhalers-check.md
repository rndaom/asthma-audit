# Pediatric inhaler comparison and the precision of reported effects

Checked 28 December 2026. [Guan et al., PMID 31852314](https://doi.org/10.1177/0300060519889442) compare fluticasone propionate plus formoterol (FP/FORM) with fluticasone propionate plus salmeterol (FP/SAL). All arithmetic below uses FP/FORM minus FP/SAL. The review's conclusions favor FP/SAL on predose lung volume, symptoms and sleep, and FP/FORM on peak flow. The underlying results do not establish these comparative advantages. The numerical problems differ by outcome.

## Predose lung volume

[Review Figure 3a](https://pmc.ncbi.nlm.nih.gov/articles/PMC7607222/#fig3-0300060519889442) reports a pooled difference in change in forced expiratory volume in one second (FEV1) of −0.03 L with Z = 15.85. Both endpoints of its 95% interval print as −0.03 L. The actual inputs give −0.0300 L (−0.0337 to −0.0263) under the plot's standard deviation (SD) labels.

| Trial | Review means and SD fields in litres, FP/FORM vs FP/SAL | Published uncertainty |
|---|---|---|
| [Emeryk 2016, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5933684/#table2-1753465816646320) | 0.182 ± 0.028 vs 0.212 ± 0.027 | Adjusted arm means with 95% intervals 0.127–0.236 and 0.160–0.265. Widths divided by 3.92 give approximate standard errors (SEs) 0.0278 and 0.0268. |
| [Płoszczuk 2018, Figure 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC5985608/#fig5-1753466618777924) | 0.13 ± 0.02 vs 0.16 ± 0.02 | Adjusted arm means with intervals 0.09–0.17 and 0.12–0.20. Each implies an approximate SE of 0.0204. The [EU results register](https://www.clinicaltrialsregister.eu/ctr-search/trial/2010-024635-16/results) explicitly identifies these as 95% intervals. |

The inputs match rounded SEs, and the review's Z statistic requires dividing their squared values by the arm sizes again. For example, treating 0.028 as an SD for 106 participants makes its contribution to the arm SE about 0.00272 L. That is about one tenth of the uncertainty implied by the source interval. The calculation establishes how the printed inputs behave. The original extraction file would be needed to establish how they were chosen.

The review also uses 106 and 105 for Emeryk, whereas Table 2 uses 102 and 99 per protocol. For Płoszczuk the review uses 167 and 168, while the EU register gives 166 and 165 for the predose arm estimates. The studies estimate different time summaries. Emeryk measured change at day 84, whereas Płoszczuk used a repeated-measures analysis over 12 weeks.

### Two ways to check the result

1. Keeping the review's rounded means and treating its SD entries as independent arm SEs gives **−0.0300 L (−0.0748 to 0.0148), p ≈ 0.190**. This explains the earlier recalculation. Adjusted means can be correlated within trials, so the independent-arm calculation is diagnostic.
2. Using each trial's reported adjusted treatment contrast avoids guessing the covariance between adjusted arm means. Emeryk gives −0.031 L (−0.093 to 0.031) with a **95.35%** interval according to the Table 2 footnote, Results and [FLT3502 clinical study synopsis, PDF page 4](https://www.clinicaltrialsregister.eu/ctr-search/rest/download/result/attachment/2006-005928-16/1/14058#page=4). Płoszczuk gives **−0.02 L (−0.06 to 0.02)** in the predose analysis. The 0.00 L (−0.04 to 0.04) contrast refers to the **two-hour postdose** analysis. Approximate fixed-effect pooling from the predose intervals yields **−0.0233 L (−0.0568 to 0.0102), p ≈ 0.172**.

The adjusted analyses tested noninferiority using a −0.1 L margin. Their noninferiority p-values cannot be interpreted as evidence of superiority. The pooled p-values here test a zero difference, using a normal approximation and rounded published intervals. Even using −0.03 L for Płoszczuk from subtraction of rounded arm means while retaining its contrast interval width gives p ≈ 0.076. Different rounding, trial populations and visit definitions preclude a unique corrected estimate. Neither primary contrast supports the extraordinary precision displayed in the review.

## Symptom and sleep scores

[Review Figure 5b–c](https://pmc.ncbi.nlm.nih.gov/articles/PMC7607222/#fig5-0300060519889442) gives Emeryk 99.6% of symptom weight and 99.7% of sleep weight. Both its means and its uncertainty fields require attention.

| Outcome | [Emeryk Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5933684/#table3-1753465816646320), adjusted mean level ± SE over treatment | Review entries for Emeryk, labeled mean and SD | [Płoszczuk Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC5985608/#table3-1753466618777924), change from baseline ± SD |
|---|---|---|---|
| Symptoms | 0.11 ± 0.03 vs 0.14 ± 0.03 | −0.11 ± 0.03 vs −0.14 ± 0.03 | −0.69 ± 0.564 vs −0.67 ± 0.608 |
| Sleep disturbance | 0.04 ± 0.02 vs 0.10 ± 0.02 | −0.04 ± 0.02 vs −0.10 ± 0.02 | −0.52 ± 0.458 vs −0.60 ± 0.512 |

Emeryk explicitly labels the uncertainty as SE. Its footnote defines the scores as adjusted levels during treatment. Lower scores mean fewer symptoms or disturbances. The review negates both arm values, reversing the direction of each comparison. A change from baseline requires baseline information. Negation alone cannot supply it. The review preserves the sign of Płoszczuk's changes and interprets the pooled result as favoring FP/SAL, so a uniform reversal of the scale cannot explain these entries.

Emeryk reports contrasts of −0.03 for symptoms (p = 0.440) and −0.06 for sleep (p = 0.064). Its [trial synopsis, PDF page 5](https://www.clinicaltrialsregister.eu/ctr-search/rest/download/result/attachment/2006-005928-16/1/14058#page=5) also describes higher sleep disturbance on FP/SAL. Płoszczuk reports 164 change observations per group, versus 167 and 168 in the review. Its FP/FORM sleep change is −0.52, versus −0.53 in the review.

The printed entries reproduce Z = 7.23 and 21.83. Repairing the SE fields alone leaves the direction and endpoint mismatch in place. In particular, the [earlier sleep sensitivity result](pediatric-reviews/phase2_recalculated_effects.csv) of p ≈ 0.010 still uses the negated Emeryk levels. **No corrected pooled sleep or symptom effect is established here.** Comparable summaries at the same time point or compatible adjusted changes would be needed.

## Peak flow and other outcomes

- [Figure 3c](https://pmc.ncbi.nlm.nih.gov/articles/PMC7607222/#fig3-0300060519889442) gives a peak expiratory flow rate difference of 1.62 L/min (0.20 to 3.04), p ≈ 0.026. [Płoszczuk Figure 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC5985608/#fig7-1753466618777924) shows 43.59 (36.35–50.83) and 41.33 (34.05–48.61). If interpreted as 95% intervals, their half-widths divided by 1.96 imply SEs of 3.69 and **3.71**. The review lists 3.69 and **3.34** as SDs. The latter does not match either converted width. Replacing only the Płoszczuk uncertainty with independent arm SEs derived from those intervals gives approximately 0.82 L/min (−0.41 to 2.06), p ≈ 0.192. Treating all four printed fields as SEs yields 1.72 (−6.03 to 9.48), p ≈ 0.663. Neither calculation is definitive. [Emeryk Figure 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC5933684/#fig6-1753465816646320) plots levels at several visits and does not establish the precise change-score uncertainties 4.43 and 4.78. The Płoszczuk comparison was post hoc. The relevant model contrasts and extraction records are needed.
- Figure 3b's two-hour FEV1 inputs show the same scale problem. Using Emeryk's −0.017 (−0.089 to 0.055) and [Płoszczuk's 0.00 (−0.04 to 0.04)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5985608/#fig3-1753466618777924) gives an approximate −0.0040 L (−0.0390 to 0.0310), p ≈ 0.822. Both this and the plot's p = 0.34 are inconclusive.
- Figure 5a uses 0.037 and 0.036 as Emeryk forced vital capacity SDs, close to SEs from Table 3's arm intervals. [Płoszczuk Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5985608/#table2-1753466618777924) gives genuine SDs of 0.2417 and 0.2544, with 146 and 153 observations. The review uses 167 and 168. This endpoint was already inconclusive.

## Reproduction

The following Python 3 code reports the mean difference, 95% limits, Z statistic, two-sided p-value and first study's weight. For two independent trials the DerSimonian–Laird between-study variance simplifies to half the squared difference minus half the sum of variances, bounded below by zero. Only the peak-flow checks use that method. Treatment contrast SEs are approximations from the interval widths.

```python
from math import sqrt, erfc
from statistics import NormalDist

def pool(label, a, b, va, vb, random_effects=False):
  tau = max(0, ((a-b)**2-va-vb)/2) if random_effects else 0
  x, y = 1/(va+tau), 1/(vb+tau)
  md = (a*x+b*y)/(x+y)
  se = 1/sqrt(x+y)
  z = md/se
  print(label, md, md-1.96*se, md+1.96*se, z, erfc(abs(z)/sqrt(2)), x/(x+y))

def arm(s, t, n, m):
  return s*s/n + t*t/m

def first(s, t):
  return arm(s, t, 106, 105)

def second(s, t):
  return arm(s, t, 167, 168)

pool("3a as plotted", -.03, -.03, first(.028,.027), second(.02,.02))
pool("3a SE interpretation", -.03, -.03, .028**2+.027**2, 2*.02**2)
v = (.062/NormalDist().inv_cdf(.97675))**2
pool("3a adjusted", -.031, -.02, v, (.04/1.96)**2)
pool("3a rounding check", -.031, -.03, v, (.04/1.96)**2)
pool("3b adjusted", -.017, 0, (.072/1.96)**2, (.04/1.96)**2)
pool("5b as plotted", .03, -.02, first(.03,.03), second(.56,.61))
pool("5c as plotted", .06, .07, first(.02,.02), second(.46,.51))
pool("3c as plotted", .8, 2.26, first(4.43,4.78), second(3.69,3.34), True)
pool("3c second trial interval check", .8, 2.26, first(4.43,4.78),
     (7.24**2+7.28**2)/1.96**2, True)
pool("3c all SE interpretation", .8, 2.26, 4.43**2+4.78**2, 3.69**2+3.34**2, True)
```

No linked correction appeared in the Europe PMC records for the [review](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:31852314&resultType=core&format=json), [Emeryk](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1177/1753465816646320&resultType=core&format=json) or [Płoszczuk](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1177/1753466618777924&resultType=core&format=json) at the check date. A targeted search found no correction addressing these inputs. This check covers selected efficacy endpoints. It makes no determination about intent, equivalence, adverse events or individual treatment choice.
