from crosscheck import read
from pathlib import Path
from collections import Counter
import csv

def verify():
  for f in sorted(Path('.').rglob('*.csv')):
    if 'scratch' in f.parts or 'international' in f.parts:continue
    with f.open(encoding='utf-8-sig',newline='') as src:
      rows=csv.reader(src)
      size=len(next(rows))
      for i,r in enumerate(rows,1):
        assert len(r)==size,(f,i,len(r),size)
  inv={r['NCT']:r for r in read('inventory')}
  assert len(inv)==len(read('inventory'))==5596
  assert set(inv)=={r['NCT'] for r in read('dispositions')}
  assert {n for n,r in inv.items() if r['has_results']=='True'}=={r['id'] for r in read('events/studies')}
  links=Counter(x['NCT'] for x in read('links') if x['disposition']!='background only')
  assert all(links[n]==int(r['linked_candidates']) for n,r in inv.items())
  stops=read('stopped-reconciliation')
  assert len(stops)==471 and sum(bool(r['old_status']) for r in stops)==462
  assert all(r['old_status']==r['current_status'] and r['old_type']==r['current_type'] and r['title_match']==r['reason_match']=='True' for r in stops if r['old_status'])
  flags=set()
  for prefix in ('','additional-'):
    outcomes=read(prefix+'outcomes')
    measures={(r['NCT'],r['index']) for r in outcomes}
    assert len(outcomes)==len(measures)
    missing={(r['NCT'],r['index']) for r in outcomes if r['type']=='PRIMARY' and r['numeric']=='0'}
    assert missing=={(r['nct'],r['index']) for r in read('missing/'+('additional' if prefix else 'primary')+'-review')}
    for r in read(prefix+'analyses'):
      assert (r['NCT'],r['outcome']) in measures
      if r['screen'] in ['p range','p vs CI','estimate outside','reversed interval']:
        flags.add((r['NCT'],r['outcome'],r['analysis']))
    print(prefix or 'condition',len(outcomes),'outcomes',len(missing),'primary flags')
  assert flags=={(r['NCT'],r['outcome'],r['analysis']) for r in read('statistical-review')}
  assert len(read('measure-flags'))==len(read('bounds/review'))==172
  shared=read('../../data/nct-links')
  assert {r['nct'] for r in shared}==({r['NCT'] for r in read('external-ids')}|({r['nct'] for r in shared}&set(inv)))
  print('verified',len(inv),'studies',len(flags),'statistical flags',len(read('links')),'links')
  print('timing',Counter(r['timing'] for r in read('dispositions') if r['type']=='INTERVENTIONAL' and r['registry_status']=='COMPLETED' and r['cohort']=='condition'))

if __name__=='__main__':verify()
