"""Join site reviews, dated registry extracts, document dates and safety denominators."""
from collections import defaultdict
from pathlib import Path
import csv
import json
from documents import base, cohort

def read(stem):
  with open(stem+'.csv',newline='') as f:
    data=list(csv.DictReader(f))
  assert all(None not in r and None not in r.values() for r in data),stem
  return data

def by_nct(stem):
  rows=read(stem)
  mapping={r['NCT']:r for r in rows}
  assert len(rows)==len(mapping)
  return mapping

def many(stem):
  out=defaultdict(list)
  for r in read(stem):
    out[r['NCT']].append(r)
  return out

def save(name,rows):
  with open(name+'.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

def focus(n,source):
  if source!='followup':
    return source.split('/')[0]+'/README.md'
  if n in ('NCT04609878','NCT04609904'):
    return 'KALOS-LOGOS.md'
  if n in ('NCT05202262','NCT05755906'):
    return '../../trial-followup/vathos.md'
  if n=='NCT05274815':
    return '../../trial-followup/wayfinder.md'
  assert n=='NCT06372496'
  return '../PERFORM.md'

def reports():
  out={}
  sets=['early','other','extensions','fluticasone','depemokimab','lebrikizumab']
  for source in ['followup']+[s+'/review' for s in sets]:
    for n,r in by_nct(source).items():
      assert n not in out
      r['case_report']=focus(n,source)
      assert Path(r['case_report']).is_file()
      out[n]=r
  return out

def chronology(n,trial,study,assess,who,xml,archives,docs,eu,versions,ctis,filings):
  p=study['protocolSection']
  s=p['statusModule']
  history=dict(NCT=n,trial=trial,study_start=s['startDateStruct']['date'],
    study_first_submission=s['studyFirstSubmitDate'],study_first_QC_submission=s['studyFirstSubmitQcDate'],
    study_posted=s['studyFirstPostDateStruct']['date'],study_posted_basis=s['studyFirstPostDateStruct']['type'],
    primary_completion=s['primaryCompletionDateStruct']['date'],
    results_submitted=s['resultsFirstSubmitDate'],results_QC_submission=s['resultsFirstSubmitQcDate'],
    results_posted=s['resultsFirstPostDateStruct']['date'],results_posted_basis=s['resultsFirstPostDateStruct']['type'],
    updated=s['lastUpdatePostDateStruct']['date'],updated_basis=s['lastUpdatePostDateStruct']['type'])
  archive_dates={'2017-04':'apr2017','2019-05':'may2019','2021-04':'apr2021'}
  for month,label in archive_dates.items():
    r=next((x for x in xml if x['archive']==month),{})
    history[label+'_enrollment']=r.get('enrollment','')
    history[label+'_basis']=r.get('basis','')
    history[label+'_primary_results']=r.get('result_primary_count','')
  assert len(archives)==4
  for r,label in zip(archives,['jun2024','jun2025','AACT','aug2026']):
    history[label+'_enrollment']=r['enrollment']
    if label!='AACT':
      history[label+'_last_posted']=r['last_update_posted']
    if label in ('AACT','aug2026'):
      history[label+'_basis']=r['basis']
  history.update({k:who[k] for k in ['WHO_refresh','WHO_target','CT_enrollment','CT_minus_WHO']})
  history['CT_basis']=p['designModule']['enrollmentInfo']['type']
  history['history_interpretation']=assess['history_interpretation']
  sap=next((r for r in docs if 'Analysis Plan' in r['label']),{})
  assert bool(eu)==bool(filings)
  targets={r['planned_global'] for r in filings if r['planned_global']}
  entries=[r['database_entry'] for r in filings if r['database_entry']]
  history.update(SAP_date=sap.get('document_date',''),SAP_upload=sap.get('upload_date',''),
    EU_id=eu.get('EudraCT',''),EU_protocol_target=eu.get('planned_global',''),
    EU_country_records=len(filings),EU_earliest_entry=min(entries,default=''),
    EU_planned_targets=' | '.join(sorted(targets,key=lambda t:int(t) if t.isdigit() else 0)),
    EU_versions=len(versions),EU_first_results=eu.get('first_published',''),EU_last_results=eu.get('last_published',''),
    EU_worldwide=eu.get('worldwide_total',''),CTIS=ctis[0]['CTIS'] if ctis else '',
    US_history_URL=f'https://clinicaltrials.gov/study/{n}?tab=history',WHO_URL=who['WHO_URL'],
    US_record_URL=who['CT_URL'],EU_URL=eu.get('result_URL','') or eu.get('protocol_URL',''),SAP_URL=sap.get('URL',''))
  return history

def main():
  cases=reports()
  selected=cohort()
  checks=by_nct('assessments')
  who=by_nct('snapshots')
  eu=by_nct('eu-history')
  countries=many('countries')
  xml,archive,docs,versions,ctis,primary=map(many,['xml-history','archives','documents','eu-versions','ctis','primary'])
  assert selected.keys()==cases.keys()==checks.keys()==who.keys()==archive.keys()==docs.keys()==primary.keys()
  assert len(selected)==31
  audit=[]
  history=[]
  events=[]
  for n in sorted(selected):
    study=json.loads((base/f'{n}.json').read_bytes())
    c=cases[n]
    check=checks[n]
    assert c['NCT']==n==study['protocolSection']['identificationModule']['nctId']
    result=study['resultsSection']
    groups=result['adverseEventsModule']
    main=[str(i) for i,r in enumerate(result['outcomeMeasuresModule']['outcomeMeasures'],1) if r['type']=='PRIMARY']
    assert set(main)=={r['result_index'] for r in primary[n]}
    h=chronology(n,c['trial'],study,check,who[n],xml[n],archive[n],docs[n],eu.get(n,{}),versions[n],ctis[n],countries[n])
    history.append(h)
    url=f'https://clinicaltrials.gov/study/{n}?tab=results'
    row=dict(NCT=n,trial=c['trial'],enrollment=h['CT_enrollment'],excluded_records=check['exclusions_used'],
      count_basis=check['count_basis'],primary_result=c['primary_result'],denominator_bridge=c['denominator_bridge'],
      publication_scope=check['publication_scope'],paper_disclosure=c['paper_disclosure'],plan_and_timing=c['plan_and_timing'],
      restoration=check['restoration'],site_inclusive_sensitivity=c['site_inclusive_sensitivity'],US_event_scope=check['US_event_scope'],
      regulatory_check=c['regulatory_check'],history_interpretation=check['history_interpretation'],limits=c['limits'],
      result_indices=' | '.join(main),US_locator=selected[n]['first_result_or_protocol_locator'],case_report=c['case_report'],
      registry_URL=url,paper_URL=c['paper_URL'],regulatory_URL=c['regulatory_URL'],SAP_URL=h['SAP_URL'],EU_URL=h['EU_URL'])
    assert all(x for k,x in row.items() if k not in ('regulatory_URL','SAP_URL','EU_URL','excluded_records'))
    audit.append(row)
    for i,g in enumerate(groups['eventGroups'],1):
      event=dict(NCT=n,trial=c['trial'],site_scope=check['US_event_scope'],event_group=i,title=g['title'],
        group_description=' '.join(g.get('description','').split()),reporting_period=' '.join(groups.get('timeFrame','').split()))
      for k in ('deathsNumAffected','deathsNumAtRisk','seriousNumAffected','seriousNumAtRisk'):
        event[k]=g.get(k,'')
      event['source']=url
      events.append(event)
  save('audit',audit)
  save('history',history)
  save('serious-events',events)
  print(len(audit),'reviews',len(history),'histories',len(events),'adverse event groups')

if __name__=='__main__':
  main()
