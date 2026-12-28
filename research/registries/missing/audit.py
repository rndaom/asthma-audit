"""Review 28 December 2026 registry primary measures without a plain-number value."""
from pathlib import Path
import csv
import json
from collections import Counter

here = Path(__file__).resolve().parent
root = here.parent

# Dispositions apply to flagged primary outcomes only, not every endpoint in a record.
groups = {
  'comma grouped number': '05036733 01446705',
  'median unreached': '00776984 00772538 00861926 00152464',
  'below detection': '02487394',
  'qualitative': '03265665',
  'file loss': '00581048 01651195',
  'unavailable after staff departure': '01951378 00461812 00162773 01691079',
  'privacy': '00642616 04195958',
  'not posted despite completion': '00384813',
  'screening only': '03045887',
  'no eligible logs reported': '04868500',
  'unsuccessful measurement': '01597375',
  'reported uncollected': '00779870 00180661 00676572 00129701 00662298 04684836',
  'early stop or inadequate enrollment': '01397201 02902809 01218009 00160563 01396278 02966184 00442351 00815347 04981717 02336425 00852124 01016847 02605824 02658877 01577628 02499887 05331170 00124709 00819637 02937168 01397162 00503009',
}
decision = {'NCT'+n:k for k,ns in groups.items() for n in ns.split()}
pooled = '22938706 Abstract Results. Two records share one analysis. Placebo 149/454 and tiotropium 122/453. Registry HR 0.790 p=0.0343 agrees with 0.79 p=0.03.'
checks = {
  '00384813':'22353006 Abstract. Technique assessed but no checklist scores there. Both groups improved morbidity with no differential effect reported. Exact 4 and 10 month contrasts unresolved.',
  '00124709':'27273433 Table 2. Terminated early. By study end 65/533 vs 49/532. Age 6 unavailable. PMID 26598458 abstract covers food allergy.',
  '00779870':'21799075 Figures on Nrf2 and antioxidant responses relate to outcome 3. Mass and combined between-group proliferation, migration and release outcome not recovered.',
  '00180661':'18492738 Abstract Results. Cytokine comparison reported in 20 severe and 19 nonsevere asthma participants. Possible overlap with registry outcome 2. Distinct outcome 3 unclear.',
  '00676572':'19840967 Abstract Results. Related inhibition comparison maps more directly to secondary outcome 2 than activity endpoint 1.',
  '00129701':'17448649 Abstract. Observational 500 vs registry 104. No defensible substitution for cost.',
  '02902809':'29536781 Abstract describes clinical programme. No quantitative replacement for these unreported summaries.',
  '03045887':'30940692 Abstract. Pharmacology endpoints do not provide the missing post-screening FVC measures.',
  '01651195':'27048835 Abstract. No significant overall reduction. Registry p threshold cannot be attributed to a specific comparison.',
  '00581048':'22435735 Figures 1 and 2. Graph only for lost measures. No exact paired data.',
  '00776984':pooled, '00772538':pooled,
  '00861926':'24321801 Abstract Findings. 852 minus 753 and 849 minus 697 censored reproduce 99 vs 152 affected. Paper HR 0.64.',
  '04868500':'39479373 Appendix Table A.3 item 9 aggregates 43 responses across two sites and time. Outcome 6 log access differs from completion.',
  '04684836':'42594240 Medicare analysis Table 7. Related quarterly outcomes 1,2,3,5 available. Different windows or definitions. No replacement.',
}
local = {
  '00152464':'Analysis 1 reports HR 1.002 (0.750 to 1.338), p=.991. Lower limits not medians.',
  '00160563':'See predecessor NCT00152464. Failing to show benefit there does not estimate this extension.',
  '00442351':'Zero analyzed. Slow enrollment given at study level only.',
  '00503009':'Zero analyzed. Lack of data stated at study level without details.',
  '02605824':'Stop reason and primary population cite bronchospasm. See stopped review.',
  '02487394':'Both measurement comments cite detection limit. Spread fields of zero do not imply zero concentrations.',
  '01951378':'No matching outcome report located by ID or investigator and intervention.',
  '01691079':'No matching outcome report located by ID and investigator.',
  '00162773':'No matching outcome report located by ID and investigator.',
  '00461812':'No matching outcome report located by ID and investigator.',
}

def inspect():
  with (root/'outcomes.csv').open() as src:
    selected = {(r['NCT'],int(r['index'])) for r in csv.DictReader(src) if r['type']=='PRIMARY' and r['numeric']=='0'}
  assert set(n for n,i in selected) == set(decision)
  with (here/'primary-review.csv').open('w',newline='') as dst:
    out=csv.writer(dst,lineterminator='\n')
    out.writerow('nct index status enrollment measure timeframe reporting disposition note article api'.split())
    for page in range(6):
      for s in json.loads((root/'scratch'/f'condition{page}').read_bytes())['studies']:
        p=s['protocolSection']
        n=p['identificationModule']['nctId']
        if n not in decision:
          continue
        for i,m in enumerate(s['resultsSection']['outcomeMeasuresModule']['outcomeMeasures'],1):
          if (n,i) not in selected:
            continue
          selected.remove((n,i))
          key=n[3:]
          note=local.get(key,'No endpoint replacement established here.')
          url=''
          if key in checks:
            pmid,note=checks[key].split(' ',1)
            url=f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/'
          if decision[n]=='comma grouped number':
            vals=[int(v['value'].replace(',','')) for c in m['classes'] for k in c['categories'] for v in k['measurements']]
            note='In group order: '+', '.join(map(str,vals))+' '+m['unitOfMeasure']
          out.writerow([n,i,p['statusModule']['overallStatus'],p['designModule']['enrollmentInfo']['count'],m['title'],m.get('timeFrame'),m['reportingStatus'],decision[n],note,url,'https://clinicaltrials.gov/api/v2/studies/'+n])
    assert not selected
  with (here/'primary-review.csv').open() as src:
    rows=list(csv.DictReader(src))
  print(len(rows),len(decision),Counter(r['disposition'] for r in rows))
  for status in ('COMPLETED','TERMINATED'):
    rs=[r for r in rows if r['status']==status]
    print(status,len(rs),len(set(r['nct'] for r in rs)))
  print('Publication checks',len(set(r['article'] for r in rows if r['article'])),len(set(r['nct'] for r in rows if r['article'])))
  print('SAM differences in percentage points and implied counts')
  for n,r,c in [(533,16.1,86),(532,13.2,73),(533,18.6,104),(532,16.4,93),(533,12.4,68),(532,10.5,59)]:
    print(n,r,c,round(100*c/n-r,3),[k for k in range(n+1) if round(100*k/n,1)==r])
  print('SAM asthma crude risk difference in percentage points',100*(65/533-49/532))

def supplement():
  with (root/'additional-outcomes.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['type']=='PRIMARY' and r['numeric']=='0']
  studies={s['protocolSection']['identificationModule']['nctId']:s for s in json.loads((root/'scratch/supplement0').read_bytes())['studies']}
  notes={
    'NCT00359801':('early closeout','Timing unavailable. Outcomes 1 and 7 persistent counts match paper abstract under both definitions.', '32478195'),
    'NCT01486758':('comma grouped number and time mismatch','Registry day 8 values match baseline in Results near Figure 3. See README for cross-check.', '25458910'),
    'NCT05545072':('early stop','Funding ended before scoring. No replacement established.', ''),
  }
  assert len(rows)==3 and {r['NCT'] for r in rows}==set(notes)
  with (here/'additional-review.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('nct index status enrollment measure timeframe reporting disposition note article api'.split())
    for r in rows:
      n=r['NCT']
      p=studies[n]['protocolSection']
      m=studies[n]['resultsSection']['outcomeMeasuresModule']['outcomeMeasures'][int(r['index'])-1]
      status,note,pmid=notes[n]
      out.writerow([n,r['index'],p['statusModule']['overallStatus'],p['designModule']['enrollmentInfo']['count'],m['title'],m.get('timeFrame'),m['reportingStatus'],status,note,f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/' if pmid else '', 'https://clinicaltrials.gov/api/v2/studies/'+n])
      if n=='NCT01486758':
        registry=[int(x[k].replace(',','')) for x in m['classes'][0]['categories'][0]['measurements'] for k in ['value','lowerLimit','upperLimit']]
        baseline=[12795,6265,17763,14676,7931,19270]
        day8=[5050,3343,7459,6971,4115,10389]
        print('Matched serum entries at baseline and day 8', [sum(x==y for x,y in zip(registry,t)) for t in (baseline,day8)])

if __name__=='__main__':
  inspect()
  supplement()
