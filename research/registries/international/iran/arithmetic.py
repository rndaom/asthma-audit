from math import sqrt,comb,erfc
import csv

def tests(a,b,n,m):
 hits=a+b
 w=[comb(n,k)*comb(m,hits-k) for k in range(hits+1)]
 fisher=sum(x for x in w if x<=w[a])/sum(w)
 x2=((n+m)*(m*a-n*b)**2)/(hits*(n+m-hits)*n*m)
 return round(fisher,6),round(erfc(sqrt(x2/2)),6)

def run():
 with open('binary-checks.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['PMID','table','outcome','events_A','events_B','n_A','n_B','printed_p','two_sided_Fisher','Pearson_p','denominator_source'])
  for name,a,b,p in [('Salbutamol',16,26,.017),('Prednisolone',1,3,.303),('Outpatient',14,21,.099),('School absent',7,9,.571),('Hospital',0,1,.314)]:
   w.writerow([27790333,3,name,a,b,36,36,p,*tests(a,b,36,36),'printed'])
  for n,m,source in [(35,24,'printed completers, incompatible with failures excluded'),(35,29,'month 1 follow-up'),(37,34,'baseline'),(37,36,'all randomized, missing as no failure')]:
   w.writerow([40205376,2,'Month 3 failures',0,5,n,m,.01,*tests(0,5,n,m),source])
  w.writerow([40205376,2,'Cumulative failures',0,7,37,36,'',*tests(0,7,37,36),'all randomized, missing as no failure'])
 for total in [16,25,33]:
  print(total,total/36,sqrt(total*(36-total)/(36*35)))
 print('placebo first month',[(i,i/36) for i in [26,27]])
 n,k=37,35
 print('max subset shift',14.845*sqrt((n-1)*(n-k)/(k*n)))
 print('implied mean missing two',(37*81.19-35*(84.9-14.9))/2)
 print('pomegranate crude change difference',-1.17-4.16)
if __name__=='__main__':run()
