from math import sqrt, exp, log, erfc
from arithmetic import tests
from fetch import fetch
import re,csv
def pool(rows):
 r=s=v=0
 for a,n,c,m in rows:
  r+=a*m/(n+m)
  s+=c*n/(n+m)
  v+=((a+c)*n*m-a*c*(n+m))/(n+m)**2
 se=sqrt(v/(r*s))
 return [round(y,7) for y in (r/s,r/s*exp(-1.96*se),r/s*exp(1.96*se),erfc(abs(log(r/s)/se)/sqrt(2)))]
if __name__=='__main__':
 review=fetch('review','https://pmc.ncbi.nlm.nih.gov/articles/PMC6485984/')
 assert 'nCD003898-CMP-001-04.jpg' in review
 base=[(2,30,7,30),(254,332,278,358),(232,252,245,256)]
 with open('admission.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['comparison','N','RR','lower','upper','P'])
  for key,rows in [('Hossein as extracted',[(11,25,18,25)]),('Analysis 1.4',base+[(11,25,18,25)]),('Without Hossein',base),('Reverse labels stress test',base+[(18,25,11,25)])]:
   print(key,pool(rows))
   w.writerow([key,sum(n+m for a,n,c,m in rows),*pool(rows)])
 print('Fisher and Pearson',tests(11,18,25,25))
