"""Make one row per article-notice pair, retaining failures separately from conclusions."""
from collections import Counter
from inspect_notices import read, selected, base, csv

def by_id(file):
  rows=read(file)
  by={x['notice']:x for x in rows}
  assert len(by)==len(rows)
  return by

access=by_id('access.csv')
meta=by_id('metadata.csv')
checks=by_id('evidence.csv')
rows=selected()
assert set(checks)<=set(meta)==set(access)=={r['notice'][4:] for r in rows}
counts=Counter()
with (base/'review.csv').open('w') as out:
  writer=csv.writer(out,lineterminator='\n')
  writer.writerow('article notice article_url notice_url previous_status current_status retrieval_result last_tested_url evidence_url assessment'.split())
  for r in rows:
    k=r['notice'][4:]
    x=access[k]
    info=checks.get(k,{})
    assert meta[k]['pmid_target_confirmed']=='1'
    result=x['second_result'] or x['result']
    if result=='HTTP 203': result+=' cookie prompt'
    status=info.get('status','ungraded')
    writer.writerow([r['target'][4:],k,r['target_url'],r['notice_url'],r['assessment'],status,result,x['second'] or x['final'],info.get('source',''),info.get('assessment','No correction text verified. The cited HTTP result describes the request only.')])
    counts[status]+=1
print(counts)
