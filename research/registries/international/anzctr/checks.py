from audit import *
import math

# Document numbers are the public trial detail keys, not ACTRN suffixes.
checks=[
 ('369311','31112386','Outcome measures first paragraph','Inequality differs','Exacerbations 0.195 vs 0.400, RR 0.49 [0.33,0.72]. Attachment p>0.001, paper p<0.001. Approximate log test supports paper.'),
 ('370122','31451207','Outcome measures first paragraph','Aligned','Annual severe rates 0.119 vs 0.172, RR 0.69 [0.48,1.00], p=.049. Rounding at upper bound is plausible.'),
 ('380466','41033330','3.1 Primary outcome','Aligned','45/177.2 vs 80/178.2 participant-years. Crude ratio 0.566. Cluster-adjusted RR 0.55 [0.35,0.86], p=.012 agrees.'),
 ('377508','35115339','3 outcome 1','Aligned','180 min FEV1 model difference −0.12 L [−0.25,0.02], p=.088. Enrollment 39, paired count 37.'),
 ('378394','35851045','3 primary analysis','Aligned','Stopped early at 49 of 50. FEV1 at 2 min −0.097 L [−0.147,−0.047], p=.07 against −0.06 margin. Do not compare p to a zero null.'),
 ('379950','40074003','1 Flow and 3 outcomes 1–4','Flow and population differ','118 invited minus 75 declined gives 43, flow reports 42 consented minus 14 excluded yet 29 enrolled. Willing 24/42 vs 24/26. Acceptability 24/26 agrees.'),
 ('378687','37169400','3 Table 2','Aligned','Clinical decisions changed 54/54 vs 34/52, 100% vs 65.4%, p<.001. A mixed pediatric respiratory cohort.'),
 ('380595','34386594','3 symptom scores','Aligned, indirect','All 10 completed. Overall symptom score Friedman p=.625. IBS outcome does not establish asthma efficacy.'),
 ('380906','','Primary outcomes 1–2','Aggregate only','Primary outcome 1 medians 29, 96, 2 and 102, 235, 21 per microlitre across three groups, both p<.001. No independent ID match.'),
 ('383873','','3 outcome measures','Descriptive only','COPD quality of life at six months reported improved, 203+201=404. Narrative lacks numerical between-group effect.'),
 ('385916','','1 participant flow and 3–4','Descriptive only','174 enrolled, 172 approved, 167 treated, 136 retained at 12 months. Three nasal endpoints described as improved, no estimates in summary.'),
 ('386817','42386477','Table 1 and footnote','Parent registry subset','184 at 24 months, 10 without longitudinal data, 35/174=20.1% sustained remission. Embedded parent dataset explains difference from 80 in registration.'),
 ('375741','40545234','1 and 3 Table 1','Different timepoints','411 starters minus 7 deaths, 92 stopped and 77 unknown gives 235 retained. Mean ACQ5 change −2.3 at 24 months. Paper assesses 12-month remission, cannot validate paired change.'),
 ('377005','30876470','1 and 3','Incidental','Soccer sleep study, 12 assessed minus 3 declines = 9. Health condition field includes asthma among contraindications. Exclude from asthma effects.'),
 ('381479','','3 primary outcome and plain summary','Unresolved population','Registry final 106 vs text 105. Completion 47/67 and 20/38 gives 67/105=63.8%. COVID interruption.'),
 ('384571','41520676','3 outcome image and 4 harms','Aligned','26-week FeNO reduction 18.50% [2.72,31.73], p=.024. Adverse events 77/93 vs 69/88, RR 1.06.'),
 ('379950','40074003','3 outcome 1','Different definition','Registry 42/118 consented, article 29/118 enrolled. 35.6% and 24.6% measure distinct stages.'),
 ('83660','28687413','Primary outcome 1 and protocol v15 §12','Scope differs','Registry specifies non-eosinophilic asthma. 2014 protocol and publication use both strata, n=420. IRR .59 [.47,.74].'),
 ('374673','','Study results conference abstract Methods and Results','Recovered comparative result','PP n=80, adjusted six-month ACQ5 difference −.16 [−.62,.29]. Upper .29 below .35. As-treated and ITT sensitivity populations unresolved.'),
 ('82208','23768574','Primary outcome 1 and NCT00346398 outcome 1','Status differs','Target 200 recruiting vs completed 51 enrolled. 22/25 and 19/25 sensitized. One sibling excluded. No PubMed abstract.'),
 ('382889','43015331','Primary outcome 1 and NCT05064631','Protocol only','Twelve-month wheeze episodes align. 172 vs 173 and active vs completed. Different locations or cutoffs possible.'),
 ('373506','30867201','Primary outcomes 1–2 and NCT03667651','Different accrual fields','Eczema and food allergy at 12 months. Target 760 agrees, AU final 425 differs from US estimate, not two final samples.'),
 ('82145','','Intervention and NCT00640016 arm descriptions','Probable counterpart','10 mg/kg arm label agrees with AU and US participant flow, US protocol description says 5. Target 228 vs 14 actual. No proof of wrong treatment.'),
 ('81753','20861293','Final sample and plain language summary','Count contradiction','40 target and final vs 43 completing in summary and abstract, 51 in study. Steroid dose primary comparison p=.931.'),
 ('363154','35777773','Abstract and Table 2','Secondary CI differs','Small for gestational age OR 1.06, CI 0.78–1.68 in abstract repeats preterm birth. Table 0.77–1.46 better supported by counts.'),
 ('367954','35802811','Primary outcome 1 and abstract Results','Unresolved secondary expression','Count contrast −173 [−337,−10] p=.032. Percentage −2.2 [−4.9,0.5] p=.049, interval type and test pairing unresolved.'),
 ('379324','41340863','Respiratory disease primary and abstract Findings','Aligned','478/1674 vs 511/1421 gives crude RR .794 vs reported .794. Broader chronic respiratory disease, not an asthma-only effect.'),
 ('366250','31482693','Registration UTN and abstract final line','Correctable ID','Printed 126150000985583 contains an extra zero. ACTRN12615000985583 and paper share U1111-1156-2795. Elastic recoil assessed in 18, final registration 23.'),
 ('81948','21708057','Intervention, status and abstract last line','Probable link','Drop leading zero of 012607000192482. Six-week asthma control endpoint matches, yet registry still not recruiting. Concomitant therapy descriptions differ.'),
]
reg=registry()
out=output('comparisons','ACTRN detail_key PMID locator disposition check registry publication')
for i,p,loc,status,note in checks:
  n=next(n for n,r in reg.items() if r['id']==i)
  out.writerow([n,i,p,loc,status,note,url(n),'https://pubmed.ncbi.nlm.nih.gov/'+p+'/' if p else ''])
assert set(i for i,*_ in checks[:16])=={r['id'] for r in reg.values() if any(x[0]=='Basic results' for x in r['sources'])}
print('Novel START',math.erfc(abs(math.log(.49)*3.92/math.log(.72/.33))/math.sqrt(2)))
v=93*509/(510*87)
print('SGA crude',v,[v*math.exp(sign*math.sqrt(sum(1/n for n in [93,510,87,509]))) for sign in [-1.96,1.96]])
print('CARE crude',(45/177.2)/(80/178.2))
