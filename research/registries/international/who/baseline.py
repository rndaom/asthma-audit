"""Compare aggregate categorical margins in PMID 29515802."""
from math import comb,erfc,sqrt
import csv
rows=[
 ('Boys',55,50,.55),
 ('Mother literate',93,92,.75),
 ('Ethnic group white',84,52,.20),
 ('Up to three siblings',68,73,.84),
 ('Parental rhinitis',60,64,.87),
 ('Parental asthma',54,52,.81),
 ('Mould',38,38,.88),
 ('House dust mite',72,72,.96),
 ('Previous ICS',87,91,.33),
 ('Rhinitis with budesonide',36,29,.28),
 ('Treatment failure',10,7,.47)]
def tests(a,b):
  n=94
  total=a+b
  z=abs(a-b)*sqrt(2*n/(total*(2*n-total)))
  mass=lambda k:comb(n,k)*comb(n,total-k)
  weights=[mass(k) for k in range(max(0,total-n),min(n,total)+1)]
  return z*z,erfc(z/sqrt(2)),sum(v for v in weights if v<=mass(a))/sum(weights)
if __name__=='__main__':
  with open('baseline.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('PMID locator row intermittent_of_94 continuous_of_94 reported_p Pearson_chi2 Pearson_p Fisher_two_sided'.split())
    for label,a,b,p in rows:
      out.writerow([29515802,'Results' if label=='Treatment failure' else 'Table 1',label,a,b,p,*tests(a,b)])
