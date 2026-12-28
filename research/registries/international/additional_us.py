import csv, re, urllib.parse, hashlib, collections
import sys
sys.path.insert(0,'..')
from fetch import request,base
from outcomes import writer
main={r['NCT'] for r in csv.DictReader(open('../inventory.csv'))}
links=collections.defaultdict(set)
for r in csv.DictReader(open('registry-index.csv')):
  for n in r['candidate_NCT'].split('|'):
    if n and n not in main:links[n].add(r['identifier'])
print(len(links))
out=writer('additional-us','NCT international_ID status enrollment title conditions asthma_location results outcome_rows asthma_outcomes papers URL')
for i in range(0,len(links),60):
  batch=sorted(links)[i:i+60]
  ids=','.join(batch)
  data=request('other-'+hashlib.sha256(ids.encode()).hexdigest()[:16],base+'studies?'+urllib.parse.urlencode({'filter.ids':ids,'pageSize':100}))
  assert len(batch)==len(data['studies'])
  for s in data['studies']:
    p=s['protocolSection']
    n=p['identificationModule']['nctId']
    assert n in batch
    loc='no literal match'
    for key in ['referencesModule','eligibilityModule','descriptionModule','armsInterventionsModule','outcomesModule','conditionsModule']:
      if re.search(r'\basthma',str(p.get(key,'')),re.I):loc=key
    o=s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])
    titles=[str(j) for j,m in enumerate(o,1) if re.search(r'\basthma',m['title'],re.I)]
    refs=[r['pmid'] for r in p.get('referencesModule',{}).get('references',[]) if r.get('pmid') and r['type']!='BACKGROUND']
    out.writerow([n,'|'.join(sorted(links[n])),p['statusModule']['overallStatus'],p['designModule'].get('enrollmentInfo',{}).get('count'),p['identificationModule']['briefTitle'],' | '.join(p.get('conditionsModule',{}).get('conditions',[])),loc,s['hasResults'],len(o),'|'.join(titles),'|'.join(refs),'https://clinicaltrials.gov/study/'+n])
