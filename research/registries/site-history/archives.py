"""Query exact study IDs in public static extracts. Store source rows only under scratch."""
import csv
import json
import subprocess
import time
from urllib.parse import urlencode
from documents import base,cohort

sets = [
  ('pankajrajdeo/Clinical_Trials','NCT Number','default'),
  ('louisbrulenaudet/clinical-trials','nct_id','default'),
  ('Zipters/aact_ctgov_studies_raw','nct_id','default'),
  ('DenCT/clinical-trials-600k-aug-2026','nct_id','default'),
]
revisions = {
  'pankajrajdeo':'ca7d3b571dcbff8dd6200803ec26b763a5d0035a',
  'louisbrulenaudet':'67359a8b9906e52190457a4be6bc9bce903d7e23',
  'Zipters':'3295e7e6d27c2ac85655f7a3267dbf5695cc21ea',
  'DenCT':'3944a22c93e83f8ef15ad09fa94d426751cb1e40'
}

def get(url,dest):
  if not dest.exists():
    time.sleep(1.7)
    data=subprocess.check_output(['curl','-fsSL','--max-time','100','--max-filesize','5200000',url])
    json.loads(data)
    dest.write_bytes(data)
  return json.loads(dest.read_bytes())

def lookup(repo,key,config,ns):
  name=repo.split('/')[0]
  meta=get('https://huggingface.co/api/datasets/'+repo,base/('meta'+name))
  assert meta['sha']==revisions[name], 'Archive changed, see the cited snapshot revision'
  where=' OR '.join(f'''"{key}"='{n}' '''.strip() for n in ns)
  url='https://datasets-server.huggingface.co/filter?'+urlencode(dict(dataset=repo,config=config,split='train',where=where,length=32))
  res=get(url,base/('filtered'+name+str(len(ns))))
  data=[x['row'] for x in res['rows']]
  assert len(data)==res['num_rows_total'] and not res['partial']
  print(name,meta['lastModified'],len(data),flush=True)
  assert set(r[key] for r in data).issubset(ns)
  return meta,data

def summarize(repo,row):
  if repo.startswith('pankaj'):
    return [row['Last Update Posted'],row['Study Status'],number(row['Enrollment']),'',row['Results First Posted'],' '.join((row['Primary Outcome Measures'] or '').split())]
  if repo.startswith('louis'):
    return [row['last_update_post_date_struct']['date'],row['overall_status'],number(row['enrollment_count']),'','',titles(row['outcomes']['primary'])]
  if repo.startswith('Zipters'):
    return ['',row['overall_status'],number(row['enrollment']),row['enrollment_type'],row['results_first_posted_date'],'']
  if repo.startswith('DenCT'):
    return [row['last_update_post_date']['date'],row['overall_status'],number(row['enrollment_count']),row['enrollment_type'],'',titles(row['outcomes']['primary'])]

def titles(measures):
  return ' | '.join(t['measure'] for t in (measures or []))
def frames(row):
  if 'outcomes' not in row:
    return ''
  return ' | '.join((t.get('timeFrame') or t.get('time_frame') or '') for t in row['outcomes']['primary'])

def number(value):
  if value is None:
    return ''
  assert int(value)==float(value)
  return int(value)
def main():
  ns=sorted(cohort())
  rows=[]
  for repo,key,config in sets:
    m,data=lookup(repo,key,config,ns)
    assert len(data)==len(ns) and len({row[key] for row in data})==len(ns)
    for row in data:
      rows.append([row[key],repo,m['lastModified'][:10],(row.get('fetched_at') or '')[:10],*summarize(repo,row),frames(row),'https://huggingface.co/datasets/'+repo+'/tree/'+m['sha']])
  with open('archives.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT archive archive_modified record_retrieved_by_archive last_update_posted status enrollment basis results_first_posted primary_measures primary_timeframes archive_URL'.split())
    w.writerows(sorted(rows,key=lambda r:(r[0],r[2])))
if __name__=='__main__':
  main()
