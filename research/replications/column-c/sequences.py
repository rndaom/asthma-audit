"""Python 3.10+. Pass the path of the unmodified supplemental workbook."""
import collections, csv, hashlib, math, random, statistics as st, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != '1301d0466036967e90d11dcec2bce0464b8f305a3c828afdc90b9c6f8be141a1':
    raise ValueError('Different workbook version')
z = zipfile.ZipFile(source)
by_group = collections.defaultdict(dict)
styles = []
ss = [''.join(i.itertext()) for i in ET.fromstring(z.read('xl/sharedStrings.xml'))]
for name in z.namelist():
    if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
        for row in ET.fromstring(z.read(name)).findall('.//{*}row'):
            for c in row:
                if c.get('s')=='48':
                    styles.append((name,c.get('r')))
            if name != 'xl/worksheets/sheet14.xml':
                continue
            cells = {c.get('r')[0]:ss[int(c.findtext('{*}v'))] if c.get('t')=='s' else float(c.findtext('{*}v')) for c in row if c.findtext('{*}v')}
            for label,col in zip('BEHK','CFIL'):
                if col in cells:
                    by_group[col,cells[label]][int(row.get('r'))] = cells[col]
print('Style 48 by sheet', collections.Counter(n for n,k in styles))

def fit(x,y):
    # A rounded value constrains the unrounded estimate to an interval of width .01.
    low,high = min(y),max(y)
    f=sorted((u,v) for u,v in zip(x[1:],y[1:]) if (v!=low or y.count(low)==1) and (v!=high or y.count(high)==1))
    left=max((b-v-.009999999)/(a-u) for u,v in f for a,b in f if a>u)
    right=min((b-v+.009999999)/(a-u) for u,v in f for a,b in f if a>u)
    assert left<=right
    m=(left+right)/2
    k=(max(v-u*m-.005 for u,v in f)+min(v-u*m+.005 for u,v in f))/2
    return m,k,low if y.count(low)>=2 else -math.inf,high if y.count(high)>=2 else math.inf

def predict(x,params):
    m,k,low,high=params
    return [round(min(high,max(low,m*u+k)),2) for u in x]

def draws(seed,n):
    rng=random.Random(seed)
    return [rng.random() for _ in range(n)]

summary=[]
rows=[]
for (col,label),values in sorted(by_group.items()):
    ids=[i for i in values if ('xl/worksheets/sheet14.xml',col+str(i)) in styles]
    if not ids:
        continue
    assert ids==list(range(ids[0],ids[-1]+1))
    y=[values[i] for i in ids]
    scores=sorted((st.correlation(y[:60],draws(seed,60)),seed) for seed in range(1001))
    r,seed=scores[-1]
    x=draws(seed,len(y))
    params=fit(x[:60],y[:60])
    split=predict(x,params)
    allparams=fit(x,y)
    fitted=predict(x,allparams)
    exact=sum(a==b for a,b in zip(y,fitted))
    held=sum(a==b for a,b in zip(y[60:],split[60:]))
    near=sum(abs(a-b)<.010001 for a,b in zip(y[60:],split[60:]))
    summary.append([col+str(ids[0])+'–'+col+str(ids[-1]),label,seed,len(y),exact,r,scores[-2][0],len(y)-60,held,near,*params,*allparams])
    for j,i in enumerate(ids):
        rows.append([col+str(i),label,seed,j+1,y[j],fitted[j],split[j],j>=60])
    print(summary[-1][:10])
for filename,head,records in [
    ('sequence-summary.csv','Cells,Group,Seed,N,Full exact,First 60 correlation,Runner up,Check N,Check exact,Check within .01,Split slope,Split intercept,Split floor,Split ceiling,Full slope,Full intercept,Full floor,Full ceiling',summary),
    ('sequence-rows.csv','Cell,Group,Seed,Draw number,Observed,Full fit,Split fit,Check row',rows)]:
    with open(filename,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(head.split(','))
        w.writerows(records)

def compare(a,b):
    t=abs(st.mean(a)-st.mean(b))/math.sqrt((st.variance(a)+st.variance(b))/4)
    # Two-sided Student t with six degrees of freedom.
    q=t/math.sqrt(t*t+6)
    return 1-15/8*(q-2*q**3/3+q**5/5)
for drop in [False,True]:
    excluded={r[0] for r in rows} if drop else set()
    groups=[[st.mean(v for i,v in by_group[c,g].items() if c+str(i) not in excluded) for c in 'CFIL'] for g in ['NEG','POS']]
    print('Drop blocks',drop,groups,compare(*groups))
