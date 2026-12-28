"""Look for unrounded rates and standard errors explaining the printed unadjusted ratios."""
import csv
import math
from pathlib import Path
from statistics import NormalDist

HERE=Path(__file__).resolve().parent
Z=NormalDist().inv_cdf(0.975)


def feasible(row):
    # Set x=-log(rate ratio)>0 and y=SE(log ratio)>0. The interval endpoints
    # and two-sided p impose simultaneous linear inequalities on x and y.
    a,b,r,l,u=(float(row[t]) for t in ('inh_mean','orl_mean','table5_unadj_irr',
                                        'table5_ci_lo','table5_ci_hi'))
    sa,sb=(float(row[t]) for t in ('inh_se','orl_se'))
    half=.005
    lo=max(r-half,(a-half)/(b+half))
    hi=min(r+half,(a+half)/(b-half))
    if not 0<lo<hi<1:
        raise ValueError('Expected overlapping ratios strictly below one')
    xmin,xmax=-math.log(hi),-math.log(lo)
    lower=[(-1/Z,-math.log(l+half)/Z),(1/Z,math.log(u-half)/Z),(0.,0.)]
    upper=[(-1/Z,-math.log(l-half)/Z),(1/Z,math.log(u+half)/Z)]
    p=row['table5_p'].strip()
    if p.startswith('<'):
        upper.append((1/NormalDist().inv_cdf(1-float(p[1:])/2),0))
    else:
        lower.append((1/NormalDist().inv_cdf(1-(float(p)-.00005)/2),0))
        upper.append((1/NormalDist().inv_cdf(1-(float(p)+.00005)/2),0))
    for m,c in lower:
        for n,d in upper:
            if m==n:
                if c>d:
                    return None
            elif m>n:
                xmax=min(xmax,(d-c)/(m-n))
            else:
                xmin=max(xmin,(d-c)/(m-n))
    if xmax<=xmin:
        return None
    # Construct a witness. Allow a covariance between log rates because their
    # fitted models may share parameters. Never equate a witness with an estimate.
    for k in [50,*range(1,100)]:
        x=xmin+(xmax-xmin)*k/100
        ylo=max(m*x+c for m,c in lower)
        yhi=min(m*x+c for m,c in upper)
        if yhi<=ylo:
            continue
        y=(ylo+yhi)/2
        q=math.exp(-x)
        B=(max(b-half,(a-half)/q)+min(b+half,(a+half)/q))/2
        A=B*q
        SL,SH=max(.000001,sa-half)/A,(sa+half)/A
        TL,TH=max(.000001,sb-half)/B,(sb+half)/B
        # Prefer an independent example whenever the rounding envelopes permit it.
        y0=max(ylo,math.hypot(SL,TL))
        y1=min(yhi,math.hypot(SH,TH))
        if y0<y1:
            y=(y0+y1)/2
        smin=max(SL,y-TH,TL-y)
        smax=min(SH,y+TH)
        if smin>=smax:
            continue
        s=(smin+smax)/2
        t=(max(TL,abs(y-s))+min(TH,y+s))/2
        if y0<y1:
            i,j=0.,1.
            for _ in range(60):
                w=(i+j)/2
                s=SL+w*(SH-SL)
                t=TL+w*(TH-TL)
                if math.hypot(s,t)<y:
                    i=w
                else:
                    j=w
            corr=0.
        else:
            corr=(s*s+t*t-y*y)/(2*s*t)
        if not -1<corr<1:
            continue
        se=math.sqrt(s*s+t*t-2*s*t*corr)
        pv=math.erfc(x/se/math.sqrt(2))
        checks=((A,a),(B,b),(s*A,sa),(t*B,sb),(q,r),(q*math.exp(-Z*se),l),(q*math.exp(Z*se),u))
        if not all(abs(calc-printed)<half for calc,printed in checks):
            raise ArithmeticError('Rounding witness failed')
        if not (pv<float(p[1:]) if p.startswith('<') else abs(pv-float(p))<.00005):
            raise ArithmeticError('Probability verification failed')
        return [A,B,s*A,t*B,corr,q,q*math.exp(-Z*se),q*math.exp(Z*se),pv]
    raise ArithmeticError('Interval overlap only. No point found on this search grid.')


if __name__=='__main__':
    with (HERE/'s003_audit.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    with (HERE/'joint_examples.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('row stratum result inh_mean orl_mean inh_se orl_se assumed_log_corr irr lower upper p'.split())
        for r in rows:
            result=feasible(r)
            w.writerow([r['row'],r['stratum'],'example' if result else 'no_overlap',
                        *([format(x,'.12g') for x in result] if result else ['']*9)])
