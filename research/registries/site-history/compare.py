"""Compare aggregate primary results in dated US XML and the current API record."""
import csv
import json
import re
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree as ET
from documents import base, cohort

def flat(s):
  return ' '.join((s or '').split())

def key(s):
  return re.sub('[^a-z0-9]','',flat(s).lower())

def numeric(s):
  try:
    return Decimal(s)
  except (InvalidOperation,TypeError):
    return s

def compare(before, after):
  if not before:
    return 'no earlier entries'
  if before == after:
    return 'same'
  if len(before)!=len(after):
    return 'length changed'
  return 'check values'

def disclosure(x):
  p=re.compile(r'\bGCP\b|good clinical practice|integrity|invalid ICF|fraud|data valid|non-?complian.{0,16}site|data quality|irregularit',re.I)
  y=x.find('clinical_results')
  if y is None:
    return 'no posted results in XML',''
  parents={child:par for par in y.iter() for child in par}
  for e in y.iter():
    m=p.search(flat(e.text))
    if not m:
      continue
    loc=[]
    while e!=y:
      par=parents[e]
      siblings=par.findall(e.tag)
      loc.append(e.tag+(f'[{siblings.index(e)+1}]' if len(siblings)>1 else ''))
      e=par
    return m.group(), 'clinical_results/'+'/'.join(reversed(loc))
  return 'no keyword in results',''

def earlier_values(x):
  for y in x.findall('clinical_results/outcome_list/outcome'):
    if y.findtext('type','').lower()!='primary':
      continue
    measure=y.find('measure')
    ns=[z.get('value') for z in measure.findall('.//count')]
    values=[z.get('value') for z in measure.findall('.//measurement')]
    labels=[key(z.findtext('title')) for z in y.findall('group_list/group')]
    yield labels,ns,values

def now_values(d):
  for x in d['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']:
    if x['type']!='PRIMARY':
      continue
    groups=[key(g['title']) for g in x['groups']]
    ns=[g['value'] for t in x['denoms'] for g in t['counts']]
    values=[m['value'] for c in x['classes'] for t in c['categories'] for m in t['measurements']]
    yield groups,ns,values

def series(rows, k):
  return [list(map(numeric,r[k])) if k else r[k] for r in rows]

def main():
  with open('xml-history.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT archive processing_date last_change_field last_change enrollment basis primary_registered timeframes result_primary_count disclosure_term first_locator group_titles_vs_v2 denominators_vs_v2 values_vs_v2 earlier_denominators primary_values interpretation'.split())
    for n in sorted(cohort()):
      current=list(now_values(json.loads((base/(n+'.json')).read_bytes())))
      for month in ('2017-04','2019-05','2021-04'):
        path=base/'trec'/('' if month=='2021-04' else month)/(n+'.xml')
        if not path.exists():
          continue
        x=ET.parse(path).getroot()
        assert x.findtext('id_info/nct_id')==n
        by='last_update_posted' if x.findtext('last_update_posted') else 'lastchanged_date'
        e=x.find('enrollment')
        earlier=list(earlier_values(x))
        d=[compare(series(earlier,k),series(current,k)) for k in range(3)]
        titles=[' | '.join(flat(t.findtext(field)) for t in x.findall('primary_outcome')) for field in ('measure','time_frame')]
        data=[' | '.join('/'.join(y[k]) for y in earlier) for k in [1,2]]
        row=[n,month,x.findtext('required_header/download_date','').removeprefix('ClinicalTrials.gov processed this data on '),by,x.findtext(by),e.text if e is not None else '',e.get('type') if e is not None else '',*titles,len(earlier),*disclosure(x),*d,*data]
        if not earlier:
          note='Registered outcomes only'
        elif n=='NCT02258542' and month=='2019-05':
          assert all(series(earlier,k)==series(current[::2],k) for k in range(3))
          note='All eight 56-week tables preserved. Eight adolescent week 108 tables added.'
        elif n=='NCT01995175' and month=='2019-05':
          assert series(earlier,2)[3:]==series(current,2)[3:]
          note='Counts changed to first-episode incidence for results 1 and 3. Hospitalization count and six episode values unchanged. See rsv.csv.'
        else:
          assert d==['same']*3
          note='Same ordered group titles, denominator counts and primary point values'
        w.writerow(row+[note])
        if earlier and any(z!='same' for z in d):
          print(n,month,d)

if __name__=='__main__':
  main()
