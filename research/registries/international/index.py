import csv,re,collections
from pathlib import Path
def rows(name):
  with open(name+'.csv',encoding='utf-8-sig') as f:yield from csv.DictReader(f)
def write(name,fields):
  out=csv.writer(open(name+'.csv','w'),lineterminator='\n')
  out.writerow(fields.split())
  return out

def code(x):
  if x.startswith('EUCTR'):x=x[5:19]
  return re.sub('^(JPRN-|CTIS)','',x).upper()

def run():
  master={r['NCT']:r for r in rows('../inventory')}
  who={r['id']:r for r in rows('who/inventory')}
  titles=collections.defaultdict(set)
  studies=collections.defaultdict(set)
  files=collections.defaultdict(set)
  keys=collections.defaultdict(set)
  for n,r in who.items():
    if r['register']=='ClinicalTrials.gov':continue
    k=code(n)
    keys[k].add(n)
    titles[k].add(r['id'])
    studies[k].update(re.findall('NCT[0-9]{8}',r['NCTs']))
  for f,cols in [('anzctr/inventory','NCT'),('china/registrations','direct_NCT candidate_NCT_by_title'),('ctis/inventory','NCT'),('ctri/registry','US_candidate'),('drks/dispositions','NCT'),('euctr/reconciled','US_candidate separate_external_CT_ids'),('iran/inventory','NCT_candidate'),('isrctn/inventory','CTgov'),('isrctn/bridge','CT_candidates'),('japan/umin','NCT_in_inventory'),('japan/jprn','CT_candidate'),('netherlands/inventory','NCT')]:
    for i,row in enumerate(rows(f),1):
      local=next(iter(row.values()))
      k=code(local)
      assert k
      files[k].add(f+'.csv#'+str(i))
      titles[k].add(local)
      for col in cols.split():
        studies[k].update(re.findall('NCT[0-9]{8}',row[col]))
  for i,r in enumerate(rows('japan/portal'),1):
    if r['asthma_condition']=='True':
      k=code(r['ID'])
      titles[k].add(r['ID'])
      files[k].add('japan/portal.csv#'+str(i))
  for i,r in enumerate(rows('euctr/secondary-ids'),1):
    if r['disposition']=='outside keyword results':
      k=code(r['identifier'])
      titles[k].add(r['identifier'])
      files[k].add('euctr/secondary-ids.csv#'+str(i))
      studies[k].add(r['nct'])
  for i,r in enumerate(rows('isrctn/ct-review'),1):
    k=code(r['ISRCTN'])
    files[k].add('isrctn/ct-review.csv#'+str(i))
    if r['status']=='reject':studies[k].discard(r['NCT'])
    else:studies[k].add(r['NCT'])
  for i,r in enumerate(rows('ctri/crosswalk'),1):
    if r['selected_NCT']:
      k=code(r['CTRI'])
      studies[k]=set(re.findall('NCT[0-9]{8}',r['selected_NCT']))
      files[k].add('ctri/crosswalk.csv#'+str(i))
  target=write('registry-index','identifier source_IDs WHO_representatives focused_rows candidate_NCT within_US_inventory US_posted search_status')
  count=collections.Counter()
  for k in sorted(titles):
    ncts=studies[k]
    within=ncts&master.keys()
    posted={n for n in within if master[n]['has_results']=='True'}
    state='multiple US candidates' if len(ncts)>1 else 'US inventory candidate' if within else 'outside US inventory candidate' if ncts else 'no indexed US candidate'
    count[state]+=1
    target.writerow([k]+['|'.join(sorted(seq)) for seq in (titles[k],keys[k],files[k],ncts,within,posted)]+[state])
  print(len(titles),count,'WHO keys',len([k for k in keys if keys[k]]),'beyond WHO',sum(not keys[k] for k in titles))
  print('US IDs',len(set.union(*studies.values())),len(set.union(*studies.values())&master.keys()))
  assert len(who)==9763
  for p in sorted(Path('.').rglob('*.csv')):
    if 'scratch' in p.parts:continue
    with open(p,newline='',encoding='utf-8-sig') as f:
      data=csv.reader(f)
      cols=len(next(data))
      for i,r in enumerate(data,1):
        assert len(r)==cols,(p,i,len(r),cols)
if __name__=='__main__':run()
