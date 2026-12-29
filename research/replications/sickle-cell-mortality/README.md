# Smoking, current asthma and mortality in young adults with sickle cell disease

[Knight-Madden et al., *Lung* 191, 95–100 (2013)](https://link.springer.com/article/10.1007/s00408-012-9435-3) report 11 deaths among 75 participants with sickle cell disease over 683 person-years. **The adjusted smoking interval requires at least 28 deaths** if it represents a full smoker versus nonsmoker contrast with an ordinary unweighted Cox fit and a conventional 95% log-Wald interval. The adjusted current-asthma interval clears this necessary check.

## Which estimates?

[PubMed](https://pubmed.ncbi.nlm.nih.gov/23149803/) and the publisher abstract agree on both adjusted estimates. The [indexed article text](https://www.academia.edu/75336257/Mortality_Asthma_Smoking_and_Acute_Chest_Syndrome_in_Young_Adults_with_Sickle_Cell_Disease) interleaves two columns. Table 2 values below come from that transcription and await visual verification.

| Source | Contrast | Hazard ratio (95% CI) | P |
|---|---|---|---|
| Abstract and Results p. 97 | Smoking, adjusted for baseline lung function | 2.7 (1.3–5.5) | 0.006 |
| Abstract and Results p. 97 | Current asthma, adjusted for baseline lung function | 11.2 (2.5–50.6) | 0.002 |
| Table 2 p. 98 | Smokers, unadjusted | 5.47 (1.59–18.82) | 0.0071 |
| Table 2 p. 98, first footnote | Current asthma versus past or never, unadjusted | 5.72 (1.5–21.4) | 0.01 |

Page 97 describes Cox analysis from first assessment to death and restricts these comparisons to sickle cell disease. Even counting the single control death gives only 12 events. Table 2 lists smokers among 4 of 11 deaths and 4 of 64 survivors. Current asthma accounts for 3 deaths and 3 survivors. The questionnaire covered asthma diagnosis, recent wheeze, medication and current or past cigarette or marijuana use (p. 96). The authors compare smokers with nonsmokers (p. 97) and report that product and quantity were undetermined (p. 99). This supports binary smoking status, although the adjusted coding is unspecified.

## Precision check

For a binary indicator, each Cox risk-set term contributes information `p(1−p) ≤ 1/4`, where `p` is the risk-weighted proportion exposed. Estimating other coefficients cannot increase the information available for this coefficient. With untied events or Breslow or Efron handling of ties, `d` deaths give `4I ≤ d`, where `I = 1/SE(log HR)²` uses inverse-information errors.

- With 11 deaths the minimum SE is 0.6030. Allowing nearest rounding, limits 1.25 and 5.55 give a maximum SE of `log(5.55/1.25)/(2 × 1.959964) = 0.3803`. Thus `d ≥ (2/SE)² ≥ 27.66`. Log symmetry also requires `SE ≤ log(5.55/2.65)/1.959964`, raising the minimum to 29 deaths.
- Even at HR 2.75 the two-sided normal Wald P cannot fall below 0.0934. The unadjusted smoking interval and both asthma intervals clear the 11-death width check.

**A smaller difference concerns unadjusted asthma.** Results p. 97 gives P = 0.04 for HR 5.7, while Table 2 gives 0.01. Different tests could explain the difference. For a fixed binary exposure at an interior maximum, the score equation gives `Σp = m`, the number of exposed deaths. Concavity then gives `Σp(1−p) ≤ m(d−m)/d`. With 3 current-asthma and 8 other deaths, the minimum SE is `√(1/3 + 1/8) = 0.6770`. Even HR 5.715 requires a log-Wald upper limit of at least 21.54, just above the rounding range for 21.4. This small gap depends on the transcription and disappears as a diagnostic for asymmetric profile intervals.

A per-step estimate on a wider scale, weighting, sandwich errors, penalization, another interval or test, or a transcription problem could change the interpretation. Missing observations alone cannot add deaths. The calculations cannot identify a corrected estimate or establish the actual risks.

## Citation check

The [PubMed cited-by query](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/elink.fcgi?dbfrom=pubmed&db=pubmed&id=23149803&linkname=pubmed_pubmed_citedin) returned [26 records](citations.csv) on 29 December 2026 Eastern time. Checks covered 16 PMC XML articles and five additional articles with accessible passages. Five were limited to references or metadata. PubMed linked no correction to the source paper. Indexing and access limits leave other uses and notices possible.

- [Tewari et al., ref. 79](https://haematologica.org/article/view/7485) repeat the smoking HR 2.7 and both limits. [The tobacco exposure review, §3.3.6, ref. 58](https://pmc.ncbi.nlm.nih.gov/articles/PMC5129341/) gives a 5.5-fold hazard, consistent with the unadjusted estimate.
- [The asthma management review, ref. 18](https://pmc.ncbi.nlm.nih.gov/articles/PMC3842053/) repeats the asthma HR 11.2. [The wheezing review, ref. 11](https://pmc.ncbi.nlm.nih.gov/articles/PMC4167421/) repeats that HR and both limits. These are secondary reports of the cohort.

Run `python3 -B research/replications/sickle-cell-mortality/check.py` from the repository root to reproduce the bounds without network access.
