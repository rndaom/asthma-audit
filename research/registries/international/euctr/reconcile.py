from screen import *
from pathlib import Path

def run():
  eulist={r['eudract']:r for r in read('trials')}
  matches=collections.defaultdict(set)
  for r in read('expanded-links'):matches[r['eudract']].add(r['nct'])
  articles=collections.defaultdict(set)
  for r in read('papers'):
    if r['eudract']:articles[r['eudract']].add(r['PMID'])
  who=collections.defaultdict(set)
  src='../who/inventory' if Path('../who/inventory.csv').exists() else '../who/scratch/inventory'
  for r in read(src):
    for e in re.findall(r'20\d\d-\d{6}-\d\d',r['id']+' '+r['secondary_ids']):
      if e in eulist:who[e].add(r['id'])
  registered={r['NCT']:r for r in read('../../inventory')}
  out=writer('reconciled','eudract US_candidate source US_results EU_results separate_external_CT_ids WHO_mentions PubMed_candidates note')
  changes={
   '2015-001152-29':('NCT00244686','WHO and US title','US umbrella access record only, 201956'),
   '2005-005531-99':('NCT00903227','publication and outcome','NAI03 title and PC20'),
   '2005-005557-22':('','rejected US secondary ID','NAI04 cortisol, PMID 19220273'),
   '2015-004867-35':('NCT00296530','EU results code and endpoint','Conflicting A.3 and A.4.1'),
   '2015-004883-12':('NCT00452348','results and protocol code','ADA109057'),
   '2013-004630-14':('NCT02062463','EU results field and endpoints','PMID 29954359 reports different NCT ID'),
   '2020-000446-34':('NCT04541004','EudraCT','PMID 36924936 covers several trials')}
  for e,r in eulist.items():
    n,source,note=changes.get(e,(r['nct'],r['link_basis'],''))
    out.writerow([e,n,source,registered.get(n,{}).get('has_results',''),r['eu_results'],'|'.join(sorted(matches[e])),'|'.join(sorted(who[e])),'|'.join(sorted(articles[e])),note])
if __name__=='__main__':run()
