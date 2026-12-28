from literature import *
from collections import Counter,defaultdict
def registry():
  rx=re.compile(r'asthma|喘息|ぜんそく|ぜん息',re.I)
  f=csv.reader(gzip.open('scratch/ctr_data_j.csv.gz','rt',encoding='utf-8-sig'))
  next(f); next(f)
  total=0
  subset={}
  for r in f:
    total+=1
    assert len(r)>=138
    scope=next((k for k,s in [('condition',r[11:13]),('title',r[2:10]),('outcome',r[24:28]),('objective',r[16:18])] if rx.search(' '.join(s))),None)
    if not scope: continue
    uid=re.sub('^C','UMIN',r[1])
    assert uid not in subset
    subset[uid]=[scope,r[:120]+['']*4+r[124:138]]
  print('total',total,'selected',len(subset),Counter(s for s,r in subset.values()))
  Path('scratch/selected').write_text(json.dumps(subset))
if __name__=='__main__':registry()
