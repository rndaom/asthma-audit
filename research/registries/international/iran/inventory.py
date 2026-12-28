from fetch import read,cache
from collections import Counter,defaultdict
import re,csv,json
from pathlib import Path
def clean(t):return ' '.join(t.split())
def run():
 native={r['IRCTID']:r for r in read('scratch/irct.csv')}
 expected=int(re.search(r'Displaying <strong>[^<]+</strong> of <strong>(\d+)',(cache/'search').read_text())[1])
 assert len(native)==len(read('scratch/irct.csv'))==expected
 pub=defaultdict(set)
 for r in read('pubmed.csv'):
  if r['IRCTID']!='unparsed':pub[r['IRCTID']].add(r['PMID'])
 who={r['id']:r for r in read('../who/inventory.csv') if r['id'].startswith('IRCT')}
 ct=defaultdict(set)
 for r in read('../secondary-ids.csv'):
  for t in re.findall(r'IRCT[0-9]{8}[A-Z0-9]+',r['identifier'].upper()):ct[t].add(r['NCT'])
 for p in read('../paper-ids.csv')+read('../reverse-papers.csv'):
  if p['identifier'].startswith('IRCT') and p['concurrent_NCT']:ct[p['identifier']].update(p['concurrent_NCT'].split(','))
 counters=Counter()
 with open('inventory.csv','w') as f:
  out=csv.writer(f,lineterminator='\n')
  out.writerow(['IRCTID','source','native_date','native_scientific_title','native_match','WHO_scope','WHO_target','WHO_prospective','WHO_status','NCT_candidate','PubMed_candidate','assessment','IRCT_lookup','WHO_lookup'])
  for i in sorted(native.keys()|who.keys()):
   n,w=native.get(i,{}),who.get(i,{})
   source='both' if n and w else 'native only' if n else 'WHO only'
   match='title' if 'asthma' in n.get('Scientific title','').lower() else 'summary' if 'asthma' in n.get('Summary','').lower() else 'other field' if n else ''
   state='condition/title' if match=='title' or w.get('scope') in ('Condition','Scientific title','Public title') else 'outcome' if 'outcome' in w.get('scope','') else 'unspecified or incidental'
   ncts=set(ct[i])
   if w.get('NCTs'):ncts.update(w['NCTs'].split('|'))
   counters[source,state]+=1
   out.writerow([i,source,n.get('Registration date'),clean(n.get('Scientific title','')),match,w.get('scope'),w.get('target'),w.get('prospective'),w.get('status'),'|'.join(sorted(ncts)),'|'.join(sorted(pub[i])),state,'https://en.irct.ir/search/result?query='+i,w.get('WHO')])
 print(counters)
 print('native',len(native),'WHO',len(who),'combined',len(native.keys()|who.keys()))
 rows=read('inventory.csv')
 for k in ['native_match','WHO_scope','assessment','NCT_candidate','WHO_prospective']:
  print(k,Counter(r[k] for r in rows))
 print('PT',Counter((r['assessment'],bool(r['PubMed_candidate'])) for r in rows))
 ctrows=[]
 for path in list(Path('../../scratch').glob('condition[0-5]'))+[Path('../../scratch/supplement0')]:
  for s in json.load(open(path))['studies']:
   p=s['protocolSection']
   if any('Iran' in x.get('country','') for x in p.get('contactsLocationsModule',{}).get('locations',[])):ctrows.append(p['identificationModule']['nctId'])
 print('Iran sites',sorted(ctrows))
if __name__=='__main__':run()
