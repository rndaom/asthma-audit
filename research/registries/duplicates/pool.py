from screen import *

def stats(m):
  return tuple(tuple(x.get(k,'') for k in ('value','spread','lowerLimit','upperLimit')) for c in m.get('classes',[]) for g in c.get('categories',[]) for x in g.get('measurements',[]))

def denoms(m):
  return tuple(x.get('value','') for d in m.get('denoms',[]) for x in d.get('counts',[]))

def analysis(m):
  return tuple(tuple(a.get(k,'') for k in ('paramValue','ciLowerLimit','ciUpperLimit','pValue')) for a in m.get('analyses',[]))

def scan():
  vals=defaultdict(list)
  keys=defaultdict(set)
  relevant={}
  for n,s in records():
    for i,m in enumerate(s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1):
      d,v,a=denoms(m),stats(m),analysis(m)
      txt=' '.join(m.get(k,'') for k in ['title','description','populationDescription'])
      if re.search(r'pool(?:ed|ing)|across (?:replicate|studies)|twin trials|NCT\d{8}',txt,re.I):
        relevant[n,i]=txt
      if d and v and any(re.search(r'[1-9]',row[0]) for row in v):
        keys['values',d,v].add((n,i))
      if d and a and any(sum(bool(x) for x in row)>=3 for row in a):
        keys['analysis',d,a].add((n,i))
      vals[n,i]=[m['title'],d,v,a]
  pairs=defaultdict(set)
  for (k,*_),ids in keys.items():
    for x,y in combinations(sorted(ids),2):
      if x[0]!=y[0]:
        pairs[x,y].add(k)
  return pairs,relevant,vals

families={
  'PrimoTinA':('00772538','00776984',[3,33]),
  'MezzoTinA':('01172808','01172821',[18,19,20]),
  'TRIMARAN TRIGGER':('02676076','02676089',[5,15,16,17,18,19]),
  'KALOS LOGOS':('04609878','04609904',[2,*range(9,17)]),
  'LITHOS VATHOS':('05202262','05755906',[8]),
  'ANCHOR':('05274750','05281523',[9,10,11,12])
}

def main():
  from math import log,exp,sqrt,erfc
  pairs,relevant,vals=scan()
  print('all outcomes, text hits, numeric pairs',len(vals),len(relevant),len(pairs))
  by={}
  for family,(a,b,idx) in families.items():
    for i in idx:
      x,y=('NCT'+a,i),('NCT'+b,i)
      assert x in relevant and y in relevant and vals[x][1:]==vals[y][1:]
      by[x,y]=family
  with open('pooled.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['study_A','index_A','study_B','index_B','numeric_key','family','disposition','outcome_A','outcome_B','denominators','values','analyses_estimate_low_high_p','registry_A','registry_B'])
    for x,y in sorted(set(by)|set(pairs)):
      a,d,v,an=vals[x]
      fam=by.get((x,y),'')
      if not fam: assert d==('1',)
      w.writerow([*x,*y,'+'.join(sorted(pairs.get((x,y),set()))) or 'text only',fam,'count pooled result once' if fam else 'unit denominator collision',a,vals[y][0],'|'.join(d),'|'.join(row[0] for row in v),'|'.join('/'.join(row) for row in an),*['https://clinicaltrials.gov/study/'+p[0]+'?tab=results' for p in [x,y]]])
  for a in vals['NCT04609878',2][3]:
    v,l,h,p=map(float,a)
    se=log(h/l)/3.92
    print(v,'erroneously independent',exp(log(v)-1.96*se/sqrt(2)),exp(log(v)+1.96*se/sqrt(2)),erfc(abs(log(v))/se))

if __name__=='__main__':
  main()
