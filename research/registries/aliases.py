from fetch import studies,supplement,request,base
from outcomes import writer
import csv,itertools,urllib.request,urllib.error,time,json
from pathlib import Path

def check():
  rows={}
  for n,l,s in itertools.chain(studies(),supplement()):
    for alias in s['protocolSection']['identificationModule'].get('nctIdAliases',[]):
      rows[alias]=(n,'listed alias')
  for r in csv.DictReader(open('external-ids.csv')):
    if r['classification']!='ID not returned':continue
    n=r['NCT']
    if n in rows:continue
    url=base+'studies/'+n
    path=Path('scratch')/n
    if not path.exists():
      time.sleep(1.6)
      try:
        path.write_bytes(urllib.request.urlopen(url,timeout=40).read())
      except urllib.error.HTTPError as e:
        if e.code!=404:raise
        path.write_text('{}')
    d=json.loads(path.read_bytes())
    rows[n]=(d['protocolSection']['identificationModule']['nctId'],'resolved individually') if d else ('','HTTP 404')
  out=writer('aliases','identifier canonical status URL')
  for alias,(n,state) in sorted(rows.items()):
    out.writerow([alias,n,state,base+'studies/'+alias])

if __name__=='__main__':check()
