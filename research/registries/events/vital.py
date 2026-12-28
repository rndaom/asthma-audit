"""Compare four randomized margins to their two disjoint cells per margin."""
import csv
import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
parent = root / 'scratch' / 'parent'
if not parent.exists():
  parent.parent.mkdir(exist_ok=True)
  with urllib.request.urlopen('https://clinicaltrials.gov/api/v2/studies/NCT01169259', timeout=45) as r:
    data = json.load(r)
  parent.write_text(json.dumps(data))

def rows(study):
  r = study['resultsSection']
  a = r['adverseEventsModule']
  groups = a['eventGroups']
  assert [g['id'] for g in groups] == [f'EG00{x}' for x in range(8)]
  for k in ('deaths','serious','other'):
    for suffix in ('NumAtRisk','NumAffected'):
      yield k+suffix, [g[k+suffix] for g in groups]
  for k in ('seriousEvents','otherEvents'):
    for event in a[k]:
      for field in ('numAffected','numAtRisk'):
        stats = {s['groupId']:s[field] for s in event['stats']}
        yield k+'.'+event['term']+'.'+field,[stats[g['id']] for g in groups]

for path in (root.parent/'scratch').glob('condition[0-9]*'):
  matches = [s for s in json.loads(path.read_bytes())['studies'] if s['protocolSection']['identificationModule']['nctId']=='NCT01728571']
  if matches:
    lung, = matches
    break
else:
  raise ValueError('Run fetch.py in registries first')
outcomes = lung['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
with (root/'vital.csv').open('w',newline='') as f:
  out = csv.writer(f)
  out.writerow('study,field,margin,cell1,cell2,reported,part1,part2,delta'.split(','))
  for s in [lung,json.loads(parent.read_bytes())]:
    nid = s['protocolSection']['identificationModule']['nctId']
    for key,a in rows(s):
      for i,j,k in [(0,4,5),(1,6,7),(2,4,6),(3,5,7)]:
        out.writerow([nid,key,f'EG00{i}',f'EG00{j}',f'EG00{k}',a[i],a[j],a[k],a[i]-a[j]-a[k]])
  for i,o in enumerate(outcomes,1):
    a = [int(g['value']) for g in o['denoms'][0]['counts']]
    out.writerow(['NCT01728571','outcome '+str(i)+' participants','OG000+OG001','OG002','OG003',sum(a[:2]),a[2],a[3],sum(a[:2])-sum(a[2:])])
for n in (1673,1573):
  print(n/12927-1659/12944, (n/12927)/(1659/12944))
