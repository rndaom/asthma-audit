"""Independent endpoint sensitivity analysis. Pass NIHMS2212242-supplement-2.xlsx as argument."""
import csv,math,statistics as s,sys,zipfile,xml.etree.ElementTree as ET,collections
from itertools import product
from pathlib import Path
import hashlib
path=Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest()=='1301d0466036967e90d11dcec2bce0464b8f305a3c828afdc90b9c6f8be141a1'
z=zipfile.ZipFile(path)
cells={v.get('r'):float(v.findtext('{*}v')) for v in ET.fromstring(z.read('xl/worksheets/sheet14.xml')).iterfind('.//{*}c') if v.get('r')[0] in 'CFIL' and v.findtext('{*}v')}
# NEG then POS. First and last rows, and last row preceding style 48, per mouse.
groups=[('C',1,130,11),('F',1,152,32),('I',1,164,44),('L',1,39,39),('C',131,274,154),('F',153,304,184),('I',165,315,195),('L',40,63,63)]
means=[]
for c,a,b,e in groups:
    vals=[cells[c+str(j)] for j in range(a,b+1)]
    means.append({j:s.mean(vals[:j-a+1]) for j in range(a,b+1)})
targets=[154.5,148.5,134.5,133,114.5,107,94,58.5]
def tprob(t,df):
    # Two-sided tail via numerical integration.
    scale=math.gamma((df+1)/2)/(math.sqrt(df*math.pi)*math.gamma(df/2))
    return 1-2*scale*t/20000*sum((1+((i+.5)*t/20000)**2/df)**(-(df+1)/2) for i in range(20000))
def compare(v):
    a,b=v[:4],v[4:]
    d=s.mean(b)-s.mean(a)
    t=d/math.sqrt((s.variance(a)+s.variance(b))/4)
    pair=d/(s.stdev([y-x for x,y in zip(a,b)])/2)
    return tprob(t,6),tprob(pair,3)
def err(v):
    return max(abs(205.5-31.4*x-y) for x,y in zip(sorted(v[:4])+sorted(v[4:]),targets))
settings=set()
for base in product(*(set([b,e]) for c,a,b,e in groups)):
    for i,(c,a,b,e) in enumerate(groups):
        for j in range(a,b+1):
            settings.add(base[:i]+(j,)+base[i+1:])
print('Distinct mean-based scenarios',len(settings))
rows=[]
for stop in sorted(settings):
    vals=[m[j] for m,j in zip(means,stop)]
    delta=err(vals)
    if delta<=2:
        p,paired=compare(vals)
        if round(p,4)==.0107:rows.append([*stop,delta,p,paired])
print('Matches within 2px and 1px',len(rows),sum(r[8]<=1 for r in rows))
with open('reconstructions.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['C NEG end','F NEG end','I NEG end','L NEG end','C POS end','F POS end','I POS end','L POS end','Max pixel error','Unpaired p','Paired p'])
    w.writerows(rows)
for setting in [[b for c,a,b,e in groups],[e for c,a,b,e in groups],[e for c,a,b,e in groups[:-1]]+[59]]:
    v=[m[j] for m,j in zip(means,setting)]
    print(setting,err(v),compare(v))
