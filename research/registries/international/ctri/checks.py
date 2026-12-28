from math import comb,sqrt,erfc,exp,log
from audit import rows

def pearson(x,n,y,m):
  p=(x+y)/(n+m)
  return erfc(abs(x/n-y/m)/sqrt(2*p*(1-p)*(1/n+1/m)))

assert len({r['CTRI'] for r in rows('registry')})==957
assert all(r['primary'] and r['WHO_link'].endswith(r['CTRI']) for r in rows('registry'))
assert len(rows('literature'))==46 and len(rows('review'))==27
assert len(rows('crosswalk'))==29
assert {r['paper'] for r in rows('review')}=={r['publication_ID'] for r in rows('registry') if r['publication_ID']}
assert all(r['US_primary'] for r in rows('crosswalk'))
se=sqrt(1/9+1/16-2/37)
print('SMART RR and CI',9/16,[(9/16)*exp(s*1.96*se) for s in (-1,1)])
print('SMART Pearson',pearson(9,37,16,37))
tail=sum(comb(25,k)*comb(49,37-k) for k in range(10))/comb(74,37)
print('SMART Fisher lower and doubled',tail,2*tail)
print('ACT differences and p',47/73-33/66,pearson(47,73,33,66))
print('CACT p',pearson(117,125,115,125))
print('Telemedicine normal benchmarks',[erfc(abs(x)/sqrt(2)/(1.4/3.92)) for x in (-.35,-.6)])
print('Yoga crude difference and change contrast',21.45-15.65,(21.45-12.90)-(15.65-9.90))
print('AB14001 risk presentation',.43/.62,1-.71)
