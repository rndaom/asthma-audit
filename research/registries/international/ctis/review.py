from audit import *
import collections
reviews="""2023-509243-27-00|CompEx event time, uLTE4-high, 312 participants|Primary endpoint statistical analysis, one-sided log rank|HR 1.180 (90% CI 0.762–1.827), p=.697. US no posted table. This subgroup is narrower than total enrollment.
2023-505203-23-01|Adverse events|p11, US outcome 1|Any 147/210 and 301/419, serious 21 and 38. Counts match.
2024-510641-33-00|Severe exacerbations|pp8–9, US outcome 1|Rate ratios 0.773, 0.522, 0.752 match. Middle comparison p=.0075. Do not infer that all doses met a confirmatory criterion.
2023-504648-33-00|Oral steroid reduction|pp8–9, US outcome 1, PMID 42150582|OR 2.93, p=.003 aligns after rounding. See biologics review.
2023-505786-88-00|Pooled severe exacerbations|p15, US outcome 2 analysis 2, PMID 41692019|EU RR .855 combined comparator, US .896 single comparator. Same pooled trials as KALOS. Breach SB-43515 separately logged.
2022-502854-16-00|Loss of asthma control and safety|pp4–5, US primary and adverse event module|EU withholds efficacy, US reports 3/19 and 5/19. Threshold table totals agree with US but fail to cover stated arm cutoff. See report.
2023-505787-11-00|Pooled severe exacerbations|p15, US outcome 2 analysis 2, PMID 41692019|EU RR .855 combined comparator, US .896 single comparator. Counts once with LOGOS.
2022-502208-64-00|Annual asthma exacerbation rate|pp3, 17|Adjusted 0.614 vs 0.674, RR .911 (.676–1.229), p=.544. Early stop after separate COPD study failure, about 90% planned follow-up time. No US table.
2024-516483-29-00|Peak concentration|p13|Adolescent and adult geometric LS means 1951 and 1568, 25 per group. No US outcome table.
2023-510230-84-00|Exacerbations|p8, US outcome 1|Rate ratio 1.16 p=.079 matches. 1616 analyzed vs 1717 registered. Distinguish analysis population and enrollment.
2023-509001-76-00|Participants with adverse events|p10, US outcome 2|108/338 and 36/112 match. EU up to 459 days vs US week 13, EU treatment visit narrative also week 13. 459 days equals trial calendar span.
2023-504942-75-01|Last eight weeks combined rhinitis score|p7 D1|3.14 vs 4.49 gives −1.35 (−1.92 to −.78). 25.5% asthma at baseline. No isolated asthma estimate.
2024-513568-24-00|FEV1|pp7–10, US outcomes 1–2|EU primary trough over 24 weeks includes +.080 L (.036–.125), p=.0004. US primary AUC at week 24 +.173 L. Different measures.
2023-506937-30-00|Montelukast bioequivalence|p5|Cmax 101.82% (90% CI 89.84–115.39), AUC 105.95% (96.64–116.15). Healthy volunteers.
2023-504326-19-00|Lung availability|p12|First comparison ratio 107.13% (90% CI 99.14–115.77), within 80–125. Not clinical asthma benefit.
2022-501029-19-00|Asthma Control Test at six months|pp6–8|No analyzable efficacy data per summary despite 12+8 exposed. Early stop, US status unknown.
2024-513916-84-00|First severe exacerbation|Synopsis p32 Table 6, PMID 42733757 Findings|HR .9901 (.5116–1.9160), p=.9764 aligns with .99 (.51–1.92), p=.98. 19/44 vs 17/42 had events.
2023-510291-32-00|Biomarker comparison|p6|Ratio .435 (95% CI .167–1.134), one-sided p=.043, n=30. Directional test explains apparent threshold conflict. No US table.
2023-503333-22-00|Relative FEV1 change equivalence|pp15–16|Safety and PP adjusted differences −1.143 (−2.769 to .483) and −1.120 (−2.799 to .560) inside ±10% limits.
2023-509654-60-00|Treatment-emergent adverse events|p8 Safety Results|One serious event considered unrelated, no treatment-emergent events leading to discontinuation in active recipients. No US results table.
2024-517437-40-00|Respiratory symptoms|p10|7/12 completed. No significant change reported in wheeze or shortness of breath. Attrition restricts interpretation.
2023-506000-50-00|CompEx event time|p7|46/166 vs 47/171 events, adjusted HR 1.108 (90% CI .786–1.564), two-sided p=.623. Crude counts alone omit censoring.
2023-504014-30-00|Baseline consistency and revisions|Both versions pp14–16|24 total, 15 asthma. Age SD incompatible with arm SDs, IgE means do not pool with full denominators. Version 2 updates incomplete tests.
2024-515418-41-00|Composite respiratory morbidity|pp1–7, seriousBreaches SB-92974|Allocation suspended per notice. 54 vs 24, no aggregate primary contrast or claimed sensitivity check located.
2023-505198-34-00|Bioequivalence 250|p5|Peak ratios 1.0702 and 1.0384, both 90% intervals inside .8–1.25. Healthy volunteers. Sponsor code distinguishes separate US registration NCT04746040.
2023-504789-48-00|Bioequivalence 500|p5|Peak ratios .9289 (.7593–1.1365) and 1.1181 (.8933–1.3992) both outside acceptance by interval. Distinct strength from 250.
2024-519527-14-00|Pollen-season combined symptom and medication score|p3 sections 3–4|Randomization errors 41/117. As-treated means 1.13 vs 1.62, p=.0308. Randomized contrast not recovered.
2023-507987-38-00|Nasal polyp score|p7, US outcome 1|−.247, p=.1707 matches US analysis. Not a direct asthma endpoint.
2024-513653-75-00|EGPA remission day 168|p1 Result analysis stage|34/51 vs 33/49, adjusted OR .87 (.35–2.17) p=.77. Later joint remission is secondary. 100 randomized vs 102 registered.
2024-514809-67-00|Safety and lung function|p8, US outcome 1|No serious treatment-emergent events in active recipients per summary. Lung function narrative notes only 4 asthma controls. No pooled estimate reconstructed.
2023-509833-38-00|Birch pollen symptom score|pp15–16, PMID 43192588 Findings|553 randomized. 3.66−6.28=−2.62, p<.0001 aligns. 194 had asthma at screening. Scanned pages read with OCR and checked against abstract.
2024-515748-22-01|Myocardial infarction composite|p1 Results, PMID 32446298 protocol only|HR .85 in attached publication. Not an asthma trial effect. Do not use protocol as results.
2024-514602-31-00|Aspirin-exacerbated respiratory disease|Polish summary pp8–9|No significant ACT or ACQ-7 change reported in AERD. Secondary clinical outcomes, US table absent.
2023-510248-19-00|EGPA remission and steroid use|Errata pp2–4 and 9–10, US outcomes 1,10, PMID 38393328|Corrected remission 40/70 each. 100% steroid reduction upper CI 30.71 vs 30.17 percent, see report."""
if __name__=='__main__':
  indexed={r['CTIS']:r for r in csv.DictReader(open('inventory.csv'))}
  urls=defaultdict(list)
  for d in csv.DictReader(open('documents.csv')):urls[d['CTIS']].append(d['document'])
  out=writer('review','CTIS NCT endpoint locator assessment registry document_urls')
  checked=set()
  for line in reviews.splitlines():
    e,ep,loc,assessment=line.split('|')
    assert e in urls and e not in checked
    checked.add(e)
    out.writerow([e,indexed[e]['NCT'],ep,loc,assessment,indexed[e]['NCT_URL'],' | '.join(urls[e])])
  assert checked==set(urls)
  print(len(checked))
