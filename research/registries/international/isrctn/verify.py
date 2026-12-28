from bridge import read,Counter
import math
a=read('inventory.csv')
b=read('bridge.csv')
c=read('ct-review.csv')
d=read('review.csv')
e=read('checks.csv')
assert len(a)==len(set(x['ISRCTN'] for x in a))==327
assert len(b)==len(set(x['ISRCTN'] for x in b))==404
assert {r['ISRCTN'] for r in a} <= {r['ISRCTN'] for r in b}
assert len([x for x in a if x['registry_title_asthma']=='True'])==217
assert len({x['PMID'] for x in read('links.csv')})==503
assert len({x['PMID'] for x in read('extra-links.csv')})==22
assert {x['ISRCTN'] for x in e} <= {x['ISRCTN'] for x in b}
assert len(d)==58 and len(e)==22
assert Counter(x['status'] for x in c)==dict(linked=16,probable=5,reject=8)
assert not {x['NCT'] for x in c} - {x['NCT'] for x in read('../../inventory.csv')}
for name in ['inventory','bridge','ct-review','links','extra-links','review','checks']:
  assert all(None not in row and None not in row.values() for row in read(name+'.csv'))
print('Validated',len(b),'IDs and',len(e),'calculations.')
