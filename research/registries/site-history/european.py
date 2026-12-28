"""Index national protocol fields and the public EU result version and amendment log."""
import csv
from pathlib import Path
import re
import subprocess
import time
from documents import base, cohort
from snapshots import clean

repo = Path('../international/euctr')
root = 'https://www.clinicaltrialsregister.eu/ctr-search/trial/'

def pairs():
  ns = cohort()
  for f in ('trials.csv','secondary-ids.csv'):
    for r in csv.DictReader(open(repo/f)):
      if r['nct'] not in ns:
        continue
      path = r.get('protocol_url',r['protocol'])
      if not path:
        continue
      eu,country = path[len(root):].split('/')
      if r['nct']=='NCT05755906':
        country='CZ'
      yield r['nct'],eu,country

def load(eu, kind):
  f=base/f'{eu}-{kind}'
  older=repo/'scratch'/(eu+('' if kind=='results' else kind))
  if not f.exists() and older.exists() and b'<html' in older.read_bytes()[:5000]:
    f=older
  if not f.exists():
    time.sleep(2)
    try:
      raw=subprocess.check_output(['curl','-fSsL','--max-time','55',root+eu+'/'+kind])
      if eu.encode() not in raw:
        raise ValueError('missing ID')
      f.write_bytes(raw)
    except (subprocess.SubprocessError, ValueError) as e:
      print(e, flush=True)
      return ''
  return f.read_text(errors='replace')

def protocol(s,code):
  row = re.search(r'<td class="first">'+re.escape(code)+r'</td>.*?<td class="third">(.*?)</td>',s,re.S)
  return clean(row[1]) if row else ''

def value(s,key):
  match=re.search(r'<td class="labelColumn">(?:<div>)?\s*'+re.escape(key)+r'\s*(?:</div>)?</td>\s*<td class="valueColumn">(.*?)</td>',s,re.S|re.I)
  return clean(match[1]) if match else ''

def amendments(s):
  return [(clean(d),clean(t)) for d,t in re.findall(r'<td class="moreInformationDateColumn"><div>(.*?)</div></td>\s*<td class="moreInformationColumn"><div>(.*?)</div>',s,re.S)]

def main():
  with open('eu-history.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT EudraCT country sponsor_protocol US_ID_in_protocol planned_global result_version first_published last_published worldwide_total amendment_dates protocol_URL result_URL'.split())
    for n,eu,country in sorted(pairs()):
      p=load(eu,country)
      r=load(eu,'results') if n not in ('NCT04718389','NCT05243680') else ''
      parts=[n,eu,country,protocol(p,'A.4.1'),protocol(p,'A.5.2'),protocol(p,'F.4.2.2'),value(r,'Results version number'),value(r,'First version publication date'),value(r,'This version publication date'),value(r,'Worldwide total number of subjects'),' | '.join(d for d,t in amendments(r))]
      print(*parts,flush=True)
      w.writerow(parts+[root+eu+'/'+country,root+eu+'/results' if r else ''])
      f.flush()
      if value(r,'Other versions'):
        print(value(r,'Other versions'),flush=True)

if __name__=='__main__':
  main()
