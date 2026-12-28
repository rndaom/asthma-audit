"""Public-data checks. Run after bounds.py and between.py in the same directory."""
from decimal import Decimal as D, getcontext
import csv,math
getcontext().prec=65
def rows(f):
    with open(f,encoding='utf-8-sig') as src:return list(csv.DictReader(src))
def csvout(path,head,body):
    with open(path,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(head.split('|'))
        w.writerows(body)
def tail(t,df):
    t=D(str(t))
    s=t/(t*t+df).sqrt()
    x=D(0)
    for k in range(df-2,-1,-2):
        x=1+x*(k+1)/(k+2)*(1-s*s)
    return float(1-x*s)
def half(v):return 0.5*10**(-len(v.split('.')[1]))
tests=[]
for k in rows('child-asthma-check.csv'):
    tests.append((k['Table'],k['Measure'],k['Time'],k['Reported t'],k['Reported p']))
pvals='0.008 0.004 0.011 0.012 0.012 0.023 0.012 0.007 0.021 0.032 0.014 0.005 0.011 0.006'.split()
for k,p in zip(rows('paired-bounds.csv'),pvals):
    tests.append((k['Table'],k['Outcome'],k['Arm']+' change',k['Reported t'],p))
def bounds(t):
    a=abs(float(t))
    return tail(a+half(t),128),tail(a-half(t),64)
def feasible(t,p,slack=0):
    lo,hi=bounds(t)
    width=half(p)+slack
    return float(p)+width>=lo and float(p)-width<=hi
def maxmatch(testset):
    owners={}
    def augment(i,seen):
        for j,(_,_,_,_,p) in enumerate(testset):
            if j not in seen and feasible(testset[i][3],p):
                seen.add(j)
                if j not in owners or augment(owners[j],seen):
                    owners[j]=i
                    return True
        return False
    return sum(augment(i,set()) for i in range(len(testset)))
out=[]
for tab,key,arm,t,p in tests:
    lo,hi=bounds(t)
    minnorm=math.erfc((abs(float(t))+half(t))/math.sqrt(2))
    out.append([tab,key,arm,t,p,lo,hi,feasible(t,p),feasible(t,p,.0005),minnorm,float(p)+half(p)<minnorm])
csvout('pairs.csv','Table|Measure|Comparison|Printed t|Printed p|Smallest p df 64-128|Largest p df 64-128|Overlap|Overlap if p within .001|Normal lower bound|Below bound for all df',out)
for z in [out[:32],out[32:],out]:
    print('number, potentially compatible, within .001, below any df',len(z),*(sum(r[i] for r in z) for i in [7,8,10]))
print('Compatible',[(v[1],v[2]) for v in out if v[7]])
print('Max pairs arbitrary reassignment',maxmatch(tests))
print('Max pairs reassign within table',sum(maxmatch([r for r in tests if r[0]==str(t)]) for t in range(3,9)))
print('Max pairs reassign allow p 0.001 to mean <=.001, upper bound', maxmatch(tests)+sum(r[-1]=='0.001' for r in tests))
def flow(m,s,v,w):
    return m*(v-m),64/65*s*(s-w),64/65*s*(s-w)/m-(v-m)
out=[]
for k,r in enumerate([(1.16,.21,2.23,.56),(1.28,.66,2.08,.58),(3.43,1.25,3.56,.78),(1.89,.98,3.05,.54)]):
    m,s,v,w=r
    F=flow(m,s,v,w)
    a=max(m-.005,min((v+.005)/2,m+.005))
    b=max(s-.005,min((w+.005)/2,s+.005))
    lhs=a*(v+.005-a)
    rhs=64/65*b*(b-w-.005)
    out.append([['Combination','Control'][k%2],['Pre','Post'][k//2],*r,*F[:2],lhs,rhs,lhs<rhs,max(0,(rhs-lhs)/(m+.005))])
    if lhs<rhs:print('Flow',r,F,lhs,rhs,'min excess',flow(m-.005,s-.005,v+.005,w+.005)[2])
csvout('flow.csv','Group|Visit|FEV1|SD FEV1|PEF|SD PEF|LHS|RHS|Max LHS rounded|Min RHS rounded|Fails|Conservative minimum excess L',out)
# R=X/Z where Z is the CD8 subset used for a ratio. If 0<=Z<=Y, E(Z²)<=E(ZY).
# Thus sigma_Z² <= z(y-z)+sigma_Z*sigma_Y, z=mean Z and y=mean Y.
# Use conservative rounding to allow more discrepancy than the sample formula.
out=[]
for name,arm,x,y,sy,r,sr in [
('He','Study pre',22.63,21.54,5.18,1.30,.18),('He','Study post',27.47,22.27,5.84,1.74,.23),
('He','Control pre',22.48,22.13,5.36,1.31,.24),('He','Control post',24.08,23.78,5.52,1.43,.32),
('Jin','I pre',33.37,31.77,3.78,1.05,.03),('Jin','I post',36.30,28.00,3.22,1.29,.06),
('Jin','II pre',33.19,31.93,3.27,1.04,.04),('Jin','II post',41.22,23.93,2.99,1.73,.13)]:
    q=(sy+.005)*(sr+.005)
    low=(x-.005-q)/(y+.005)
    high=(x+.005+q)/(y-.005)
    lo=0;hi=y-.005
    for i in range(75):
        delta=(lo+hi)/2
        # For a gap <=delta, z>=y-.005-delta and z*(mean Y-z)<=delta*(y+.005)
        upper=((sy+.005)+math.sqrt((sy+.005)**2+4*delta*(y+.005)))/2
        if (r-.005)*(y-.005-delta)-(sr+.005)*upper>x+.005:lo=delta
        else:hi=delta
    print(name,arm,lo,low,high)
    out.append([name,arm,x,y,sy,r,sr,low,high,r-.005>high or r+.005<low,math.floor(lo*100)/100])
csvout('subset.csv','Paper|Group|CD4|CD8|SD CD8|Ratio|SD ratio|Lower|Upper|Outside|Necessary mean CD8 gap rounded down in percentage points',out)
controls=[]
for k in rows('outcomes.csv'):
    t=abs(float(k['Reported_t']))
    p=float(k['Reported_p'])
    lo=tail(t+.005,118)
    hi=tail(t-.005,58)
    controls.append([k['Item'],t,p,lo,hi,p+.005<lo or p-.005>hi])
csvout('control.csv','He outcome|Reported t|Reported p|Min p|Max p (df 58)|Outside',controls)
print('He comparison',sum(v[-1] for v in controls),'of',len(controls))
