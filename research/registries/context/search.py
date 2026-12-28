from pathlib import Path
import os,sys,re,urllib.parse,csv
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,os.getcwd())
from fetch import base,request,supplement
from outcomes import writer
def records():
  q='asthma AND NOT AREA[ConditionSearch]asthma'
  params={'query.term':q,'countTotal':'true','pageSize':500,'fields':'NCTId,BriefTitle,OverallStatus,StudyType,Condition,BriefSummary,DetailedDescription,EligibilityCriteria,PrimaryOutcomeMeasure,PrimaryOutcomeDescription,SecondaryOutcomeMeasure,SecondaryOutcomeDescription,OutcomeMeasuresModule,ReferenceType,ReferencePMID'}
  for i in range(100):
    url=base+'studies?'+urllib.parse.urlencode(params)
    r=request('wide'+str(i),url)
    if i==0:total=r['totalCount']
    yield from r['studies']
    if not r.get('nextPageToken'):break
    params['pageToken']=r['nextPageToken']
  print(total)
def run():
  other=set(n for n,l,s in supplement())
  seen=set()
  output=writer('context/screen','NCT status title condition location locator outcome_module pmid URL')
  for s in records():
    p=s['protocolSection']
    n=p['identificationModule']['nctId']
    assert n not in seen
    seen.add(n)
    loc='other indexed context'
    source=''
    if n in other:loc='already in supplement'
    else:
      fields=[('results title',str(i),m['title']) for i,m in enumerate(s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1)]
      fields+=[('outcome description',k+str(i),m.get('description','')) for k,measures in p.get('outcomesModule',{}).items() for i,m in enumerate(measures,1)]
      fields+=[('summary',k,v) for k,v in p.get('descriptionModule',{}).items()]+[('eligibility','eligibilityCriteria',p.get('eligibilityModule',{}).get('eligibilityCriteria',''))]
      for label,idx,t in fields:
        if re.search(r'\basthma',t,re.I):loc=label;source=idx;break
    refs=p.get('referencesModule',{}).get('references',[])
    output.writerow([n,p['statusModule']['overallStatus'],p['identificationModule']['briefTitle'],'|'.join(p.get('conditionsModule',{}).get('conditions',[])),loc,source,'outcomeMeasuresModule' in s.get('resultsSection',{}),','.join(r['pmid'] for r in refs if r.get('pmid') and r.get('type')!='BACKGROUND'),'https://clinicaltrials.gov/study/'+n])
  print(len(seen),len(seen&other))
if __name__=='__main__':run()
