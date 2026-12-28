import csv,re,collections
def rows(path):return csv.DictReader(open(path+'.csv'))
def write(path,fields):
  w=csv.writer(open(path+'.csv','w'),lineterminator='\n')
  w.writerow(fields.split())
  return w
papers=collections.defaultdict(set)
for p in rows('papers'):
  for k in p['identifiers'].split('|'):
    if k:papers[k].add(p['PMID'])
papers['NTR1146'].add('21474498')
trials={r['id']:r for r in rows('../who/inventory') if r['register']=='NL-OMON'}
matches=collections.defaultdict(set)
for n,r in trials.items():
  for k in re.findall(r'\b(?:NL|NTR)\d{2,5}\b',r['secondary_ids']):
    matches[n].update(papers.get(k,[]))
out=write('inventory','id title NCT PMID_by_code additional_candidate disposition URL')
for n,r in trials.items():
  m=matches[n]
  extra={'NL-OMON28983':'26341547','NL-OMON37280':'32706692'}.get(n,'')
  state='candidate by ID' if m else 'no ID link'
  if n=='NL-OMON26506':state='pediatric match only, reject adult Davos attribution'
  if n=='NL-OMON20444':state='posture study attribution unsupported'
  if extra:state='probable design match despite paper ID'
  out.writerow([n,r['title'],r['NCTs'],'|'.join(sorted(m)),extra,state,r['URL']])
print(len(trials),sum(bool(s) for s in matches.values()),len(set.union(*matches.values())))
