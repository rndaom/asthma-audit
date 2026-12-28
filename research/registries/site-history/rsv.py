"""Check first-episode incidence and interval rounding under the posted plan, using aggregate counts."""
from math import exp, lgamma, log, fsum
from xml.etree import ElementTree as ET
import csv
import json
from documents import base

def cdf(k,mean):
  return fsum(exp(i*log(mean)-mean-lgamma(i+1)) for i in range(k+1))

def solve(k,prob):
  lo,hi=0,2*(k+30)
  for _ in range(60):
    mean=(lo+hi)/2
    if cdf(k,mean)>prob:
      lo=mean
    else:
      hi=mean
  return (lo+hi)/2

def main():
  old=ET.parse(base/'trec/2019-05/NCT01995175.xml').findall('clinical_results/outcome_list/outcome')
  new=json.loads((base/'NCT01995175.json').read_bytes())['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
  with open('rsv.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('result_index case count_2019 rate_per_100py CI_low CI_high compatible_person_years_min compatible_person_years_max'.split())
    for index,label,position in [(1,'first RSV respiratory illness',0),(3,'WHO lower tract',0),(3,'WHO severe lower tract',1)]:
      count=int(old[index-1].findall('measure//measurement')[position].get('value'))
      measure=new[index-1]['classes'][position]['categories'][0]['measurements'][0]
      rates=[float(measure[k]) for k in ['value','lowerLimit','upperLimit']]
      means=[count,solve(count-1,.975),solve(count,.025)]
      lower=max(100*m/(r+.005) for m,r in zip(means,rates))
      upper=min(100*m/(r-.005) for m,r in zip(means,rates))
      assert 0<lower<upper<2*2401
      w.writerow([index,label,count,*rates,round(lower,3),round(upper,3)])

if __name__=='__main__':
  main()
