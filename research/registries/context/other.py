from search import writer
from fetch import pages
q='AREA[OtherOutcomeMeasure]asthma AND NOT (AREA[ConditionSearch]asthma OR AREA[PrimaryOutcomeMeasure]asthma OR AREA[SecondaryOutcomeMeasure]asthma)'
out=writer('context/other','NCT status title outcome index results counts values estimate interval p papers URL')
import re
for s in pages('other','query.term',q):
  p=s['protocolSection']
  n=p['identificationModule']['nctId']
  refs=p.get('referencesModule',{}).get('references',[])
  titles=[x['measure'] for x in p['outcomesModule']['otherOutcomes'] if re.search('asthma',x['measure'],re.I)]
  items=[(i,o) for i,o in enumerate(s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1) if re.search('asthma',o['title'],re.I)]
  if not items:items=[('',{'title':x}) for x in titles or ['indexed synonym']]
  for i,o in items:
    counts=[x['value'] for d in o.get('denoms',[]) for x in d.get('counts',[])]
    vals=[x.get('value','') for cl in o.get('classes',[]) for c in cl['categories'] for x in c.get('measurements',[])]
    for a in o.get('analyses') or [{}]:
      out.writerow([n,p['statusModule']['overallStatus'],p['identificationModule']['briefTitle'],o['title'],i,s['hasResults'],'|'.join(counts),'|'.join(vals),a.get('paramValue'),(a.get('ciLowerLimit','')+'|'+a.get('ciUpperLimit','')).strip('|'),a.get('pValue'),','.join(r['pmid'] for r in refs if r.get('pmid') and r['type']!='BACKGROUND'),'https://clinicaltrials.gov/study/'+n])
