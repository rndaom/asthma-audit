import csv,sys,re,urllib.parse,collections
from pathlib import Path
sys.path.insert(0,'../..')
from literature import articles
from fetch import request
from outcomes import writer
from inventory import content
def load(f):return list(csv.DictReader(open(f+'.csv')))
known={r['DRKS']:r for r in load('inventory')}
doi=collections.defaultdict(set)
for r in load('references'):
  m=re.search(r'10\.\d{4,9}/[^\s]+',r['link'])
  if m:doi[m[0].lower()].add(r['DRKS'])
trials=collections.defaultdict(set)
for r in load('../../links'):
  if r['DOI'] and r['disposition']!='background only':trials[r['DOI'].lower()].add(r['NCT'])
for r in load('../secondary-ids'):
  if r['normalized'] in known:known[r['normalized']]['NCT']+=r['NCT']
found=set()
for j,terms in enumerate([sorted(known)[:60],sorted(known)[60:],sorted(doi)[:22],sorted(doi)[22:]]):
  q=' OR '.join(t+('[doi]' if j>=2 else '') for t in terms)
  url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))
  data=request('reverseDE'+str(j),url)['esearchresult']
  assert int(data['count'])==len(data['idlist'])
  found.update(data['idlist'])
for r in load('../reverse-papers'):
  if r['identifier'].startswith('DRKS'):found.add(r['PMID'])
found.update(['31134337','39379505'])
out=writer('papers','DRKS PMID basis in_screen DOI NCTs Title URL')
links=collections.defaultdict(set)
with open('scratch/abstracts','w') as f:
  for pid,p in articles(found):
    title=content(p,'ArticleTitle')
    ab=content(p,'AbstractText')
    text=title+' '+ab+' '+content(p,'AccessionNumber')
    d=p.findtext('.//PubmedData/ArticleIdList/ArticleId[@IdType="doi"]','').lower()
    ids={'DRKS'+x for x in re.findall(r'DRKS(?: number)?\s*(\d{8})',text,re.I)}
    print(pid,title,ab,file=f)
    for k in sorted((ids|doi[d]) or {''}):
      if k:links[k].add(pid)
      out.writerow([k,pid,'DOI' if k in doi[d] else 'ID' if k else 'search only',k in known,d,'|'.join(sorted(trials[d]|set(re.findall(r'NCT\d{8}',text)))),title,'https://pubmed.ncbi.nlm.nih.gov/'+pid+'/'])
dis=writer('dispositions','DRKS NCT PMIDs disposition URL')
for k,r in known.items():
  state='paper candidate' if links[k] else 'publication field only' if int(r['publications']) else 'posted summary only' if r['summary']=='True' else 'unresolved'
  dis.writerow([k,r['NCT'],'|'.join(sorted(links[k])),state,r['registry']])
