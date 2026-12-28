from pathlib import Path
import requests, time, json
cache=Path('scratch')
cache.mkdir(exist_ok=True)
base='https://euclinicaltrials.eu/ctis-public-api/'
session=requests.Session()

def get(name,url,data=None):
  f=cache/name
  if f.exists():return json.loads(f.read_bytes())
  old=Path('../../stopped/scratch')/name
  if old.exists() and name.startswith('20'): return json.loads(old.read_bytes())
  for pause in [1.5,15,60]:
    time.sleep(pause)
    try:
      r=session.post(url,json=data,timeout=40) if data else session.get(url,timeout=40)
      r.raise_for_status()
      obj=r.json()
      f.write_bytes(r.content)
      return obj
    except Exception as exc:
      print(name,exc,flush=True)
  raise RuntimeError(name)

def search(term):
  data=dict(pagination=dict(page=1,size=500),searchCriteria=dict(containAll=term))
  r=get(term+'.json',base+'search',data)
  rows=r['data']
  for page in range(2,r['pagination']['totalPages']+1):
    data['pagination']['page']=page
    rows+=get(term+str(page)+'.json',base+'search',data)['data']
  assert len(set(t['ctNumber'] for t in rows))==r['pagination']['totalRecords']
  return rows

def inventory():
  return {t['ctNumber']:t for term in ['asthma','asthmatic','asthmatics'] for t in search(term)}

def record(e):
  return get(e+'.json',base+'retrieve/'+e)
if __name__=='__main__':
  rows=inventory()
  print(len(rows),flush=True)
  for e,t in sorted(rows.items(),key=lambda p:(p[1].get('resultsFirstReceived')!='Yes', p[1]['ctStatus']!=8)):
    d=record(e)
    print(e,d['ctStatus'],list(d.get('results',{})),flush=True)
