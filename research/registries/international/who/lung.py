"""Audit spirometry and ACT from the public paper tables only."""
from pathlib import Path
from math import sqrt,pi,lgamma,exp
import csv,re,xml.etree.ElementTree as ET,subprocess

def pval(t,df):
  normal=exp(lgamma((df+1)/2)-lgamma(df/2))/sqrt(df*pi)
  steps=2000
  h=abs(t)/steps
  def density(i):return normal*(1+(i*h)**2/df)**(-(df+1)/2)
  return max(0.,1-2*h/3*sum((1 if i in [0,steps] else 4 if i%2 else 2)*density(i) for i in range(steps+1)))

def contrast(mean,sd,control,csd):
  t=(mean-control)/sqrt((sd**2+csd**2)/10)
  df=9*(sd**2+csd**2)**2/(sd**4+csd**4)
  return [round(a,6) for a in [t,pval(t,18),df,pval(t,df)]]

def get():
  path=Path('scratch/9616827.xml')
  if not path.exists():
    subprocess.run(['curl','-fsSL','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9616827/fullTextXML','-o',path],check=True)
  return ET.parse(path)
def audit():
  assert abs(pval(2.100922,18)-.05)<.00001
  tab=get().findall('.//table-wrap')
  def read(t):
    for tr in t.iter('tr'):
      cells=[''.join(x.itertext()).replace('−','-').replace(' ','').strip() for x in tr.findall('td')]
      if cells and cells[0] in ('FVC(L)','FEV1(L)','FEV1/FVC','FEF(25–75%)'):
        yield cells[0],[[y.strip() for y in s.rstrip('*').split('±')] for s in cells[1:]]
  def unit(v):return .5*10**(-len(v.partition('.')[2]))
  a,b=dict(read(tab[0])),dict(read(tab[1]))
  assert a.keys()==b.keys() and len(a)>=3
  with open('lung.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('measure week arm baseline followup printed_change change_SD difference_of_means maximum_rounding_gap compatibility'.split())
    for k in a:
      for i,arm in enumerate(['control','fucoidan']):
        baseline=a[k][i*4][0]
        for j,w in enumerate([4,12,24]):
          follow=a[k][i*4+j+1][0]
          change,sd=b[k][i*3+j]
          calc=float(follow)-float(baseline)
          bound=sum(unit(x) for x in [baseline,follow,change])
          out.writerow([k,w,arm,baseline,follow,change,sd,round(calc,5),round(bound,5),'outside' if abs(calc-float(change))>bound+1e-10 else 'possible'])
  print('Table 2',contrast(.5,1.1,.1,.1))
  print('Results prose',contrast(.5,1.1,.1,.11))
  print('Rounding extreme',contrast(.55,1.05,.05,.05))
if __name__=='__main__':audit()
