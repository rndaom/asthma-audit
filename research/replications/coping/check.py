"""Arithmetic audit of PMC12449406 Tables 1–4. No participant records required."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import exp, lgamma, log, log1p, sqrt
from itertools import product
import csv
import re
import sys

HERE = Path(__file__).resolve().parent


def beta_fraction(a,b,x):
    # Continued fraction for the incomplete beta on its rapidly converging side.
    c,d = 1.,1/(1-(a+b)*x/(a+1))
    result = d
    for j in range(1,501):
        h = a+2*j
        for z in (j*(b-j)*x/((h-1)*h), -(a+j)*(a+b+j)*x/(h*(h+1))):
            c = 1+z/c
            d = 1/(1+z*d)
            result *= c*d
        if abs(c*d-1)<1e-14:
            return result
    raise ArithmeticError('Beta fraction did not converge')


def ibeta(a,b,x):
    if x in (0,1):
        return x
    scale = exp(lgamma(a+b)-lgamma(a)-lgamma(b)+a*log(x)+b*log1p(-x))
    if x < (a+1)/(a+b+2):
        return scale*beta_fraction(a,b,x)/a
    return 1-scale*beta_fraction(b,a,1-x)/b


def pval(t,df):
    return ibeta(df/2,.5,df/(df+t*t))


def critical(df):
    lo,hi = 0.,20.
    for _ in range(60):
        t = (lo+hi)/2
        if pval(t,df)>.05:
            lo = t
        else:
            hi = t
    return (lo+hi)/2


def interval(s):
    h = .5*10**(-len(s.partition('.')[2]))
    return float(s)-h,float(s)+h


def span(xs):
    xs = list(xs)
    return min(xs),max(xs)


def overlaps(x,y):
    return x[0] <= y[1]+1e-12 and y[0] <= x[1]+1e-12


def tables(path):
    root = ET.parse(path)
    assert root.find(".//article-id[@pub-id-type='pmid']").text == '40524057'
    return {int(t.get('id')[3:]):[[' '.join(''.join(e.itertext()).replace('−','-').split())
           for e in row] for row in t.findall('.//tr')] for t in root.findall('.//table-wrap')}


def sd(cell,n,drop):
    # Bound any subset SD after dropping up to three observations, without imputing data.
    m = n-drop
    if '±' in cell:
        mean,s,low,high = map(float,re.findall(r'[0-9.]+',cell))
        maxdev = max(mean-low,high-mean)+.005
        removed_ss = drop*maxdev**2*n/m
        return s,(sqrt(max(0,(n-1)*(s-.005)**2-removed_ss)/(m-1)),
                  sqrt((n-1)*(s+.005)**2/(m-1)))
    hits = int(cell.split()[0])
    def binary(k,total):
        return sqrt(k*(total-k)/(total*(total-1)))
    return binary(hits,n),span(binary(k,m) for k in range(hits-drop,hits+1))


def fit(n,k,f):
    return k*f/(n-k-1+k*f),1-(n-1)/(n-1+k*(f-1))


def main(path):
    tab = tables(path)
    n = int(re.search(r'\d+',tab[1][0][1])[0])
    for j in (1,2,3):
        for r in tab[j][1:]:
            if len(r)==2 and (m:=re.fullmatch(r'(\d+) \(([\d.]+)\)',r[1])):
                rate = 100*int(m[1])/n
                if not overlaps(interval(m[2]),(rate,rate)):
                    print('Percentage mismatch',j,r,rate)
    # Table 4 row number to descriptive table and row number, including header at zero.
    links = {2:(3,2),3:(3,3),6:(3,2),7:(3,3),8:(1,1),10:(1,7),12:(1,10),13:(1,11),
             15:(1,14),17:(1,16),18:(1,17),20:(1,21),21:(1,22),23:(1,25),25:(2,3),
             26:(2,4),27:(2,5),29:(2,13),31:(2,16),32:None,34:(2,23),36:(2,26)}
    models = {1:[],2:[]}
    for i,r in enumerate(tab[4][1:],1):
        if r[0].startswith('Model'):
            model = int(r[0][6])
        elif len(r)==6:
            models[model].append(i)
    assert set(links)==set(models[1]+models[2])
    # Separate checks on possible relabelling and the largest possible indicator SD.
    y = sd(tab[3][4][1],n,0)[0]
    for r in (10,11):
        cell = tab[1][r][1]
        hits = int(cell.split()[0])
        x = sd(cell,n,0)[0]
        print('education n, SE floor, beta for secondary and high B',hits,
              y*sqrt((1-.569)*(1/hits+1/401)),-.67*x/y,.31*x/y)
    print('largest binary beta at B=.326',.326*sqrt(n/(n-1)/4)/y)
    for t in (1.918,2.817):
        print('two-sided p for t',t,span(pval(t,d) for d in range(476,480)))
    print('p from positive coping CI',pval(critical(479)*.191/.063,479))
    print('hospital visits implied SD if beta and B taken literally',.2*y/.502)
    with (HERE/'summary.csv').open('w',newline='') as out:
        w = csv.writer(out,lineterminator='\n')
        w.writerow('model row term B lower upper beta t p df sd_x beta_from_B_n500 beta_possible_n497_500 B_from_beta SE_from_t lower_from_t upper_from_t t_from_width p_from_t checks'.split())
        for model,indices in models.items():
            k = len(indices)
            df = n-k-1
            q = critical(df)
            adj,f = re.findall(r'\d+\.\d+',tab[4][indices[-1]+1][1])[:2]
            compatible = [m for m in range(k+2,n+1)
                          if overlaps(interval(adj),span(fit(m,k,v)[1] for v in interval(f)))]
            print('model, slopes, F, R2, adjusted, p, compatible n',model,k,f,*fit(n,k,float(f)),
                  ibeta(df/2,k/2,df/(df+k*float(f))),compatible)
            for i in indices:
                label,b,ci,beta,t,p = [s.replace(' ','') if j else s for j,s in enumerate(tab[4][i])]
                p = p.rstrip('*')
                if label=='Yes':
                    label = tab[4][i-1][0].split(' (ref')[0]
                l,u = ci.split(',')
                B,L,U,T = map(float,[b,l,u,t])
                se = abs(B/T)
                checks = []
                if L>U: checks.append('reversed CI')
                if B*T<0: checks.append('sign')
                if not overlaps(interval(b),span((x+y)/2 for x,y in product(interval(l),interval(u)))):
                    checks.append('midpoint')
                if not overlaps(span(abs(x/y) for x,y in product(interval(b),interval(t))),
                                span(abs(x-y)/(2*q) for x,y in product(interval(l),interval(u)))):
                    checks.append('CI width')
                target = (0,float(p[1:])) if p.startswith('<') else interval(p)
                if not overlaps(target,span(pval(x,df) for x in interval(t))):
                    checks.append('p')
                sx,bcalc,brange,bfrom = ('',)*4
                if links[i]:
                    j,r = links[i]
                    def one(drop):
                        x,xi = sd(tab[j][r][1],n,drop)
                        y,yi = sd(tab[3][4][1],n,drop)
                        return x,y,span(a*c/d for a,c,d in product(interval(b),xi,yi))
                    sx,sy,bounds = one(0)
                    bcalc = B*sx/sy
                    bfrom = float(beta)*sy/sx
                    allbounds = span(v for drop in range(4) for v in one(drop)[2])
                    brange = ' to '.join(f'{v:.6f}' for v in allbounds)
                    if not overlaps(interval(beta),bounds):
                        checks.append('beta' if not overlaps(interval(beta),allbounds) else 'beta at 500')
                else:
                    checks.append('SD unavailable')
                values = [model,i,label,b,l,u,beta,t,p,df,sx,bcalc,brange,bfrom,se,B-q*se,B+q*se,
                          2*q*B/abs(U-L),pval(T,df),' | '.join(checks) or 'compatible']
                w.writerow([f'{x:.8g}' if isinstance(x,float) else x for x in values])


if __name__=='__main__':
    assert abs(pval(1,1)-.5)<1e-12 and abs(critical(10)-2.228138852)<1e-8
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parents[2]/'.local'/'pmc12449406.xml')
