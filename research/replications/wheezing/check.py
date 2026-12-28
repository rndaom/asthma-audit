"""Reconstruct the aggregate calculations in PMID 40842803, Tables 4–10."""
from math import sqrt
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'abstracts'/'probabilities'))
from distributions import tail

N=385
sex=[206,179]
env=[(51.57,3.31),(51.08,3.36)]
acq=[(21.57,4.06),(22.41,4.56)]

def pooled(groups):
    mean=sum(n*x for n,(x,sd) in zip(sex,groups))/N
    return sqrt(sum((n-1)*sd**2+n*(x-mean)**2 for n,(x,sd) in zip(sex,groups))/(N-1))

def limits(groups):
    # Each entry is a mean or sample SD rounded to .01. The two means stay ordered.
    values=[pooled([(x+a,s+b),(y+c,v+d)])
            for (x,s),(y,v) in [groups]
            for a,b,c,d in product([-.005,.005],repeat=4)]
    return min(values),max(values)

def chisq(rows):
    cols=[sum(x) for x in zip(*rows)]
    assert [sum(row) for row in rows]==[107,176,102] and sum(cols)==N
    chi=sum((obs-sum(row)*col/N)**2/(sum(row)*col/N)
            for row in rows for obs,col in zip(row,cols))
    return cols,chi,tail('chi',chi,6)

def check():
    # Table 4, Pearson r. Table 5, independent t-test.
    r=.131
    print('Pearson P',tail('t',r*sqrt((N-2)/(1-r*r)),N-2))
    for t in [1.422,1.924]:
        p=tail('t',t,N-2)
        print('t',t,'one- and two-sided',p/2,p)
    for lower,upper,g in [(-.0215,.741,env),(-1.298,.398,acq)]:
        difference=g[0][0]-g[1][0]
        print('95% interval midpoint vs difference', (lower+upper)/2,difference)
        assert abs((lower+upper)/2-difference)>.011
    for f in [.626,.860]:
        print('Table 8 F and eta squared',f,3*f/(3*f+381))
    # Table 9, the unstandardized slope times the ratio of standard deviations.
    ex,ey=limits(env),limits(acq)
    print('SDs',ex,ey)
    beta=(.1645*ex[0]/ey[1],.1655*ex[1]/ey[0])
    print('absolute standardized environment coefficient',beta)
    assert beta[0]>.1205
    # For ordinary least squares, R^2 = sum of beta_j * cor(X_j, Y).
    # Bound each unknown correlation by R, the multiple correlation.
    b=.1155+.1105+.1405+.1705+.1305
    c=.1195*.1305
    upper=((b+sqrt(b*b-4*c))/2)**2
    max_se=.1155*.2105/.6295
    lower=1-(N-7)*max_se**2
    print('R2 upper from six betas and Table 4',upper,'lower from age SE',lower)
    assert upper<lower
    # Gender as a binary predictor. Bound its absolute point-biserial correlation.
    rg=.85*sqrt(206*179/(N*(N-1)))/ey[0]
    b-=.1105
    tight=((b+sqrt(b*b-4*(c-.1105*rg)))/2)**2
    print('gender correlation upper',rg,'tighter R2 upper',tight)
    # Check both directions in case Table 4 used a reversed scale.
    reverse=((b+sqrt(b*b+4*(.1205*.1315+.1105*rg)))/2)**2
    print('R2 upper allowing opposite sign for environmental score',reverse)
    assert tight<reverse<lower
    education=[[27,43,27,10],[47,63,48,18],[17,36,35,14]]
    fuel=[[46,36,18],[65,84,26],[42,39,18]]
    full=[row+[total-sum(row)] for row,total in zip(fuel,[107,176,102])]
    for name,rows,reported in [('education',education,6.11),('cooking fuel',full,12.9)]:
        cols,chi,p=chisq(rows)
        print(name,cols,'computed chi and P',chi,p,'P for printed chi',tail('chi',reported,6))
    assert chisq(education)[0]==[91,142,110,42]
    assert chisq(full)[0]==[153,159,62,11]

if __name__=='__main__':
    check()
