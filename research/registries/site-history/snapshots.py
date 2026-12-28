"""Pair the exact NCT trial in WHO ICTRP with the dated ClinicalTrials.gov record."""
from documents import base, cohort
import csv
import datetime as dt
import html
import json
import re
import time
import subprocess

def clean(text):
  return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', text)).split())

def lookup(n, url):
  dest = base / f'{n}-who'
  if not dest.exists():
    time.sleep(3)
    raw = subprocess.check_output(['curl','-fsSL','--max-time','60',url])
    dest.write_bytes(raw)
  s = dest.read_text(errors='replace')
  def fields(key):
    matches = re.findall(r'<span id="DataList\d+_ctl\d+_'+key+r'Label"[^>]*>(.*?)</span>',s,re.S)
    return [clean(m) for m in matches]
  if fields('TrialID') != [n]:
    raise ValueError('no exact TrialID')
  outcomes = re.findall(r'<span id="DataList12_ctl\d+_Outcome_NameLabel"[^>]*>(.*?)</span>',s,re.S)
  return dict(id=n, refreshed=fields('Last_updated')[0],target=fields('Target_size')[0],
              status=fields('Recruitment_status')[0],primary=' | '.join(clean(o) for o in outcomes))

def main():
  direct = {r['id']:r for r in csv.DictReader(open('../international/who/inventory.csv'))}
  with open('snapshots.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['NCT','WHO_record','WHO_refresh','WHO_status','WHO_target','CT_enrollment','CT_minus_WHO','CT_results_posted','CT_last_update','WHO_primary','WHO_URL','CT_URL'])
    for n in sorted(cohort()):
      j=json.loads((base/f'{n}.json').read_bytes())['protocolSection']
      url='https://trialsearch.who.int/Trial2.aspx?TrialID='+n
      source='asthma export'
      r=direct.get(n)
      if not r:
        source='exact ID lookup'
        try:
          r=lookup(n,url)
        except Exception as e:
          source=str(e)
          r={k:'' for k in ['refreshed','status','target','primary']}
      print(n,source,r['target'],r['refreshed'],flush=True)
      s=j['statusModule']
      count=j['designModule']['enrollmentInfo']['count']
      delta=count-int(r['target']) if r['target'].isdigit() else ''
      date=dt.datetime.strptime(r['refreshed'],'%d %B %Y').date().isoformat() if r['refreshed'] else ''
      w.writerow([n,source,date,r['status'],r['target'],count,delta,s['resultsFirstPostDateStruct']['date'],s['lastUpdatePostDateStruct']['date'],r['primary'],url,'https://clinicaltrials.gov/api/v2/studies/'+n])
      out.flush()

if __name__=='__main__':
  main()
