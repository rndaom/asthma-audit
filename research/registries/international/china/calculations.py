"""Aggregate calculations from the table locators in README.md."""
import csv
from math import exp, sqrt, erfc, log, comb

def rr(a,n,c,m):
  v=a*m/(n*c)
  h=1.96*sqrt(1/a-1/n+1/c-1/m)
  return v,v*exp(-h),v*exp(h)

def pearson(a,n,c,m):
  x=(a*m-c*n)**2*(n+m)/(n*m*(a+c)*(n+m-a-c))
  return x,erfc(sqrt(x/2))

def mh(rows):
  r=sum(a*m/(m+n) for a,n,c,m in rows)
  s=sum(c*n/(m+n) for a,n,c,m in rows)
  h=1.96*sqrt(sum(((a+c)*n*m-a*c*(n+m))/(n+m)**2 for a,n,c,m in rows)/(r*s))
  return r/s,r/s*exp(-h),r/s*exp(h)

tang=(59,128,95,127)
long=(44,90,79,90)
reverse=(59,154,69,101)
assert tuple(round(v,3) for v in rr(*reverse))==(.561,.441,.713)
assert round(pearson(*tang)[0],2)==21.97
small=[(2,6,2,3),(.5,11,2.5,4)]
rows=[]
for study,counts in [('Tang',tang),('Tang reverse',reverse),('Long',long)]:
  rows.append([study,'RR',*rr(*counts)])
for label,extra in [('all',[tang,long]),('without Tang',[long]),('without Long',[tang])]:
  rows.append([label,'MH fixed RR',*mh(small+extra)])
for label,counts in [('Tang',tang),('Loki zupa',(0,83,5,80)),('Recurrence',(2,40,19,55)),('Recurrence adverse bound',(6,44,19,66)),('Abnormal examination reported',(13,83,4,80)),('Abnormal examination conjectured',(3,83,4,80))]:
  x,p=pearson(*counts)
  rows.extend([[label,'Pearson chi-square',x],[label,'Pearson p',p]])
rows.append(['Loki zupa','Fisher probability ordered p',comb(80,5)/comb(163,5)])
for label,a,n,c,m in [('Recurrence',2,40,19,55),('Recurrence adverse bound',6,44,19,66)]:
  h=1.96*sqrt(a/n*(1-a/n)/n+c/m*(1-c/m)/m)
  rows.append([label,'risk difference',a/n-c/m,a/n-c/m-h,a/n-c/m+h])
for label,a,c in [('RIS exacerbations',6,24),('RIS outpatient visits',2,10)]:
  value=(a/11)/(c/9)
  h=1.96*sqrt(1/a+1/c)
  rows.append([label,'equal time Poisson rate ratio',value,value*exp(-h),value*exp(h)])
with open('calculations.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['comparison','metric','value','lower95','upper95'])
  for row in rows:
    w.writerow(row+['']*(5-len(row)))

# PMID 28050193, z and p columns as printed in Tables 2–4.
tests=[
 ('activity',2.446,.014),('symptoms',2.382,.037),('emotion',2.667,.008),('environment',1.219,.223),('overall',2.244,.049),
 ('FEV1',2.442,.015),('PEFR',2.525,.012),('FEV1/FVC',2.162,.031),('IgG',2.459,.014),('IgE',3.655,.000),('ICAM-1',4.462,.000),('IL-4',2.529,.011),('IFN-gamma',1.126,.260),('MMP-9',5.092,.000),
 ('daytime',2.589,.010),('nighttime',1.831,.067),('awakenings',1.355,1.175),('symptom-free',4.072,.000),('rescue-free',4.679,.000),('inhaled steroid',1.610,.108)]
with open('z-check.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['PMID','table','outcome','z','printed_p','normal_p','flag'])
  for i,(name,z,p) in enumerate(tests):
    prob=erfc(z/sqrt(2))
    w.writerow([28050193,2+(i>=5)+(i>=14),name,z,'%.3f'%p,prob,abs(prob-p)>.001])
