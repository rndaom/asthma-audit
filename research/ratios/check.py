"""Aggregate values only. Run with Python 3.10 or later in a fresh directory."""
import csv
import math

# PubMed Central ID, table, arm, time, n, CD4 mean, CD8 mean, CD8 SD, ratio mean and SD
data = """5245138 I Observation Before 44 21.6 22.5 4.2 0.9 0.2
5245138 I Observation After 44 26.7 16.7 3.5 1.6 0.3
5245138 I Control Before 42 22.2 21.7 4.3 1.0 0.3
5245138 I Control After 42 24.3 18.3 3.6 1.3 0.4
9378375 II Asthma Single 49 49.37 32.14 4.35 1.54 0.33
9378375 II Recurrent-infection Single 31 52.33 30.68 5.22 1.68 0.46
9378375 II Control Single 40 43.32 35.76 5.15 1.25 0.34
12433292 2 Control Before 30 33.24 34.20 3.26 0.98 0.17
12433292 2 Control After 30 39.86 29.65 3.72 1.36 0.22
12433292 2 Experimental Before 30 33.61 33.76 4.08 1.01 0.22
12433292 2 Experimental After 30 44.99 23.01 3.81 2.01 0.51"""

with open('compatibility.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow('PMCID Table Group Time N CD4 CD8 SD8 Ratio SDRatio Gap MaxGap MinGapRounding MaxAllowedRounding Classification'.split())
    for s in data.splitlines():
        pmc,table,arm,time,n,*vals=s.split()
        x,y,sy,r,sr=map(float,vals)
        n=int(n)
        h=.05 if pmc=='5245138' else .005
        gap=abs(x-y*r)
        bound=(n-1)/n*sy*sr
        lo=max(0,(y-h)*(r-h)-(x+h),(x-h)-(y+h)*(r+h))
        hi=(n-1)/n*(sy+h)*(sr+h)
        status='incompatible' if lo>hi else 'possible after rounding' if gap>bound else 'passes at printed precision'
        w.writerow(['PMC'+pmc,table,arm,time,n,*vals,*[round(t,7) for t in (gap,bound,lo,hi)],status])

# Diao et al. Tables I-III. Each row contains two group summaries and reported statistics.
diao="""I CD3 Before 42.6 5.7 40.5 6.0 .123 .967
I CD3 After 32.4 4.3 35.6 4.4 3.639 .037
I CD4 Before 21.6 3.8 22.2 3.9 .152 .923
I CD4 After 26.7 3.2 24.3 3.3 3.957 .034
I CD8 Before 22.5 4.2 21.7 4.3 .163 .867
I CD8 After 16.7 3.5 18.3 3.6 4.521 .030
I CD4/CD8 Before .9 .2 1.0 .3 .201 .824
I CD4/CD8 After 1.6 .3 1.3 .4 4.321 .032
II IL2 Before 35.6 7.2 37.5 7.5 .263 .857
II IL2 After 54.8 6.9 46.3 7.0 3.754 .035
II IL4 Before 32.7 5.6 31.8 5.5 .246 .862
II IL4 After 16.9 3.7 25.5 3.9 4.203 .030
II IL6 Before 24.5 3.6 23.2 3.5 .221 .896
II IL6 After 15.8 3.2 17.9 3.4 4.316 .028
II IFN-gamma Before 16.5 4.3 17.2 4.5 .320 .763
II IFN-gamma After 21.3 5.2 19.6 4.8 4.285 .030
III VT/kg Before 8.2 1.3 8.3 1.4 .326 .649
III VT/kg After 10.5 1.6 9.2 1.7 3.864 .033
III t-PTEF/t-E Before 36.4 6.3 37.2 6.5 .345 .603
III t-PTEF/t-E After 45.7 6.6 42.3 6.7 4.326 .028
III MTIF/MTEF Before .8 .2 .9 .3 .332 .653
III MTIF/MTEF After 1.3 .4 1.0 .4 4.128 .030
III TEF75/PTEF Before 56.9 7.6 57.8 7.4 .376 .597
III TEF75/PTEF After 68.5 8.0 62.3 8.2 4.649 .023"""

def pvalue(t,df):
    # Two-sided Student t via Simpson integration with x = sqrt(df) tan(angle).
    n=2000
    step=math.atan2(math.sqrt(df),t)/n
    c=2*math.exp(math.lgamma((df+1)/2)-math.lgamma(df/2))/math.sqrt(math.pi)
    return c*step/3*sum((1 if i==n else 2 if i%2==0 else 4)*math.sin(i*step)**(df-1) for i in range(1,n+1))

def test(diff,s1,s2,welch):
    a,b=s1*s1/44,s2*s2/42
    if welch:
        df=(a+b)**2/(a*a/43+b*b/41)
        return diff/math.sqrt(a+b),df
    return diff/math.sqrt((43*s1*s1+41*s2*s2)/84*(1/44+1/42)),84

with open('diao-tests.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow('Table Outcome Time ObservationMean SD1 ControlMean SD2 PublishedT PublishedP PooledT PooledP WelchT WelchP MinT MaxT IncompatibleT PfromPublishedT IncompatiblePfromPublishedT'.split())
    for s in diao.splitlines():
        f=s.split()
        x,a,y,b,t,p=map(float,f[3:])
        diff=abs(x-y)
        m,d=test(diff,a,b,False)
        v,g=test(diff,a,b,True)
        low=min(test(max(0,diff-.1),a+.05,b+.05,z)[0] for z in (True,False))
        high=max(test(diff+.1,a-.05,b-.05,z)[0] for z in (True,False))
        flag=t+.0005<low or t-.0005>high
        pflag=p+.0005<pvalue(t+.0005,84) or p-.0005>pvalue(t-.0005,84)
        w.writerow(f+[format(i,".10g") for i in (m,pvalue(m,d),v,pvalue(v,g),low,high)]+[flag,round(pvalue(t,84),10),pflag])
print('Post IFN-gamma pooled p bounds',pvalue(test(1.8,5.15,4.75,False)[0],84),pvalue(test(1.6,5.25,4.85,False)[0],84))
print('Post IFN-gamma minimum Welch p bound',pvalue(test(1.8,5.15,4.75,True)[0],84))
chi=(40*11-4*31)**2*86/(44*42*71*15)
print('Table IV chi-square and p',chi,math.erfc(math.sqrt(chi/2)))
print('Fisher exact two sided',sum(math.comb(44,k)*math.comb(42,15-k) for k in range(16) if math.comb(44,k)*math.comb(42,15-k)<=math.comb(44,4)*math.comb(42,11))/math.comb(86,15))
