"""Arithmetic checks for Tables 1–3 and 6–8, DOI 10.12998/wjcc.v11.i31.7610.
Run with Python 3.9+ in an empty directory. CSV outputs are overwritten.
"""
import csv
import math

n = 65
def half(x):
    return 0.5 * 10 ** -len(x.split('.')[1])

def p(t, df):
    # Two-sided Student distribution, even degrees of freedom.
    s = t / math.sqrt(df + t*t)
    total = 0
    for j in reversed(range(0, df, 2)):
        total = 1 + total * (j+1)/(j+2) * (1-s*s)
    return 1 - s * total

for name, a, b, c, d, margin in (('Weight',25.3,3.18,26.7,3.89,.05), ('Age',7.86,1.56,8.36,1.28,.005)):
    t = (c-a) / math.sqrt((b*b+d*d)/n)
    low = (c-a-2*margin) / math.sqrt(((b+.005)**2+(d+.005)**2)/n)
    print(name,'t, p, smallest t, upper p with df=64',t,p(t,128),low,p(low,64))

with open('zero-counts.csv','w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['Outcome','Arm','Mean','SD','Table 2 obvious responders','Maximum zeros with sample SD','Maximum zeros with population SD','Minimum sample SD if responders are zeros'])
    for outcome, arm, m, sd, z in (
        ('Cough','Combination',.56,.54,38),
        ('Cough','Control',.97,.47,30),
        ('Nighttime','Combination',1.03,.25,38),
        ('Nighttime','Control',2.89,.98,30)
    ):
        mu = m - .005
        v = (sd + .005)**2
        maxima = [math.floor(n * j*v / (j*v + n*mu**2)) for j in (n-1,n)]
        floor = mu * math.sqrt(n*z/((n-1)*(n-z)))
        w.writerow([outcome,arm,m,sd,z,*maxima,round(floor,6)])

data = """6 CD3+ Combination 44.6 6.34 67.4 4.65 -8.25
6 CD3+ Control 44.7 7.32 58.8 5.63 -2.67
6 CD4+ Combination 29.8 5.56 42.8 5.06 -9.78
6 CD4+ Control 28.3 5.25 38.9 7.48 -8.96
6 CD8+ Combination 33.2 5.21 25.6 4.89 10.6
6 CD8+ Control 32.7 6.18 28.5 5.12 9.78
7 IgA Combination 1.26 0.34 1.84 0.65 -7.23
7 IgA Control 1.27 0.32 1.48 0.63 -9.67
7 IgM Combination 9.08 1.56 11.8 1.06 -6.98
7 IgM Control 9.03 1.25 10.9 1.48 -9.56
8 Thickness Combination 2.16 0.46 0.84 0.65 8.26
8 Thickness Control 2.27 0.22 1.98 0.43 7.64
8 Area Combination 7.08 0.56 3.28 1.26 10.98
8 Area Control 7.03 0.25 4.39 1.68 11.56"""
with open('paired-bounds.csv','w',newline='') as f:
    w = csv.writer(f)
    w.writerow(['Table','Outcome','Arm','Pre mean','Pre SD','Post mean','Post SD','Reported t','Lowest possible abs(t)','Highest possible abs(t)','Outside rounding bounds'])
    for line in data.splitlines():
        fields = line.split()
        a,b,c,d,t = map(float,fields[3:])
        da,db,dc,dd,dt = map(half,fields[3:])
        low = math.sqrt(n)*max(0,abs(a-c)-da-dc)/(b+d+db+dd)
        min_sd = max(0,abs(b-d)-db-dd)
        high = math.sqrt(n)*(abs(a-c)+da+dc)/min_sd if min_sd else math.inf
        flag = abs(t) + dt < low or abs(t) - dt > high
        w.writerow(fields+[round(low,6),round(high,6),flag])
