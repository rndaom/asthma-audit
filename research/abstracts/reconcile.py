"""Join the original abstract screens to the two independent source checks."""
from pathlib import Path
from collections import Counter
import csv
import re

BASE=Path(__file__).resolve().parent
CLINICAL=BASE.parent/'clinical'

def rows(f):
    with f.open(newline='') as stream:
        yield from csv.DictReader(stream,strict=True)

def key(r):
    token=r.get('normalized_id') or r.get('pmid') or r.get('pmcid')
    if not token:
        token=re.search(r'PPR\d+',r['primary_source_url']).group()
    prefix='MED' if token.isdigit() else token[:3]
    return r['abstracts_family'],prefix+':'+token

def reconcile():
    counts=Counter()
    for name in ('counts','partitions','probabilities','signed','significance'):
        for r in rows(BASE/name/('unequal.csv' if name=='partitions' else 'flags.csv')):
            k=r['record'] if name=='partitions' else r['source']+':'+r['id']
            counts[name,k]+=1
    audit={}
    for path in ('independent-checks/all_independent_checks.csv','independent-extension/all_extension_checks.csv'):
        for r in rows(CLINICAL/path):
            k=key(r)
            if k in audit:
                raise ValueError(('Duplicate source assessment',k))
            audit[k]=(r.get('check_id') or r['ext_id'],r['challenge_verdict'],r['primary_source_url'])
    if counts.keys()!=audit.keys():
        raise ValueError(('discrepant record identifiers',counts.keys()-audit.keys(),audit.keys()-counts.keys()))
    with (BASE/'crosswalk.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['screen','record','flags','assessment','verdict','url'])
        for k in sorted(counts):
            w.writerow([*k, counts[k], *audit[k]])
    print(sum(counts.values()),'screen flags',len(counts),'record checks',len({i for s,i in counts}),'distinct records')
    print(Counter(v[1] for v in audit.values()))

if __name__=='__main__':
    reconcile()
