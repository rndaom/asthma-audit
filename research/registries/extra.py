import csv
from fetch import studies,supplement
from literature import articles

def extra():
  known=set()
  ids=set()
  for n,l,s in studies():
    known.add(n)
    ids.update(r.get('pmid') for r in s['protocolSection'].get('referencesModule',{}).get('references',[]))
  candidates=set()
  for n,l,s in supplement():
    known.add(n)
    candidates.update(r.get('pmid') for r in s['protocolSection'].get('referencesModule',{}).get('references',[]) if r.get('type')!='BACKGROUND')
  candidates.update(r['pmid'] for r in csv.DictReader(open('../../data/nct-links.csv')) if r['nct'] in known and r['pmid'])
  print('extra',len(candidates-ids))
  yield from articles(candidates-ids)
if __name__=='__main__': print(sum(1 for _ in extra()))
