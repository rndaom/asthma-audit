"""Select CTIS public result summaries and statements for the same NCT records."""
import json
import csv
import time
import subprocess
import requests
from pathlib import Path
from documents import base, cohort

ctis = Path('../international/ctis')
def download(url, uuid):
  path=base/(uuid+'.pdf')
  txt=path.with_suffix('.txt')
  if txt.exists():
    return txt
  if not path.exists():
    time.sleep(1.75)
    def fetch(endpoint):
      r=requests.get(endpoint,timeout=45)
      r.raise_for_status()
      assert len(r.content)<5500000
      return r.content
    raw=fetch(url)
    if not raw.startswith(b'%PDF'):
      raw=fetch(json.loads(raw)['url'])
    assert raw.startswith(b'%PDF')
    path.write_bytes(raw)
  subprocess.run(['pdftotext','-layout',str(path),str(txt)],check=True)
  return txt

def main():
  ns=cohort()
  rows=[]
  for r in csv.DictReader(open(ctis/'inventory.csv')):
    n=r['NCT']
    if n not in ns:
      continue
    eu=r['CTIS']
    record=ctis/'scratch'/(eu+'.json')
    if not record.exists():
      record=base/(eu+'.json')
      if not record.exists():
        time.sleep(2)
        resp=requests.get('https://euclinicaltrials.eu/ctis-public-api/retrieve/'+eu,timeout=50)
        resp.raise_for_status()
        record.write_bytes(resp.content)
    d=json.loads(record.read_bytes())
    for x in d['documents']:
      title=x['title']
      typ=x.get('documentTypeLabel','')
      uid=x['uuid']
      url='https://euclinicaltrials.eu/ctis-public-api/documents/'+eu+'/'+uid+'/download'
      if typ.startswith('Summary of results'):
        path=ctis/'scratch'/(uid+'.txt')
        if not path.exists():
          path=download(url,uid)
        check='public result summary'
      elif typ.startswith('Clinical study report') and ('statement' in title.lower() or 'erratum' in title.lower()):
        try:
          path=download(url,uid)
        except (requests.RequestException, ValueError, AssertionError) as err:
          rows.append([n,eu,title,type(err).__name__,'',url])
          print(n,type(err).__name__,flush=True)
          continue
        check='statement or erratum'
      elif typ.startswith('Clinical study report') and 'Study Report_Redacted' in title:
        rows.append([n,eu,title,'aggregate report via TrialWatch, see depemokimab/README.md','',url])
        continue
      else:
        continue
      pages=len(path.read_text().rstrip().split('\f'))
      print(n,pages,uid,flush=True)
      rows.append([n,eu,title,check,pages,url])
  with open('ctis.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT CTIS title type pages URL'.split())
    w.writerows(sorted(rows))

if __name__=='__main__':
  main()
