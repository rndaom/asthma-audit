"""Search PubMed for each registry code, then verify identity in returned fields."""
from pathlib import Path
import csv,re,json,hashlib,time,urllib.parse,urllib.request,xml.etree.ElementTree as ET
import sys
sys.path.insert(0,'../..')
from literature import articles
scratch=Path('scratch')
scratch.mkdir(exist_ok=True)

def normalize(x):
  return re.sub('[^A-Z0-9]','',x.upper())

def lookup(keys):
  q=' OR '.join(keys)
  url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))
  target=scratch/hashlib.sha256(q.encode()).hexdigest()
  if not target.exists():
    for pause in [5,20,60]:
      time.sleep(pause)
      try:
        raw=urllib.request.urlopen(url,timeout=45).read()
        obj=json.loads(raw)['esearchresult']
        assert len(obj['idlist'])==int(obj['count'])
        target.write_bytes(raw)
        break
      except OSError as e:
        print(e,flush=True)
  return json.loads(target.read_bytes())['esearchresult']['idlist']

def run(source='../who/inventory.csv',dest='pubmed.csv'):
  rows=list(csv.DictReader(open(source)))
  ids=[r['id'] for r in rows if r['register']=='ChiCTR']
  alt=[r['id'] for r in rows if r['register']=='ITMCTR']
  if not dest.startswith('scratch/'):
    ids.extend(x.replace('ITMCTR','ChiMCTR') for x in alt)
  known={normalize(k):k.replace('ChiMCTR','ITMCTR') for k in ids}
  found=set()
  for i in range(0,len(ids),60):
    batch=ids[i:i+60]
    if len(batch)<60 and dest.startswith('scratch/'): break
    found.update(lookup(batch))
    print(i,len(found),flush=True)
  with open(dest,'w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('trial PMID type title URL'.split())
    for pmid,p in articles(found):
      title=' '.join(''.join(t.itertext()) for t in p.findall('.//ArticleTitle'))
      text=normalize(' '.join(p.itertext()))
      hits=sorted({v for k,v in known.items() if k in text})
      for hit in hits or ['']:
        out.writerow([hit,pmid,'|'.join(t.text for t in p.findall('.//PublicationType')),title,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
if __name__=='__main__':run()
