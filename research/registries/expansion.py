from fetch import request, studies, base
import hashlib, urllib.parse, csv, re
from outcomes import writer

def expand():
  known={n for n,l,s in studies()}
  rows=list(csv.DictReader(open('../../data/nct-links.csv')))
  ids=sorted(set(r['nct'] for r in rows)-known)
  old={}
  from pathlib import Path
  if Path('external-ids.csv').exists():
    old={r['NCT']:list(r.values()) for r in csv.DictReader(open('external-ids.csv'))}
  ids=[n for n in ids if n not in old]
  out=writer('external-ids','NCT title conditions classification URL')
  out.writerows(old.values())
  print(len(rows),len(ids))
  for i in range(0,len(ids),100):
    batch=','.join(ids[i:i+100])
    name='exp'+hashlib.sha256(batch.encode()).hexdigest()[:16]
    url=base+'studies?'+urllib.parse.urlencode({'filter.ids':batch,'fields':'NCTId,BriefTitle,OfficialTitle,Condition,PrimaryOutcomeMeasure,SecondaryOutcomeMeasure','pageSize':100})
    r=request(name,url)
    found={s['protocolSection']['identificationModule']['nctId']:s['protocolSection'] for s in r['studies']}
    for n in ids[i:i+100]:
      p=found.get(n,{})
      title=p.get('identificationModule',{}).get('briefTitle','')
      cond=' | '.join(p.get('conditionsModule',{}).get('conditions',[]))
      flag='ID not returned'
      if p:
        flag='no asthma stem in selected fields'
        for k in ['outcomesModule','identificationModule','conditionsModule']:
          if re.search('asthma',str(p.get(k,'')),re.I):flag=k
      out.writerow([n,title,cond,flag,'https://clinicaltrials.gov/study/'+n])
    print(i,len(found),flush=True)

if __name__=='__main__': expand()
