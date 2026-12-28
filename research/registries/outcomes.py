from fetch import studies
import csv, re, math
from decimal import Decimal, InvalidOperation
from collections import Counter

def writer(name, fields):
  out=csv.writer(open(name+'.csv','w',newline=''),lineterminator='\n')
  out.writerow(fields.split())
  return out

def bounds(x):
  try:
    d=Decimal(x)
    if d.is_finite():
      return float(d),float(Decimal('0.5').scaleb(d.as_tuple().exponent))
  except (InvalidOperation,TypeError):
    pass
  return None,None

def check(a):
  v,d=bounds(a.get('paramValue'))
  l,b=bounds(a.get('ciLowerLimit'))
  h,c=bounds(a.get('ciUpperLimit'))
  t=a.get('paramType','').lower()
  p=a.get('pValue','').strip()
  z,e=bounds(p.lstrip('<>= '))
  flags=[]
  if z is not None and not 0<=z<=1: flags.append('p range')
  if l is None or h is None: return flags or ['no numeric interval']
  if l>h: flags.append('reversed interval')
  elif v is not None and (v+d<l-b or v-d>h+c): flags.append('estimate outside')
  null=None
  if re.search(r'diff|slope|coefficient',t): null=0
  elif 'ratio' in t: null=1
  if null is not None and z is not None and a.get('ciPctValue')=='95' and a.get('ciNumSides')=='TWO_SIDED' and l<h:
    sig=(p.startswith('<') and z<=.05) or ('>' not in p and z+e<.05)
    ns=(p.startswith('>') and z>=.05) or ('<' not in p and z-e>.05)
    if (sig and l+b<null<h-c) or (ns and (h+c<null or l-b>null)): flags.append('p vs CI')
    return flags or ['threshold aligned or borderline']
  return flags or ['interval only']

def run(source=studies, prefix=''):
  outcomes=writer(prefix+'outcomes','NCT index type status title timeframe unit measurements numeric analyses flags')
  analyses=writer(prefix+'analyses','NCT outcome analysis type groups parameter estimate CI_percent sides low high p method test screen')
  issues=writer(prefix+'measure-flags','NCT outcome class category measurement group value lower upper dispersion flag')
  planned=writer(prefix+'registered-primary','NCT index measure timeframe current_primary_title_match')
  stats=Counter()
  for n,label,s in source():
    results=s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])
    norm=lambda x:re.sub(r'\W','',x.lower())
    for j,o in enumerate(s['protocolSection'].get('outcomesModule',{}).get('primaryOutcomes',[]),1):
      matches=[i for i,m in enumerate(results,1) if m['type']=='PRIMARY' and norm(o['measure'])==norm(m['title'])]
      planned.writerow([n,j,o['measure'],o.get('timeFrame'),','.join(map(str,matches)) or ('different wording or absent' if s['hasResults'] else 'no results')])
    for i,m in enumerate(results,1):
      count=numeric=flags=0
      for j,a in enumerate(m.get('analyses',[]),1):
        tests=check(a)
        flags+=int(any(x in tests for x in ['p range','reversed interval','estimate outside','p vs CI']))
        analyses.writerow([n,i,j,m['type'],'|'.join(a.get('groupIds',[]))]+[a.get(k) for k in 'paramType paramValue ciPctValue ciNumSides ciLowerLimit ciUpperLimit pValue statisticalMethod nonInferiorityType'.split()]+['|'.join(tests)])
      for j,cl in enumerate(m.get('classes',[]),1):
        for k,cat in enumerate(cl.get('categories',[]),1):
          for u,x in enumerate(cat.get('measurements',[]),1):
            count+=1
            v,d=bounds(x.get('value'))
            l,b=bounds(x.get('lowerLimit'))
            h,c=bounds(x.get('upperLimit'))
            sd,_=bounds(x.get('spread'))
            numeric+=v is not None
            note=[]
            if l is not None and h is not None:
              stats['bounded']+=1
              if l>h: note.append('reversed')
              elif v is not None and (v+d<l-b or v-d>h+c): note.append('outside')
            if sd is not None and sd<0: note.append('negative spread')
            if note:
              flags+=1
              issues.writerow([n,i,j,k,u,x.get('groupId'),x.get('value'),x.get('lowerLimit'),x.get('upperLimit'),m.get('dispersionType'),'|'.join(note)])
      outcomes.writerow([n,i,m['type'],m.get('reportingStatus'),m['title'],m.get('timeFrame'),m.get('unitOfMeasure'),count,numeric,len(m.get('analyses',[])),flags])
  print(stats)

if __name__=='__main__':
  from fetch import supplement
  run()
  run(supplement, 'additional-')
