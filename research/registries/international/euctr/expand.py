from screen import *
import urllib.parse,urllib.request,time
def find(ids):
  q=' OR '.join('"'+x+'"' for x in ids)
  args={'query.term':q,'fields':'NCTId,SecondaryId,OrgStudyId,BriefTitle,Condition,OverallStatus,HasResults','countTotal':'true','pageSize':500}
  return 'https://clinicaltrials.gov/api/v2/studies?'+urllib.parse.urlencode(args)
def run():
  ids=sorted(r['eudract'] for r in read('trials') if r['link_basis']!='EudraCT')
  out=writer('expanded-links','eudract nct nct_title conditions cohort US_results status URL')
  inv={r['NCT']:r['cohort'] for r in read('../../inventory')}
  for i in range(0,len(ids),45):
    url=find(ids[i:i+45])
    f=cache/f'ct{i}'
    if not f.exists():
      time.sleep(2)
      with urllib.request.urlopen(url,timeout=45) as r:raw=r.read()
      json.loads(raw)
      f.write_bytes(raw)
    data=json.loads(f.read_bytes())
    assert data['totalCount']==len(data['studies'])
    print(i,data['totalCount'],flush=True)
    for s in data['studies']:
      p=s['protocolSection']
      m=p['identificationModule']
      for e in set(re.findall(r'\b20\d\d-\d{6}-\d\d\b',str(m)))&set(ids[i:i+45]):
        n=m['nctId']
        out.writerow([e,n,m['briefTitle'],'|'.join(p.get('conditionsModule',{}).get('conditions',[])),inv.get(n,'outside'),s.get('hasResults'),p['statusModule']['overallStatus'],'https://clinicaltrials.gov/study/'+n])
if __name__=='__main__':run()
