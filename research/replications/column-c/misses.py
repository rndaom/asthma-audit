"""Check six first-cell residuals. Python 3.10+, standard library.
Usage: python3 misses.py NIHMS2212242-supplement-2.xlsx
"""
import random
import sys
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

book = Path(sys.argv[1])
assert sha256(book.read_bytes()).hexdigest() == "1301d0466036967e90d11dcec2bce0464b8f305a3c828afdc90b9c6f8be141a1"
with ZipFile(book) as z:
    sheet = ET.fromstring(z.read('xl/worksheets/sheet14.xml'))
cells = {c.get('r'): c for c in sheet.iterfind('.//{*}c')}
blocks = [('C',12,130,42), ('C',155,274,99), ('F',33,152,77),
          ('F',185,304,55), ('I',45,164,23), ('I',196,315,31)]
assert {c for c in cells if cells[c].get('s')=='48'} == {
    col+str(i) for col,start,end,seed in blocks for i in range(start,end+1)}

def restrict(poly, margin):
    """Intersect a convex polygon with the closed half-space margin >= 0."""
    result = []
    for i, p in enumerate(poly):
        q = poly[i-1]
        d, e = margin(p), margin(q)
        if (d < 0) != (e < 0):
            result.append(tuple(a+(b-a)*d/(d-e) for a,b in zip(p,q)))
        if d >= 0:
            result.append(p)
    return result

def center(poly):
    return tuple(sum(v)/len(poly) for v in zip(*poly))

def interval(vals):
    return f'{float(min(vals)):.9f} to {float(max(vals)):.9f}'

def cents(v):
    return Q(round(100*v),100)

half = Q(1,200)
for col,start,end,seed in blocks:
    source = [cells[col+str(i)] for i in range(start,end+1)]
    assert all(c.find('{*}f') is None for c in source)
    obs = [Q(c.findtext('{*}v')) for c in source]
    assert max(abs(cents(v)-v) for v in obs) < Q(1,10**12)
    obs = list(map(cents,obs))
    rng = random.Random(seed)
    x = [Q(rng.random()) for _ in obs]
    # Infer clipping only from repeated extrema among rows after the first.
    lower,upper = min(obs[1:]),max(obs[1:])
    lower = lower if obs[1:].count(lower)>1 else None
    upper = upper if obs[1:].count(upper)>1 else None
    def raw(p,u):
        return p[0]+p[1]*u
    def clipped(p,u):
        z = raw(p,u)
        if lower is not None:
            z = max(lower,z)
        if upper is not None:
            z = min(upper,z)
        return z
    # Two interior observations with distinct draws already bound both
    # coefficients. Their rounding intervals map to a parallelogram.
    i,j = [k for k in range(1,len(obs)) if obs[k] not in (lower,upper)][:2]
    poly = []
    for s,t in ((-1,-1),(-1,1),(1,1),(1,-1)):
        b = (obs[j]+t*half-obs[i]-s*half)/(x[j]-x[i])
        poly.append((obs[i]+s*half-b*x[i],b))
    for u,y in zip(x[1:],obs[1:]):
        if y != lower:
            poly = restrict(poly,lambda p: raw(p,u)-y+half)
        if y != upper:
            poly = restrict(poly,lambda p: y+half-raw(p,u))
    assert poly
    # Verify no draw crosses a clipping threshold anywhere on this polygon.
    # This makes the sum affine in the two coefficients throughout.
    for u in x:
        for threshold in (lower,upper):
            if threshold is not None:
                a = [raw(p,u) for p in poly]
                assert not min(a) < threshold < max(a)
    def total(p):
        return sum(clipped(p,u) for u in x)
    first = [clipped(p,x[0]) for p in poly]
    assert len(set(map(cents,first)))==1
    initial = cents(first[0])
    sums = [total(p) for p in poly]
    print(f'{col}{start}:{col}{end}, seed {seed}, lower {lower}, upper {upper}')
    print('  first range',interval(first),'rounded',float(initial),'observed',float(obs[0]))
    print('  sum range',interval(sums),'observed',float(sum(obs)))
    print('  no-sum-fit vertex mean rounds to',float(cents(total(center(poly)))))
    # Feasibility witness only. This final restriction explicitly uses
    # the observed total, and cannot count as a blind prediction.
    sub = restrict(poly,lambda p: total(p)-sum(obs)+half)
    sub = restrict(sub,lambda p: sum(obs)+half-total(p))
    assert sub
    p = center(sub)
    generated = [cents(clipped(p,u)) for u in x]
    assert generated[1:]==obs[1:]
    adjustment = cents(total(p))-sum(generated)
    generated[0] += adjustment
    assert obs == generated
    print(f'  witness intercept {float(p[0]):.14f}, slope {float(p[1]):.14f}, first correction {float(adjustment):+.2f}')
