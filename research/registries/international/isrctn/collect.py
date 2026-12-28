import json,urllib.parse as p,urllib.request as u,time,csv,re
from pathlib import Path
cache=Path('scratch')
cache.mkdir(exist_ok=True)

def get(url,name):
  path=cache/name
  if not path.exists():
    for pause in (3,15,45):
      try:
        time.sleep(pause)
        with u.urlopen(url,timeout=60) as resp:
          data=resp.read()
        if not data:raise ValueError('empty')
        path.write_bytes(data)
        break
      except Exception as e:
        print(name,e,flush=True)
    else:raise RuntimeError(name)
  return path.read_bytes()

def registry():
  cursor='*'
  records={}
  for i in range(50):
    q={'filter':'prefix:10.1186,type:dataset','rows':1000,'select':'DOI,title,created,issued,relation','cursor':cursor}
    url='https://api.crossref.org/works?'+p.urlencode(q)
    r=json.loads(get(url,'crossref'+str(i)))['message']
    for item in r['items']:
      records[item['DOI']]=item
    print(i,len(records),r['total-results'],flush=True)
    if len(r['items'])<1000:break
    cursor=r['next-cursor']
  assert len(records)==r['total-results']
  return {k.split('/')[1].upper():v for k,v in records.items() if re.fullmatch('10.1186/isrctn[0-9]{8}',k)}

if __name__=='__main__':
  r=registry()
  print(len(r),sum('asthma' in str(x['title']).lower() for x in r.values()))
