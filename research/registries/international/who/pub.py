from pathlib import Path
import urllib.request,urllib.parse,xml.etree.ElementTree as ET,csv,itertools,time,json,re,gzip,hashlib
from audit import read,clean
from collections import defaultdict
regs=['PACTR','TCTR','SLCTR','REBEC','CRIS','NL-OMON','REPEC','LBCTR','RPCEC','ITMCTR']
cache=Path('scratch')
def call(kind,query):
  stem=hashlib.sha256(query.encode()).hexdigest()[:15]
  name=cache/(kind+stem+'.gz')
  if not name.exists():
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+kind+'.fcgi?db=pubmed&'+query
    for delay in [5,20,60]:
      time.sleep(delay)
      try:
        raw=urllib.request.urlopen(url,timeout=60).read()
        if kind=='esearch':assert json.loads(raw)['esearchresult']
        else:assert ET.fromstring(raw).tag=='PubmedArticleSet'
        name.write_bytes(gzip.compress(raw))
        break
      except (OSError,ValueError,KeyError) as exc:print(kind,exc,flush=True)
    else: raise RuntimeError(url)
  return gzip.decompress(name.read_bytes())

def run(preview):
  src=('scratch/' if preview else '')+'inventory.csv'
  ids=[r['id'] for r in read(src) if r['register'] in regs]
  print(len(ids),flush=True)
  found=defaultdict(list)
  for k in range(0,len(ids),45):
    chunk=ids[k:k+45]
    if preview and len(chunk)<45:break
    q=' OR '.join('"'+i+'"[All Fields]' for i in chunk)
    d=json.loads(call('esearch',urllib.parse.urlencode({'term':q,'retmax':9999,'retmode':'json'})))['esearchresult']
    assert int(d['count'])==len(d['idlist'])
    for p in d['idlist']:found[p].extend(chunk)
    print(k,len(d['idlist']),flush=True)
  if preview:return
  with open('pubmed.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('PMID matched_ID title NCT disposition URL'.split())
    pmids=sorted(found)
    for k in range(0,len(pmids),120):
      batch=pmids[k:k+120]
      root=ET.fromstring(call('efetch','retmode=xml&id='+','.join(batch)))
      for p in root:
        pmid=p.findtext('./*/PMID')
        t=' '.join(''.join(x.itertext()) for x in p.findall('.//ArticleTitle'))
        a=' '.join(''.join(x.itertext()) for x in p.findall('.//AbstractText'))
        si=' '.join(''.join(x.itertext()) for x in p.findall('.//AccessionNumber'))
        s=' '.join([t,a,si]).upper()
        matches=[i for i in found[pmid] if i.upper() in s]
        nct='|'.join(sorted(set(re.findall(r'NCT\d{8}',s))))
        for i in matches or ['']:
          status='token absent in title, abstract or index' if not i else 'possible protocol' if 'protocol' in t.lower() else 'linked candidate'
          out.writerow([pmid,i,t,nct,status,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
if __name__=='__main__':
  import sys
  run('--preview' in sys.argv)
