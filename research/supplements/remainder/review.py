"""Eligibility decisions by frozen item number. Verify inputs before reading literals."""
from context import *
from io import BytesIO
import sys
from zipfile import ZipFile

sys.dont_write_bytecode=True
sys.path.insert(0,str(prior.parent/'content'))
from static_cells import legacy, modern

def numbers(s):
    out=[]
    for field in s.split():
        ends=list(map(int,field.split('-')))
        out.extend(range(ends[0],ends[-1]+1))
    return out

cases={}
def include(keys,kind):
    for i in numbers(keys):
        assert i in items and i not in cases
        cases[i]=kind

include('9','extracted systematic review results')
include('254 256 257 261 264','pollution regression or correlation summary')
include('171','aggregate regression collinearity')
include('423-425','aggregate regression collinearity')
include('428 430 431 433-437 470-475','population rates, weights, cutoffs or projections')
include('404-411','geographic burden or forecast diagnostics')
include('327','trial-level overview')
include('331-336','publication-level bibliometrics')
include('459','study quality scores')

def inspect(i):
    if i not in cases:raise ValueError('Not cleared')
    r=items[i]
    assert r['key'].startswith(r['pmcid']+'.1/') and Path(r['key']).suffix in ('.xls','.xlsx')
    dest=scratch/f'{i}.bin'
    size=int(r['bytes'])
    if size>3000000:raise ValueError('Size')
    if dest.exists():b=dest.read_bytes()
    else:
        b=get(r['key'],size)
        if len(b)!=size:raise ValueError('Mismatch')
        dest.write_bytes(b)
    assert len(b)==size
    if b.startswith(b'PK'):
        with ZipFile(BytesIO(b)) as archive:
            if any(re.search(r'(vba|macrosheets|activex|embeddings|externallinks)',k,re.I) for k in archive.namelist()):
                raise ValueError('Unsupported embedded content')
        sheets=modern(b)
    elif b.startswith(bytes.fromhex('d0cf11e0a1b11ae1')):
        if any(w.encode('utf-16le') in b for w in ('VBA','_VBA_PROJECT','Macros')):
            raise ValueError('Unsupported embedded content')
        try:sheets=legacy(b)
        except ValueError as exc:
            if str(exc)!="Unsupported continued strings":raise
            from continued import parse
            sheets=parse(b)
    else:raise ValueError('Unexpected format')
    return hashlib.sha256(b).hexdigest(),sheets

def show(i,limit=4):
    h,ss=inspect(i)
    for idx,g in ss.items():
        print(i,idx,len(g), max((r for r,c in g),default=0))
        for r in sorted(set(r for r,c in g))[:limit]:
            print(r,'|'.join(str(g.get((r,c),''))[:45] for c in range(1,13)).rstrip('|')[:200])

if __name__=='__main__':
    for i in cases:
        try:
            _,s=inspect(i)
            print(i,len(s),sum(map(len,s.values())),flush=True)
        except Exception as exc:
            print(i,type(exc).__name__,str(exc)[:60],flush=True)
