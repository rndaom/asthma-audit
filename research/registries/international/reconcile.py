import csv,sys,re,collections,urllib.parse
from datetime import datetime
sys.path.insert(0,'..')
from fetch import request,base
from outcomes import writer
def read(f):
  return list(csv.DictReader(open(f+'.csv')))
main={r['NCT']:r for r in read('../inventory')}
who=read('who/inventory')
outside={r['NCTs']:r for r in who if r['link_type']=='outside'}
ids=','.join(sorted(outside))
url=base+'studies?'+urllib.parse.urlencode({'filter.ids':ids,'pageSize':100})
studies={s['protocolSection']['identificationModule']['nctId']:s for s in request('outside',url)['studies']}
out=writer('outside','WHO_record NCT WHO_field WHO_refresh US_update US_status US_has_results asthma_stem_location title conditions URL')
for n,r in sorted(outside.items()):
  s=studies[n]
  p=s['protocolSection']
  st=p['statusModule']
  m=p['identificationModule']
  scope='no stem in selected fields'
  for k in ['identificationModule','referencesModule','eligibilityModule','descriptionModule','armsInterventionsModule','outcomesModule','conditionsModule']:
    if re.search(r'asthma',str(p.get(k,'')),re.I):scope=k
  out.writerow([r['id'],n,r['scope'],r['refreshed'],st['lastUpdatePostDateStruct']['date'],st['overallStatus'],s['hasResults'],scope,m['briefTitle'],'|'.join(p.get('conditionsModule',{}).get('conditions',[])),'https://clinicaltrials.gov/study/'+n])
assert len(studies)==len(outside)==32
aliases={r['identifier']:r['canonical'] for r in read('../aliases') if r['canonical']}
a={r['ID']:r for r in read('who/availability')}
assert len(a)==4923
for r in who:
  if r['id'] not in a:continue
  n=aliases.get(r['id'],r['id'])
  assert a[r['id']]['NCT']==n
  assert a[r['id']]['CTgov_results']==main[n]['has_results']
  if main[n]['has_results']=='True' and r['results_flag']!='Yes':
    later=main[n]['results_first_posted']>datetime.strptime(r['refreshed'],'%d %B %Y').date().isoformat()
    assert later==('later' in a[r['id']]['disposition'])
print('verified',collections.Counter(r['disposition'] for r in a.values()))
