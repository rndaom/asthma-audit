"""Validate the frozen comparison against the cohort, local extracts and cited files."""
from collections import Counter
from pathlib import Path
import csv
import json
import re
from build import base, by_nct, cohort, many, read

def validate():
  ids=set(cohort())
  assert len(ids)==31
  audit=by_nct('audit')
  history=by_nct('history')
  assert audit.keys()==history.keys()==by_nct('snapshots').keys()==ids
  primary,tests,events,versions,countries=map(many,['primary','tests','serious-events','eu-versions','countries'])
  records=0
  for n in sorted(ids):
    current=json.loads((base/(n+'.json')).read_bytes())
    row=audit[n]
    status=history[n]
    assert Path(row['case_report']).is_file()
    assert row['enrollment']==status['CT_enrollment']==str(current['protocolSection']['designModule']['enrollmentInfo']['count'])
    locator=current
    for key in row['US_locator'].split('.'):
      name,*indices=re.split(r'\[|\]',key)
      locator=locator[name]
      for i in indices:
        if i:
          locator=locator[int(i)-1]
    assert isinstance(locator,str) and locator.strip()
    result=current['resultsSection']
    outcomes=result['outcomeMeasuresModule']['outcomeMeasures']
    for i,x in enumerate(outcomes,1):
      if x['type']!='PRIMARY':
        continue
      records+=1
      rows=[r for r in primary[n] if r['result_index']==str(i)]
      ds={g['groupId']:g['value'] for g in x['denoms'][0]['counts']}
      assert {r['group_id']:r['denominator'] for r in rows}==ds
      ms=[m for c in x['classes'] for t in c['categories'] for m in t['measurements']]
      assert [(r['group_id'],r['value'],r['lower'],r['upper']) for r in rows if r['value']]==[(m['groupId'],m['value'],m.get('lowerLimit',''),m.get('upperLimit','')) for m in ms]
      assert all(r['value'] or r['denominator']=='0' for r in rows)
      actual=[(r['estimate'],r['p_value'],r['lower'],r['upper']) for r in tests[n] if r['result_index']==str(i)]
      assert actual==[tuple(str(t.get(k,'')) for k in ['paramValue','pValue','ciLowerLimit','ciUpperLimit']) for t in x.get('analyses',[])]
    groups=result['adverseEventsModule']['eventGroups']
    assert len(groups)==len(events[n])
    for g,r in zip(groups,events[n]):
      assert all(str(g.get(k,''))==r[k] for k in ('title','seriousNumAffected','seriousNumAtRisk','deathsNumAffected','deathsNumAtRisk'))
    assert [int(r['version']) for r in versions[n]]==list(range(1,int(status['EU_versions'])+1))
    assert len(countries[n])==int(status['EU_country_records'])
    assert all(r['retrieval']=='protocol' and r['US_ID'] in ('',n) and r['EudraCT']==status['EU_id'] for r in countries[n])
  assert records==62 and len(read('primary'))==182 and len(read('tests'))==52 and len(read('serious-events'))==100
  assert len(read('archives'))==124 and all(len(r)==4 for r in many('archives').values())
  assert len(read('countries'))==124 and len(read('eu-versions'))==31 and len(read('eu-history'))==25
  assert set(many('eu-lookup'))==ids-set(by_nct('eu-history'))
  assert Counter(r['archive'] for r in read('xml-history'))=={'2017-04':14,'2019-05':14,'2021-04':23}
  assert sum(int(r['result_primary_count']) for r in read('xml-history'))==len(read('xml-results'))==67
  assert sum(int(r['tests']) for r in read('xml-results') if r['tests_vs_v2']=='same')==50
  assert len([r for r in read('documents') if r['retrieval']=='text extracted'])==40
  assert sum(bool(r['excluded_records']) for r in audit.values())==29
  files=[p for p in Path('.').rglob('*') if p.is_file() and 'scratch' not in p.parts and '__pycache__' not in p.parts]
  for path in files:
    assert path.suffix in ('.py','.csv','.md'),path
    text=path.read_text()
    assert not re.search(r'/(?:home|mnt)/',text),path
    if path.suffix=='.csv':
      with path.open(newline='') as f:
        rows=list(csv.reader(f))
      assert len(rows)>1 and all(rows[0]) and len(set(rows[0]))==len(rows[0]) and all(len(row)==len(rows[0]) for row in rows),path
    if path.suffix=='.md':
      for link in re.findall(r'\]\((?!https?://)([^)]+)\)',text):
        assert (path.parent/link.split('#')[0]).exists(),(path,link)
  print('Passed',len(files),'files,',len(ids),'trials,',records,'primary tables')

if __name__=='__main__':
  validate()
