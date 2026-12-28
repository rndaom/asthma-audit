"""Check group assignments, uncertainty and statistical comparisons for each archived US primary result."""
import csv
import json
from xml.etree import ElementTree as ET
from compare import key, flat, numeric
from documents import base

def normalize(k):
  return numeric(flat(str(k))) if k is not None else ''

def old_fields(x):
  groups={g.get('group_id'):key(g.findtext('title')) for g in x.findall('group_list/group')}
  denoms=[(groups[e.get('group_id')],normalize(e.get('value'))) for e in x.findall('measure//count')]
  measurements=[(groups[e.get('group_id')],*[normalize(e.get(k)) for k in ('value','spread','lower_limit','upper_limit')]) for e in x.findall('measure//measurement')]
  tests=[([groups[g.text] for g in e.findall('group_id_list/group_id')],*[normalize(e.findtext(k)) for k in ('param_value','dispersion_value','ci_percent','ci_lower_limit','ci_upper_limit','p_value')]) for e in x.findall('analysis_list/analysis')]
  return denoms, measurements, tests

def new_fields(x):
  groups={g['id']:key(g['title']) for g in x['groups']}
  denoms=[(groups[e['groupId']],normalize(e['value'])) for d in x['denoms'] for e in d['counts']]
  measurements=[(groups[e['groupId']],*[normalize(e.get(k)) for k in ('value','spread','lowerLimit','upperLimit')]) for c in x['classes'] for t in c['categories'] for e in t['measurements']]
  tests=[([groups[g] for g in e['groupIds']],*[normalize(e.get(k)) for k in ('paramValue','dispersionValue','ciPctValue','ciLowerLimit','ciUpperLimit','pValue')]) for e in x.get('analyses',[])]
  return denoms, measurements, tests

def same(before,after):
  if not before and not after:
    return 'neither reported'
  return 'same' if before==after else 'different'

def main():
  with open('xml-history.csv') as source,open('xml-results.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT archive XML_result_index current_result_index earlier_title earlier_units measurements tests title_vs_v2 timeframe_vs_v2 population_vs_v2 units_vs_v2 denominators_vs_v2 measurements_vs_v2 tests_vs_v2'.split())
    for row in csv.DictReader(source):
      if row['result_primary_count']=='0':
        continue
      n=row['NCT']
      month=row['archive']
      path=base/'trec'/('' if month=='2021-04' else month)/(n+'.xml')
      outcomes=ET.parse(path).findall('clinical_results/outcome_list/outcome')
      now=json.loads((base/(n+'.json')).read_bytes())['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
      for i,x in enumerate(outcomes,1):
        if x.findtext('type','').lower()!='primary':
          continue
        j=2*i-1 if (n,month)==('NCT02258542','2019-05') else i
        y=now[j-1]
        assert y['type']=='PRIMARY'
        old=old_fields(x)
        new=new_fields(y)
        checks=[same(key(x.findtext(a)),key(y.get(b))) for a,b in [('title','title'),('time_frame','timeFrame'),('population','populationDescription'),('measure/units','unitOfMeasure')]]
        values=[same(a,b) for a,b in zip(old,new)]
        if 'different' in values:
          print(n,month,i,values)
          if values[-1]=='different':
            print(old[-1][:1],new[-1][:1])
        w.writerow([n,month,i,j,flat(x.findtext('title')),flat(x.findtext('measure/units')),len(old[1]),len(old[2]),*checks,*values])

if __name__=='__main__':
  main()
