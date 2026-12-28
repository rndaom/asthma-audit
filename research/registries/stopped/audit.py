"""Read cached ClinicalTrials.gov v2 condition pages from ../fetch.py."""
import csv,json
from pathlib import Path
from collections import Counter
from decimal import Decimal

reasons = list(csv.DictReader(open('reasons.csv')))
old = {r['nct']:r for r in reasons}
wanted = {27,38,47,65,140,144,163,179,187,207,214,238,276,290,330,384,396,401,402,416,429,436}
selected = {}
current = {}
blank = []
n = 0
for path in sorted(Path('../scratch').glob('condition[0-9]*')):
  page = json.loads(path.read_bytes())
  if 'totalCount' in page: total = page['totalCount']
  for study in page['studies']:
    n += 1
    protocol = study['protocolSection']
    nid = protocol['identificationModule']['nctId']
    status = protocol['statusModule']
    if status['overallStatus'] in ('TERMINATED','SUSPENDED','WITHDRAWN'):
      row = old[nid]
      assert row['status'] == status['overallStatus']
      assert row['reason_as_reported'] == status.get('whyStopped','')
      current[nid] = study.get('hasResults',False)
      if not row['reason_as_reported']:
        limitation=study.get('resultsSection',{}).get('moreInfoModule',{}).get('limitationsAndCaveats',{}).get('description','')
        blank.append([nid,int(current[nid]),row['source'],limitation])
      if int(row['data_row']) in wanted:
        selected[int(row['data_row'])] = study
    if nid == 'NCT00634036': selected[0] = study
assert n==total and current.keys()==old.keys() and set(selected)==wanted|{0}
with open('blank-reasons.csv','w',newline='') as f:
  w=csv.writer(f)
  w.writerow(['nct','has_results','registry','limitations_and_caveats'])
  w.writerows(blank)
print('condition records, stopped records, with results',n,len(current),sum(current.values()))
print(Counter((r['status'],current[r['nct']]) for r in reasons))
print(Counter((r['primary_code'],current[r['nct']]) for r in reasons if current[r['nct']]))
print('priority, with results', len(wanted),sum(selected[i]['hasResults'] for i in wanted))

def joined(items, key):
  return '|'.join(str(item.get(key,'')) for item in items)

with open('priority.csv','w',newline='') as out:
  w=csv.writer(out)
  w.writerow(['data_row','nct','code','enrollment','results','registry','first_flow_period_groups','started','completed','serious_affected','other_affected','frequency_threshold_pct','outcome','timeframe','primary_groups','analyzed_first_denominator','first_category_values','dispersion_type','spread','lower','upper'])
  for i,d in sorted(selected.items()):
    p=d['protocolSection']
    nid=p['identificationModule']['nctId']
    profile=[i or '',nid,old[nid]['primary_code'] if i else 'linked_GLITZ',p['designModule']['enrollmentInfo']['count'],int(d['hasResults']),'https://clinicaltrials.gov/study/'+nid]
    if not d['hasResults']:
      w.writerow(profile+['']*6+[p['outcomesModule']['primaryOutcomes'][0]['measure'],p['outcomesModule']['primaryOutcomes'][0]['timeFrame']]+['']*7)
      continue
    r=d['resultsSection']
    f=r['participantFlowModule']
    a=r['adverseEventsModule']
    counts={m['type']:joined(m['achievements'],'numSubjects') for m in f['periods'][0]['milestones']}
    profile.extend([joined(f['groups'],'title'),counts['STARTED'],counts['COMPLETED'],joined(a['eventGroups'],'seriousNumAffected'),joined(a['eventGroups'],'otherNumAffected'),a['frequencyThreshold']])
    for m in r['outcomeMeasuresModule']['outcomeMeasures']:
      if m['type']!='PRIMARY': continue
      vals=m['classes'][0]['categories'][0]['measurements'] if m.get('classes') else []
      w.writerow(profile+[m['title'],m['timeFrame'],joined(m['groups'],'title'),joined(m['denoms'][0]['counts'],'value'),joined(vals,'value'),m.get('dispersionType',''),joined(vals,'spread'),joined(vals,'lowerLimit'),joined(vals,'upperLimit')])

for row in csv.DictReader(open('priority.csv')):
  if row['nct']=='NCT04643158' and row['outcome'].startswith('Part 2'):
    low,high,placebo=map(Decimal,row['first_category_values'].split('|'))
    print('APATURA differences mL',1000*(low-placebo),1000*(high-placebo))
  if row['nct']=='NCT01912872':
    print('MEXIC completed',sum(map(int,row['completed'].split('|'))))
  if row['nct']=='NCT03199976':
    print('wheezing discontinuation percentages',[round(100*(1-int(c)/int(s)),1) for c,s in zip(row['completed'].split('|'),row['started'].split('|'))])
# jRCT2031240072 and jRCT2031250129, Participant flow and Adverse events
print('EXHALE-2 randomized / treated / completed',355+354+358,354+354+358,203+211+209)
print('EXHALE-2 serious TEAE % / fatal TEAE % (pooled active, placebo)',[(round(100*events/treated,2),round(100*fatal/treated,2)) for events,fatal,treated in [(32,4,712),(20,1,354)]])
print('EXHALE-5 TEAE %, serious TEAE %, completed %',[round(100*v/509,1) for v in (163,12,61)])

with open('supplement.csv','w',newline='') as f:
  w=csv.writer(f)
  w.writerow(['nct','status','primary_code','results','registry','reason'])
  codes={'NCT06017427':'sufficient_or_complete_claim','NCT04535817':'pandemic','NCT00962299':'enrollment','NCT06083077':'enrollment','NCT05545072':'funding','NCT06024564':'program_or_business','NCT02282176':'empty','NCT04408664':'enrollment','NCT02902055':'pandemic'}
  for d in json.loads(Path('../scratch/supplement0').read_bytes())['studies']:
    p=d['protocolSection']
    nid=p['identificationModule']['nctId']
    s=p['statusModule']
    if s['overallStatus'] in ('TERMINATED','WITHDRAWN','SUSPENDED'):
      w.writerow([nid,s['overallStatus'],codes.pop(nid),int(d['hasResults']),'https://clinicaltrials.gov/study/'+nid,s.get('whyStopped','')])
  assert not codes
