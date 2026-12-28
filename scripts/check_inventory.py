"""Reconcile saved search results, status flags and extraction totals."""
from pathlib import Path
from collections import Counter
import csv,json,re,sys
def read(f):
    with f.open() as fp:
        for r in csv.DictReader(fp):
            assert None not in r and None not in r.values(),f
            yield r
def check(name):
    folder=Path('data')/name
    summary=json.loads((folder/'summary.json').read_text())
    unique=set()
    counts=Counter()
    repeat=0
    for path in sorted(folder.glob('index-*.csv')):
        k=path.stem.split('-')[1]
        nums=Counter()
        flags=Counter()
        if name=='direct':
            for r in read(folder/f'ratios-{k}.csv'):
                key=(r['source'],r['id'])
                nums[key]+=1
                assert int(r['position'])==nums[key]
                if r['check']!='in_range_or_rounding':
                    m,lo,hi=(float(r[col]) for col in ['estimate','lower','upper'])
                    assert not lo<=m<=hi
                    flags[key]+=1
        for r in read(path):
            key=(r['source'],r['id'])
            assert all(key) and key not in unique,key
            assert not any(v.startswith(('=','+','@','-')) or '\n' in v for v in r.values()),key
            unique.add(key)
            counts[r['match']]+=1
            counts['notices']+=int(r['notice'])
            if name=='direct':
                assert int(r['ratios'])==nums.pop(key,0)
                assert int(r['flags'])==flags.pop(key,0)
                counts['extracted']+=int(r['ratios'])
                counts['flags']+=int(r['flags'])
        assert not nums and not flags
        for r in read(folder/f'repeats-{k}.csv'):
            assert (r['source'],r['id']) in unique
            repeat+=1
    assert Counter(summary['counts'])==counts
    assert len(unique)==summary['unique_records'] and repeat==summary['repeated_rows']
    print(name,len(unique),repeat,dict(counts),flush=True)
    return unique
if __name__=='__main__':
    direct=check('direct')
    broad=check('broad')
    print('overlap',len(direct&broad),'union',len(direct|broad))
