"""Checks of literal, aggregate table entries. No formula execution."""
from collections import Counter
import math
import re
import csv
from pathlib import Path
from review import inspect, cases, items, scratch

NUM=r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)'
TRIPLE=re.compile(rf'({NUM})\s*[\[(]\s*({NUM})\s*(?:to|,|;|-)\s*({NUM})\s*[\])][*]*',re.I)
def triple(v):
    s=str(v).strip().translate(str.maketrans('−–—‐','----'))
    m=TRIPLE.fullmatch(s)
    return tuple(map(float,m.groups())) if m else None

def num(v):
    if isinstance(v,(int,float)):return v if math.isfinite(v) else None
    s=str(v).strip().replace('−','-')
    if re.fullmatch(NUM+r'(?:[eE][+-]?[0-9]{1,3})?',s):
        x=float(s)
        return x if math.isfinite(x) else None

def csvout(name,header,rows):
    with Path(name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

class Checks:
    def __init__(self):
        self.n=Counter()
        self.flags=[]
        self.pins=[]
    def check(self,rule,r,c,ok,*values):
        self.n[self.i,self.s,rule]+=1
        if not ok:self.flags.append([self.i,self.s,rule,r,c,' '.join(map(str,values))])
    def between(self,rule,r,c,v,a,b):
        if None not in (v,a,b):
            self.check(rule,r,c,a<=v<=b,v,a,b)

    def run(self):
        for i in sorted(cases):
            assert (scratch/f'{i}.bin').exists(),i
            digest,ss=inspect(i)
            self.pins.append([i,items[i]['key'],digest,len(ss),sum(len(g) for g in ss.values())])
            for s,g in sorted(ss.items()):
                self.i,self.s=i,s
                screen(self,i,s,g)
        csvout('pins.csv','item key sha256 sheets literal_cells',self.pins)
        csvout('counts.csv','item sheet check n',[[*key,n] for key,n in sorted(self.n.items())])
        csvout('flags.csv','item sheet check row column numbers',self.flags)
        print(len(self.pins),'files',sum(self.n.values()),'comparisons',len(self.flags),'flags')

def screen(a,i,s,g):
    def n(r,c):return num(g.get((r,c)))
    rows=sorted(set(r for r,c in g))
    def equal(rule,r,c,x,y,tol=1e-8):
        a.check(rule,r,c,abs(x-y)<=tol,x,y)
    def interval(r,c,trip):
        x,l,h=trip
        a.between('inside_unordered',r,c,x,min(l,h),max(l,h))
    if i==9:
        for r in rows[1:]:
            x,l,h=[n(r,c) for c in (8,9,10)]
            interval(r,8,(x,l,h))
            a.check('endpoint_order',r,9,l<=h,l,h)
            if l<=x<=h and l*h!=0:
                a.check('zero_and_p_label',r,11,(l*h>0)==(g[r,11]=='≤0.05'),x,l,h,int(g[r,11]=='≤0.05'))
    if i==171:
        for r in rows:
            if s<=2 and n(r,2) is not None:
                equal('gvif_root',r,4,n(r,4),n(r,2)**(1/(2*n(r,3))))
        if s>=3:
            partner=inspect(171)[1][s-2]
            df=sum(num(v) or 0 for (r,c),v in partner.items() if c==3)
            equal('coefficient_count',1,2,sum(1 for r in rows if n(r,2)!=None),1+df)
    if i==254:
        for r in rows[1:]:a.between('spearman',r,2,n(r,2),-1,1)
    if i in (256,257):
        for r in rows[1:]:a.between('p_range',r,2,n(r,2),0,1)
    if i in (261,264):
        for r in rows[1:]:
            for c in range(3,6 if i==261 else 9):
                a.check('significance_symbol',r,c,g.get((r,c)) in ('*','**','***','ns'))
    if i==327:
        for r in rows[1:]:
            a.check('integer_studies',r,2,n(r,2)>0 and n(r,2).is_integer(),n(r,2))
            a.check('grade_symbols',r,8,g[r,8].count('⊕')=={'High':4,'Moderate':3,'Low':2,'Very low':1}.get(g[r,8].split(' ',1)[-1]))
    if i in (331,332):
        for c in [2,4]:
            total=sum(n(r,c) or 0 for r in rows if r>=(22 if i==331 else 4))
            equal('documents',6,c,total,inspect(331)[1][1][6,c])
    if i in (333,334,335,336):
        for r in rows[3:]:
            for c in {333:[2,4],334:[6,15],335:[2,5],336:[2,8]}[i]:
                if n(r,c)==None:continue
                if i==333:a.between('journal_count',r,c,n(r,c),0,516 if c==2 else 572)
                if i==334:a.between('network_links',r,c,n(r,c),0,n(r,c+1))
                if i==335:a.between('fractional_count',r,c+1,n(r,c+1),0,n(r,c))
                if i==336:equal('country_split',r,c,n(r,c),n(r,c+2)+n(r,c+3))
    if i in (404,405,406,407,408,411,428,430,431,437):
        c=7 if i==411 else 10 if i in (428,437) else 9
        for r in rows[2:]:
            interval(r,c,[n(r,j) for j in (c,c+1,c+2)])
            if c==10:a.between('sdi',r,9,n(r,9),0,1)
    if i==431:
        totals={}
        for r in rows[2:]:
            if g[r,7]=='Number':
                key=g[r,1],g[r,3],g[r,8]
                totals.setdefault(key,{})[g[r,4]]=n(r,9)
        for data in totals.values():
            equal('age_sum',1,9,data['0-14 years'],sum(data[k] for k in data if k!='0-14 years'),.0001)
    if i==409:
        for r in rows[2:]:a.check('backtest_pair',r,8,n(r,8)>=0 and n(r,9)>0,n(r,8),n(r,9))
    if i==410:
        source=inspect(409)[1][1]
        for r in rows[2:]:
            pairs=[(source[k,8],source[k,9]) for k in range(3,51) if source[k,6]==g[r,1]]
            assert len(pairs)==12
            for c,v in enumerate([sum(abs(x-y) for x,y in pairs)/12, math.sqrt(sum((x-y)**2 for x,y in pairs)/12),100*sum(abs(x/y-1) for x,y in pairs)/12],2):
                equal('forecast_metric',r,c,n(r,c),v,.005)
    if i==433:
        for r in (3,4,5,6):
            for c in (8,12):interval(r,c,[n(r,j) for j in range(c,c+3)])
        for r in (10,11,12,13):interval(r,9,[n(r,j) for j in (9,12,13)])
    if i==434:
        for r in rows[2:]:
            t=triple(str(g[r,3]).replace('_x000D_',' '))
            if t:
                interval(r,3,t)
                if None not in (n(r,4),n(r,5)):equal('frontier_gap',r,5,n(r,5),t[0]-n(r,4),.01501)
    if i==435:
        for r in rows[3:]:
            for c in (2,3):a.check('cutoff_order',r,c,n(r,c)<n(r,c+2),n(r,c),n(r,c+2))
    if i==436:
        if s==1:equal('declared_rows',10,2,len(set(r for r,c in inspect(436)[1][2]))-2,204*5)
        else:
            for r in rows[2:]:
                for c in (4,5,8,9):a.between('rating_or_percent',r,c,n(r,c),0,5 if c==4 else 100)
    if i in (423,424,425):
        for r in rows[2:]:
            if n(r,2)!=None:a.check('gvif_floor',r,2,n(r,2)>=1,n(r,2))
    if i==459:
        for r in rows[3:]:equal('minors_total',r,10,n(r,10),sum(n(r,c) for c in range(2,10)))
    if i==470:
        for r in rows[2:]:equal('rounded_weight',r,3,n(r,3),n(r,2),.00501)
        equal('population_sum',1,2,sum(n(r,2) for r in rows[2:]),100,.001)
    if i in (471,472,473,475):
        for (r,c),v in g.items():
            t=triple(str(v).replace('，',','))
            if t:interval(r,c,t)
            if i==471 and c==5:a.between('p_range',r,c,n(r,c),0,1)
    if i==474:
        for r in rows[3:]:
            for c in (4,7):
                if n(r,c)!=None:equal('frontier_gap',r,c+2,n(r,c+2),n(r,c)-n(r,c+1))

if __name__=='__main__':Checks().run()
