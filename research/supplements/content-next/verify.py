"""Static checks on public summaries only. Run from this directory."""
from statistics import NormalDist
from collections import Counter
import math
import re
import context
from inspect_tables import rows, read, selected, Path, csv, sha256

def output(name, headers, data):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(headers.split())
        out.writerows(data)

pins={int(r['item']):r['sha256'] for r in csv.DictReader(open('digests.csv'))}
assert set(pins)==set(selected)
sheets={}
for i,digest in pins.items():
    assert sha256((Path('scratch')/Path(rows[i]['key']).name).read_bytes()).hexdigest()==digest
    sheets[i]=read(i)
g={i:s[1] for i,s in sheets.items()}
counts=Counter()
issues=[]
def test(i,rule,row,col,valid,detail):
    counts[i,rule]+=1
    if not valid:
        issues.append([i,rule,row,col,detail])

num=r'[+-]?\d+(?:\.\d+)?'
triplet=re.compile(fr'\s*({num})\s*\(\s*({num})\s*(?:to|[-–,])\s*({num})\s*\)')
for i in [75,79,80,81,83,84,85,176,177,178,179,240,255,258,259,260,262,263,265,429,432,465,466,467,468,469]:
    for (r,c),v in g[i].items():
        m=triplet.match(str(v).replace('−','-'))
        if m:
            x,a,b=map(float,m.groups())
            test(i,'interval_screen',r,c,a<=x<=b,(x,a,b))
for (r,c),v in g[438].items():
    if c==11 and isinstance(v,float):
        test(438,'interval_screen',r,c,g[438][r,12]<=v<=g[438][r,13],v)
for i,cols in [(76,[3]),(82,[4]),(84,[4]),(86,[3,5,7,9,11]),(200,[6]),(247,[4])]:
    for (r,c),v in g[i].items():
        if c in cols and re.fullmatch(num,str(v)):
            test(i,'p_range',r,c,0<=float(v)<=1,v)
for i in (23,24):
    for (r,c),v in g[i].items():
        m=re.fullmatch(r'(\d+)/(\d+)\s*\(([\d.]+)\)',str(v).strip())
        if m:
            a,b,p=map(float,m.groups())
            test(i,'fraction',r,c,0<=a<=b and b>0 and abs(a*100/b-p)<=.050001,v)

def pair(i,r,c):
    m=re.fullmatch(r'([\d,.]+)\s*\(([\d.]+)\)',str(g[i].get((r,c),'')).strip())
    if m:return tuple(float(z.replace(',','')) for z in m.groups())
def n(i,r,c):return pair(i,r,c)[0]

for r in range(3,60):
    for i,tol,last in [(21,0,5),(426,.20001,6)]:
        if all(pair(i,r,c) for c in range(3,last+1)):
            a,b=(n(i,r,5),n(i,r,3)+n(i,r,4)) if i==21 else (n(i,r,3),sum(n(i,r,c) for c in range(4,7)))
            test(i,'arm_sum',r,5 if i==21 else 3,abs(a-b)<=tol,(a,b))
for c in (3,4,6,7,9,10,12,13,15,16):
    total=int(re.search(r'= (\d+)',g[78][4,c])[1])
    for r in (9,10,11):
        x,p=pair(78,r,c)
        test(78,'smoking_percent',r,c,abs(x*100/total-p)<=.050001,(x,total,p))
for r in range(3,17):
    a,b,c,d,e=[n(191,r,k) for k in range(3,8)]
    x,y,z=[n(192,r,k) for k in range(3,6)]
    test(191,'arm_sum',r,3,a==b+c+d+e,(a,b+c+d+e))
    test(192,'regrouping',r,3,(x,y,z)==(a,b+c,d+e) and x==y+z,(x,y,z))
for r in range(8,12):
    a,b=g[246][r,3],n(246,r,4)+n(246,r,5)
    test(246,'regimen_sum',r,3,a==b,(a,b))
for r,s in [(5,5),(6,4)]:
    a,b=g[98][r,2],sum(int(g[99][j,2][2:]) for j in [s,6])
    for i in [98,99]:test(i,'overlap_sum',r if i==98 else s,2,a==b,(a,b))
for (r,c),v in sheets[447][9].items():
    if c==6 and isinstance(v,float):
        se,rr,lo,hi=[sheets[447][9][r,k] for k in range(7,11)]
        test(447,'sheet9_log_rr',r,c,abs(math.log(rr)-v)<1e-6,v)
        z=NormalDist().inv_cdf((1+sheets[447][9][r,20])/2)
        test(447,'sheet9_se',r,7,abs(math.log(hi/lo)/(2*z)-se)<1e-5,se)
visits=[]
for r in (10,15,20,59,64,69,74,79,84):
    rates=[]
    for c,cap in [(4,262),(5,129)]:
        x,p=pair(152,r,c)
        ds=[d for d in range(int(x),cap+1) if abs(100*x/d-p)<=.050001]
        visits.append((r,c,int(x),p,'|'.join(map(str,ds))))
        rates.append([100*x/d for d in ds])
    diff=float(g[152][r+2,4].split()[0])
    test(152,'risk_difference',r+2,4,any(abs(a-b-diff)<=.050001 for a in rates[0] for b in rates[1]),diff)
output('visits','row col count percent compatible_denominators',visits)

a,b,c=[int(g[83][r,2]) for r in (4,5,6)]
ob,oc=[float(g[83][r,3].split()[0]) for r in (5,6)]
feasible=0
matches=[]
for x in range(1,a):
    for y in range(1,b):
        z=359-x-y
        if not 0<z<c:continue
        feasible+=1
        if round(y*(a-x)/((b-y)*x),2)==ob and round(z*(a-x)/((c-z)*x),2)==oc:
            matches.append((x,y,z))
print('partitions',feasible,matches)
output('checks','item rule comparisons flags',[(i,t,k,sum(x[:2]==[i,t] for x in issues)) for (i,t),k in sorted(counts.items())])
output('flags','item rule row col displayed_or_comparison',issues)
contexts={rows[i]['pmcid']:(Path('scratch')/f'{i}.txt').read_text() for i in set(context.selected)}
status=[]
for i,r in rows.items():
    caption=contexts.get(r['pmcid'])
    mode='metadata_only' if caption is None else 'context_no_filename' if Path(r['key']).name not in caption else 'context_filename'
    work='numeric' if any(j==i for j,t in counts) else 'summary_view' if i in pins else 'unopened'
    status.append((i,'https://pmc.ncbi.nlm.nih.gov/articles/'+r['pmcid']+'/',mode,work))
output('status','item article review workbook',status)
print(Counter((m,w) for i,u,m,w in status),len(contexts),len({rows[i]['pmcid'] for i in selected}),sum(counts.values()),len(issues))
