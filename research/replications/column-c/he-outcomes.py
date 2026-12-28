"""He et al. Tables I to V. Python standard library."""
import math as m
from statistics import NormalDist
from decimal import Decimal as D,getcontext
import csv
getcontext().prec=60
n=60
def two(a,b):
 k=a+b
 chi=(a-b)**2*(1/k+1/(2*n-k))
 w=[m.comb(n,i)*m.comb(n,k-i) for i in range(k+1)]
 return chi,m.erfc(m.sqrt(chi/2)),sum(x for x in w if x<=w[a])/sum(w)
def ci(a,b):
 z=NormalDist().inv_cdf(.975)
 def limits(p):
  c=(p+z*z/(2*n))/(1+z*z/n)
  delta=z*m.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
  return c-delta,c+delta
 a,b=a/n,b/n
 l,h=limits(a)
 lo,hi=limits(b)
 return a-b,a-b-m.hypot(a-l,hi-b),a-b+m.hypot(h-a,b-lo)
def tp(t):
 t=D(str(t))
 f=2*n-2
 s=t/(t*t+f).sqrt()
 a=D(0)
 for i in reversed(range(0,f,2)):a=1+(1-s*s)*a*(i+1)/(i+2)
 return float(1-a*s)
for a,b in [(56,47),(55,47),(56,48),(9,7),(45,41),(28,20),(33,32),(31,34),(21,20),(8,6)]:
 print(a,b,*two(a,b),ci(a,b))
a=[28,17,11,4]
b=[20,21,6,13]
chi=sum((x-y)**2/(x+y) for x,y in zip(a,b))
print(chi,m.erfc(m.sqrt(chi/2))+m.sqrt(2*chi/m.pi)*m.exp(-chi/2))
data="""Age 6.43 3.78 6.39 3.82 .06 .94
Duration 3.94 1.06 3.87 1.12 .35 .73
TNF_before 27.32 10.46 27.90 11.02 .30 .77
TNF_after 12.18 3.25 17.40 4.55 7.23 .00
CRP_before 41.35 10.62 40.92 11.03 .22 .83
CRP_after 20.81 9.48 25.26 9.13 2.81 .00
IL6_before 12.74 4.51 12.25 3.86 .64 .52
IL6_after 5.78 1.40 7.95 2.12 6.62 .00
CD3_before 42.72 8.84 42.59 8.46 .08 .93
CD3_after 48.60 7.79 44.27 8.03 3.02 .00
CD4_before 22.63 6.72 22.48 6.50 .12 .93
CD4_after 27.47 7.16 24.08 6.23 2.77 .00
CD8_before 21.54 5.18 22.13 5.36 .61 .54
CD8_after 22.27 5.84 23.78 5.52 1.46 .15
Ratio_before 1.30 .18 1.31 .24 .26 .80
Ratio_after 1.74 .23 1.43 .32 6.10 .00"""
with open('outcomes.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow('Item Study_mean Study_SD Control_mean Control_SD Reported_t Reported_p Recalculated_t Minimum_t Maximum_t Outside_t_bounds Recalculated_p Minimum_p Maximum_p Outside_p_bounds'.split())
 for line in data.splitlines():
  item,*args=line.split()
  a,s,b,r,t,p=map(float,args)
  calc=lambda d:max(0,abs(a-b)+2*d)*m.sqrt(n)/m.hypot(s-d,r-d)
  lo,mid,hi=map(calc,[-.005,0,.005])
  w.writerow([item,*args,mid,lo,hi,t<lo-.005 or t>hi+.005,tp(mid),tp(hi),tp(lo),p<tp(hi)-.005 or p>tp(lo)+.005])
