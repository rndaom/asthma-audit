"""Reconcile registry measurement flags against the declared dispersion and adjacent outcomes."""
import csv
import json
from collections import Counter
from decimal import Decimal as D, InvalidOperation
from pathlib import Path

root = Path(__file__).resolve().parent
with (root.parent/'measure-flags.csv').open() as source:
  flags = list(csv.DictReader(source))
studies = {}
stats = Counter()
for page in [f'condition{x}' for x in range(6)] + ['supplement0']:
  if page == 'supplement0':
    print('Condition cohort',stats)
    stats.clear()
  data = json.loads((root.parent/'scratch'/page).read_bytes())
  for s in data['studies']:
    n = s['protocolSection']['identificationModule']['nctId']
    outcomes = s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[])
    if outcomes:
      studies[n] = outcomes
    for o in outcomes:
      kind = o.get('dispersionType','unspecified')
      for cl in o.get('classes',[]):
        for cat in cl.get('categories',[]):
          for x in cat.get('measurements',[]):
            stats['measurements'] += 1
            try:
              if D(x['spread']) < 0:
                stats['negative',kind] += 1
            except (KeyError,InvalidOperation):
              pass
            try:
              if all(D(x[k]).is_finite() for k in ('lowerLimit','upperLimit')):
                stats['bounds',kind] += 1
                if o.get('paramType')=='MEDIAN' and kind=='Inter-Quartile Range' and D(x['value']).is_finite():
                  stats['numeric median IQR'] += 1
                  if not D(x['lowerLimit']) <= D(x['value']) <= D(x['upperLimit']):
                    stats['unordered median IQR'] += 1
                if D(x['value']).is_finite() and not D(x['lowerLimit']) <= D(x['value']) <= D(x['upperLimit']):
                  stats['outside exact'] += 1
            except (KeyError,InvalidOperation):
              pass

def pair(x):
  return D(x['lowerLimit']), D(x['upperLimit'])

def explain(n,i,j,u,o,m,x):
  lo,hi = pair(x)
  v = D(x['value'])
  mid = (lo+hi)/2
  if n in ('04026711','04684836'):
    assert o['paramType']=='MEDIAN' and o['dispersionType']=='Inter-Quartile Range'
    return 'unordered quartiles', f'Median below Q1 by {lo-v}' if v<lo else f'Median above Q3 by {v-hi}'
  if n in ('00939341','00536913','03560466'):
    assert D(x['spread']) == lo <= v <= hi
    return 'lower endpoint repeated', 'Spread equals lower endpoint. Value within declared bounds.'
  if n=='00139659':
    assert D(x['spread'])==v
    return 'estimate repeated', 'Outcome description says dispersion was not determined. Spread equals value. Limits ±999 appear to be placeholders.'
  if n in ('00442559','00770315','00783198','01696071'):
    a = 1 if n=='01696071' else u
    analysis = o['analyses'][a-1]
    assert (lo,hi)==(D(analysis['ciLowerLimit']),D(analysis['ciUpperLimit']))
    return 'analysis CI repeated', f"Exact limits of analysis {a}, estimate {analysis['paramValue']}. Use arm spread and separate contrast CI."
  if n in ('01402986','00783289','00419952','00968669'):
    target = {'01402986':21,'00783289':2,'00419952':{2:3,6:7,11:14}.get(i),'00968669':3}[n]
    t = studies['NCT'+n][target-1]
    slot = 1 if n=='00968669' else u
    y = t['classes'][j-1]['categories'][0]['measurements'][slot-1]
    assert pair(y)==(lo,hi)
    return 'other outcome limits repeated', f"Exact limits of outcome {target}, class {j}, measurement {slot} ({t['dispersionType']}, value {y['value']})."
  if n=='00758589':
    if i==14:
      assert lo<=v<=hi
      return 'unused spread unclear', 'Full range contains mean on 0–6 scale. Extra negative spread has no SD label.'
    return 'unused limits unclear', 'Outcome reports treatment level with SD. Negative lower endpoint suggests change scale. Origin unverified.'
  if n in ('00424008','00096954','00314574'):
    delta = D(m[0]['value'])-D(m[1]['value'])
    if n=='00314574':
      delta = -delta
    assert lo <= delta <= hi
    return 'contrast plausible', f'Observed arm difference {delta} lies within extra limits (midpoint {mid}). No CI label on arm.'
  if n in ('05384938','00363480'):
    denom = D(o['denoms'][0]['counts'][0]['value'])
    pct = 100*v/denom
    assert lo <= pct <= hi
    return 'percentage plausible', f'100 × {v}/{denom} = {pct:.2f}% within limits. Count has no dispersion label.'
  if n=='00284856':
    if i==1:
      return 'adjusted mean plausible', f'Midpoint {mid}% agrees with rounded paper mean. See PMID 23380218 and registry analyses 1–3.'
    return 'change plausible', f"Baseline carries limits centered on {mid}. Class 2 change {o['classes'][1]['categories'][0]['measurements'][u-1]['value']}. Analyses use least squares."
  if n=='01566149':
    change = D(o['classes'][2]['categories'][0]['measurements'][u-1]['value'])
    assert lo <= change <= hi
    return 'change plausible', f'Baseline carries limits centered on {mid}. Class 3 change {change} inside.'
  if n=='01018186':
    counts = [int(cl['categories'][0]['measurements'][u-1]['value']) for cl in o['classes'][:3]]
    return 'unused limits unclear', f'Week 12 shifts sum to {sum(counts)}, matching class denominator. Fractional limits exceed denominator.'
  if n=='01165138':
    return 'unused limits unclear', '97/120 is a valid count. Other upper endpoints 272 and 270 exceed respective denominators 120 and 116.'
  if n=='00317044':
    return 'unused limits unclear', 'Zero pair suggests placeholder.' if i==1 else 'Nonnegative bounds might describe absolute use. Estimate is change with SE.'
  if n=='02075255':
    return 'unused limits unclear', 'Days reported as mean and positive SD. Extra bounds differ from adjacent outcome 12 rates. Origin unverified.'
  raise ValueError(n)

rows = []
for r in flags:
  n = r['NCT']
  i,j,k,u = [int(r[col]) for col in ('outcome','class','category','measurement')]
  o = studies[n][i-1]
  cl = o['classes'][j-1]
  m = cl['categories'][k-1]['measurements']
  x = m[u-1]
  for key,col in [('groupId','group'),('value','value'),('lowerLimit','lower'),('upperLimit','upper')]:
    assert x[key]==r[col]
  label,note = explain(n[3:],i,j,u,o,m,x)
  rows.append(dict(**r,spread=x.get('spread',''),parameter=o.get('paramType',''),type=o['type'],
                   title=o['title'],class_name=cl.get('title',''),arm=next(g['title'] for g in o['groups'] if g['id']==x['groupId']),
                   disposition=label,evidence=note,source='https://clinicaltrials.gov/api/v2/studies/'+n))
with (root/'review.csv').open('w',newline='') as f:
  out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
  out.writeheader()
  out.writerows(rows)
print('Outcome supplement',stats)
print(len(rows),len(set(r['NCT'] for r in rows)),len(set((r['NCT'],r['outcome']) for r in rows)))
for col in ('flag','dispersion','disposition'):
  print(Counter(r[col] for r in rows))
