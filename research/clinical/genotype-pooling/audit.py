"""Check aggregate genotype arithmetic and unadjusted odds-ratio pooling."""
import csv
from math import exp, log, erfc, sqrt, pi, fsum
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTRASTS = ['ALL', 'DOM', 'REC', 'HOM', 'HET']


def read(file):
  with (HERE / file).open() as f:
    return list(csv.DictReader(f))


def group(rows, key):
  if key in ('AT', 'AUD', 'CT', 'CPD'):
    return [r for r in rows if r['section'] == key]
  targets = {'Asthma':['Asthma'], 'Glioma':['GBM','Glioblastoma','Glioma'],
             'Ps':['Ps','PsA','PsV'], 'COPD':['COPD'], 'CVD':['MI','CAD']}
  return [r for r in rows if r['phenotype'] in targets[key]]


def cells(row, side, contrast):
  g, h, a = (int(row[k+side]) for k in 'gha')
  suffix = 'case' if side=='1' else 'control'
  return {'ALL': (int(row['A_'+suffix]), int(row['G_'+suffix])),
          'DOM': (a+h,g), 'REC': (a,g+h), 'HOM': (a,g), 'HET': (a,h),
          'recount':(2*a+h,2*g+h)}[contrast]


def effect(row, contrast, scale, zero='half'):
  t = cells(row, '1', contrast) + cells(row, '0', contrast)
  if min(t)==0:
    if zero == 'omit':
      return None
    t = [v+.5 for v in t]
  a,b,c,d = t
  odds = a*d/(b*c)
  var = sum(1/x for x in t)
  if scale=='log':
    return log(odds),var
  if scale=='width':
    z=1.95996398454
    return odds,(odds*(exp(z*sqrt(var))-exp(-z*sqrt(var)))/(2*z))**2
  raise ValueError(scale)


def chi2_tail(x,df):
  y = x/2
  v = .5 if df%2 else 1
  p = erfc(sqrt(y)) if df%2 else exp(-y)
  term = exp(-y) * (2*sqrt(y/pi) if df%2 else y)
  while v < df/2:
    p += term
    v += 1
    term *= y/v
  return min(1.,p)


def profile(data,tau2):
  weights = [1/(v+tau2) for _,v in data]
  sw = sum(weights)
  mu = fsum(w*x for (x,_),w in zip(data,weights))/sw
  errors = [(x-mu)**2 for x,_ in data]
  q = fsum(w*d for w,d in zip(weights,errors))
  score = fsum(w*w*(d+1/sw) for w,d in zip(weights,errors)) - sw
  return mu,1/sw,q,score


def pool(rows,contrast,scale='log',zero='half'):
  data = [pair for row in rows if (pair:=effect(row,contrast,scale,zero))]
  n = len(data)
  mu,v,q,score = profile(data,0.)
  pq = chi2_tail(q,n-1)
  tau2 = 0.
  if pq<.10 and score>0:
    lo,hi = 0.,1.
    while profile(data,hi)[3]>0:
      hi *= 2
    for _ in range(70):
      mid = (lo+hi)/2
      if profile(data,mid)[3] > 0:
        lo=mid
      else:
        hi=mid
    tau2=(lo+hi)/2
    mu,v,_,_=profile(data,tau2)
  p = erfc(abs(mu-(scale!='log'))/sqrt(2*v))
  w = 1.95996398454*sqrt(v)
  triplet=[mu,mu-w,mu+w]
  if scale=='log':
    triplet=list(map(exp,triplet))
  return [*triplet,p,pq,tau2,n]


def save(file,headers,records):
  with (HERE/file).open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(headers.split())
    for record in records:
      w.writerow(format(x,'.10g') if isinstance(x,float) else x for x in record)


def arithmetic(rows):
  cases,controls={},{}
  row_checks=[]
  for r in rows:
    i=int(r['line'])
    cases[i]=sum(int(r[k+'1']) for k in 'gha')
    controls[i]=tuple(int(r[k+'0']) for k in 'gha')
    g,h,a=controls[i]
    n=g+h+a
    p=(2*a+h)/(2*n)
    expected=[n*(1-p)**2,2*n*p*(1-p),n*p*p]
    hwe=chi2_tail(sum((x-e)**2/e for x,e in zip(controls[i],expected)),1)
    differences=[x-y for side in ['1','0'] for x,y in zip(cells(r,side,'ALL'),cells(r,side,'recount'))]
    row_checks.append([i,cases[i],n,*differences,hwe])
  save('row-checks.csv','line cases controls delta_A_case delta_G_case delta_A_control delta_G_control HWE_Pearson',row_checks)
  studies=[]
  totals=[]
  reported={'AT':(5292,2258,3182),'CPD':(4960,2773,2187),'AUD':(18642,6550,12239),'CT':(10316,4464,5704)}
  for sec,(n,a,b) in reported.items():
    items=group(rows,sec)
    for study in dict.fromkeys(r['study'] for r in items):
      records=[r for r in items if r['study']==study]
      ids=[int(r['line']) for r in records]
      ns=sum(int(r['n'] or 0) for r in records)
      nc=sum(cases[i] for i in ids)
      nt=sum(sum(controls[i]) for i in ids)
      distinct=sum(sum(v) for v in set(controls[i] for i in ids))
      studies.append([sec,study,len(ids),ns,nc,nt,distinct,nc+distinct-ns])
    summed=[sum(d[j] for d in studies if d[0]==sec) for j in range(3,7)]
    totals.append([sec,n,a,b,a+b-n,*summed])
  save('studies.csv','section study rows n cases controls controls_once delta',studies)
  save('totals.csv','section reported_n reported_cases reported_controls imbalance n_column cases controls controls_once',totals)


def scenarios(rows,key):
  yield 'listed',rows
  if key in ['AT','Asthma']:
    yield 'without_Hafez',[r for r in rows if r['study']!='Hafez']
    yield 'literal_Hafez',[dict(r,h0='12',G_control='42',A_control='14') if r['study']=='Hafez' else r for r in rows]
    if key=='Asthma':
      yield 'both_asthma_groups',[dict(r,g1='33',h1='15',a1='6',G_case='81',A_case='27') if r['study']=='Hafez' else r for r in rows]
      for r in rows:
        if r['study']!='Hafez':
          yield 'without_'+r['study'],[s for s in rows if s!=r]
    else:
      yield 'one_per_paper',[r for r in rows if int(r['line']) not in [176,180,183]]
      yield 'one_Miyake',[r for r in rows if int(r['line']) not in [176,180,181,183]]
  if key in ['CT','Glioma']:
    for omit in [['Tianbo'],['Shamran'],['Tianbo','Shamran']]:
      yield 'without_'+'_'.join(omit),[r for r in rows if r['study'] not in omit]


def run():
  rows=read('table1.csv')
  arithmetic(rows)
  estimates=[]
  for r in read('table2.csv'):
    key,c=r['group'],r['contrast']
    for label,subset in scenarios(group(rows,key),key):
      for zero in ['omit','half']:
        if zero=='half' and all(effect(t,c,'log','omit') for t in subset):
          continue
        for method in ['log','width']:
          vals=pool(subset,c,method,zero)
          estimates.append([key,c,label,zero,method,*vals])
        if c=='ALL' and key in ['CPD','COPD','AUD']:
          estimates.append([key,c,label,zero,'recount_log',*pool(subset,'recount','log',zero)])
        if key=='Asthma' and label=='listed' and c in ['DOM','REC'] and zero=='omit':
          vals = pool(subset,'REC' if c=='DOM' else 'DOM','log',zero)
          if c=='DOM':
            vals[:3]=[1/vals[0],1/vals[2],1/vals[1]]
          estimates.append([key,c,label,zero,'literal_footnote',*vals])
  save('pools.csv','group contrast scenario zero method or low high p pQ tau2 k',estimates)

  published=read('table2.csv')
  results=read('pools.csv')
  fits=[]
  for method in ['width','log']:
    for sections in ['all','outside_CT']:
      match= [r for r in results if r['scenario']=='listed' and r['zero']=='omit' and r['method']==method]
      pairs=[(a,b) for a,b in zip(match,published) if sections=='all' or a['group'] not in ['CT','Glioma']]
      assert len(match)==len(published)
      assert all((a['group'],a['contrast'])==(b['group'],b['contrast']) for a,b in pairs)
      for stat in ['or','low','high','p','pQ']:
        diffs=[abs(float(a[stat])-float(b[stat])) for a,b in pairs]
        fits.append([sections,method,stat,len(pairs),sum(x<=.005 for x in diffs),sum(x<=.01 for x in diffs)])
  save('fit.csv','subset method statistic comparisons within_005 within_01',fits)


if __name__ == '__main__':
  run()
