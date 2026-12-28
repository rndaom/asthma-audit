import json, re, csv
from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations

def records():
  for name in [f'condition{i}' for i in range(6)]+['supplement0']:
    for s in json.loads(Path('../scratch/'+name).read_bytes())['studies']:
      yield s['protocolSection']['identificationModule']['nctId'],s

def norm(x):
  return re.sub(r'[^a-z0-9]','',x.lower())

def features(s):
  p=s['protocolSection']
  m=p['identificationModule']
  status=p['statusModule']
  enroll=p.get('designModule',{}).get('enrollmentInfo',{})
  flow=s.get('resultsSection',{}).get('participantFlowModule',{}).get('periods',[])
  return dict(brief=m.get('briefTitle',''),official=m.get('officialTitle',''),
              sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name'],
              orgId=m.get('orgStudyIdInfo',{}).get('id',''),
              start=status.get('startDateStruct',{}).get('date','')[:7],
              end=status.get('completionDateStruct',{}).get('date','')[:7],
              n=enroll.get('count'),kind=enroll.get('type'),status=status['overallStatus'],
              summary=p.get('descriptionModule',{}).get('briefSummary',''),
              pmids=[r['pmid'] for r in p.get('referencesModule',{}).get('references',[]) if r.get('pmid') and r['type']!='BACKGROUND'],
              other=[r.get('id','') for r in m.get('secondaryIdInfos',[])],
              flow=[tuple(x.get('numSubjects','') for x in ms.get('achievements',[])) for ms in flow[0]['milestones']] if flow else [])

def partition(info):
  keys=defaultdict(set)
  for n,x in info.items():
    for f in ['brief','official','summary']:
      k=norm(x[f])
      if len(k)>=35: keys[(f,k)].add(n)
      if len(k)>=75: keys[(f+'75',k[:75])].add(n)
    for id in [x['orgId'],*x['other']]:
      if len(norm(id))>=6: keys['protocol',norm(id)].add(n)
    if x['n'] and x['kind']=='ACTUAL' and x['start'] and x['end']:
      keys['dates',x['start'],x['end'],x['n']].add(n)
    if len(x['flow'])>=2 and len(x['flow'][0])>=2 and any(v for v in x['flow'][0]):
      keys['flow',tuple(x['flow'])].add(n)
    for id in x['pmids']: keys['article',id].add(n)
  pairs=defaultdict(set)
  for (k,*_),ids in keys.items():
    for ab in combinations(sorted(ids),2): pairs[ab].add(k)
  return pairs

# Each code identifies the record containing the pointer, not necessarily the parent.
def crosslinks(n,s):
  p=s['protocolSection']
  seen={n}
  for k in ('descriptionModule','eligibilityModule','identificationModule','armsInterventionsModule','outcomesModule'):
    for target in re.findall(r'NCT\d{8}',json.dumps(p.get(k)),re.I):
      target=target.upper()
      if target in seen: continue
      seen.add(target)
      kind='extension, ancillary analysis or overlap possible'
      if target in p['identificationModule'].get('nctIdAliases',[]): kind='alias'
      elif n[3:] in '00776984 05274750 04609878 00772538 04609904 01172808 01172821 05281523 05755906 05202262 04494529 03778554 03646357'.split(): kind='pooled analysis reported or planned'
      elif n[3:] in '06069310 04790617 03486756 01086527 05040997 03587675 05476484 02256397 04230369 05441059 04790604 06935084 04791267 05043116 02197702'.split(): kind='prior trial or background only'
      elif n=='NCT01430403': kind='prior enrollment exclusion'
      elif n[3:] in '00920621 07011394 03280537 03280550'.split(): kind='replication or parallel cohorts'
      elif n=='NCT00000577': kind='network reference'
      yield target,k,kind

def main():
  info={}
  refs=[]
  for n,s in records():
    info[n]=features(s)
    refs.extend((n,*r) for r in crosslinks(n,s))
  pairs=partition(info)
  with open('pointers.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['from','to','first_module','relation_screen','target_in_search','registry'])
    for a,b,k,kind in sorted(refs): w.writerow([a,b,k,kind,b in info,'https://clinicaltrials.gov/study/'+a])
  with open('checked.csv') as f:
    checked={(r['A'],r['B']):r['assessment'] for r in csv.DictReader(f)}
  with open('pairs.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['A','B','matches','screen','shared_PMIDs','shared_ID_keys','A_protocol','B_protocol','A_n','B_n','A_kind','B_kind','A_start','B_start','A_end','B_end','registry_A','registry_B'])
    for (a,b),v in sorted(pairs.items()):
      x,y=info[a],info[b]
      shared=set(x['pmids'])&set(y['pmids'])
      common={norm(t) for t in [x['orgId'],*x['other']]}&{norm(t) for t in [y['orgId'],*y['other']]}
      status='partial description or identifiers only, unresolved'
      if v=={'article'}: status='shared citation alone, overlap unknown'
      elif v=={'flow'}: status='flow alone, insufficient'
      elif v&{'official','brief','summary'}: status='template or common study possible, unresolved'
      w.writerow([a,b,'|'.join(sorted(v)),checked.get((a,b),status),'|'.join(sorted(shared)),'|'.join(sorted(common)),*[row[k] for k in ('orgId','n','kind','start','end') for row in [x,y]],'https://clinicaltrials.gov/study/'+a,'https://clinicaltrials.gov/study/'+b])
  print(len(info),len(pairs),len(checked),len(refs),Counter(x[3] for x in refs))
  print('extra links',set(checked)-set(pairs))

if __name__=='__main__':
  main()
