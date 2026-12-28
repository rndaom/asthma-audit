from link import *
import math
def values():
  z=1.96
  for x,n in [(37,107)]:
    p=x/n
    c=(p+z*z/(2*n))/(1+z*z/n)
    d=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/(1+z*z/n)
    print('TERESA Wilson',*[round(100*t,1) for t in (p,c-d,c+d)])
  for a,b,c,d in [(23,34,32,20),(29,26,30,22)]:
    chi=(a+b+c+d)*(a*d-b*c)**2/((a+b)*(a+c)*(b+d)*(c+d))
    print('REACH chi-square',chi,math.erfc(math.sqrt(chi/2)))
  print('REACH rhinitis',24/57,26/52,24/59,26/59)
  print('PROSPECT',306-74,306-285,125+160,.17-.04)
  print('ABC risk difference',15/151-27/151)
  print('CSJ117',math.hypot(.0445,.0309),math.hypot(.0445/6,.0309/math.sqrt(75)),(.229-.016)/3.92)
  print('Dupilumab',37/376,5/376,.25/1.48)
  print('Cough LS',-5.767+3.480,2*(-5.767)+4.6)
  print('Asthma control',244/454)
def verify():
  rows=list(csv.DictReader(open('umin.csv')))
  assert len({r['ID'] for r in rows})==len(rows)==532
  papers=set(p for r in rows for k in ['literature_PMIDs','registry_PMIDs'] for p in r[k].split('|') if p)
  abstract={p for p,t,a in globals()['papers']()}
  assert papers<=abstract
  print('publication candidates',len(papers))
  us={r['NCT']:r for r in csv.DictReader(open('../../inventory.csv'))}
  assert all(x['NCT_mention']==x['NCT_in_inventory'] for x in rows)
  print('NCT matches',sum(bool(x['NCT_mention']) for x in rows))
  print('Japanese trial links',Counter(x['publication'] for x in rows if x['literature_PMIDs'] or x['registry_PMIDs']))
  for name in Path('.').glob('*.csv'):
    reader=csv.reader(name.open())
    n=len(next(reader))
    assert all(len(r)==n for r in reader),name
if __name__=='__main__':values();verify()

def pearson(r,n):
  # Under zero correlation the density on [-1,1] is proportional to (1-r²)^((n-4)/2).
  def integral(a):
    step=(1-a)/4000
    return step*sum((1-(a+step*(i+.5))**2)**((n-4)/2) for i in range(4000))
  return integral(r)/integral(0)
if __name__=='__main__':
  for r,n in [(.784,23),(.313,23),(.34,23),(.374,21),(.515,21),(.501,21),(.313,44)]:
    print(r,n,pearson(r,n))
