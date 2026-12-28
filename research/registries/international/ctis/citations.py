from audit import *
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

def papers():
  lookup={v:r['CTIS'] for r in csv.DictReader(open('inventory.csv')) for v in [r['CTIS'],r['CTIS'][:14],r['EudraCT']] if v}
  ids=set()
  terms=list(lookup)
  for i in range(0,len(terms),48):
    q=' OR '.join('"'+k+'"[All Fields]' for k in terms[i:i+48])
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urlencode(dict(db='pubmed',term=q,retmode='json',retmax=999))
    data=get('pub'+str(i),url)['esearchresult']
    ids.update(data['idlist'])
    print(i,data['count'],len(ids),flush=True)
  out=writer('publications','CTIS PMID ID_in_text title URL')
  for j in range(0,len(ids),100):
    path=cache/('pub'+str(j)+'.xml')
    if not path.exists():
      time.sleep(3)
      r=requests.get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi',params=dict(db='pubmed',retmode='xml',id=','.join(sorted(ids)[j:j+100])),timeout=45)
      r.raise_for_status()
      path.write_bytes(r.content)
    for art in ET.parse(path).getroot():
      txt=' '.join(''.join(t.itertext()) for tag in ['ArticleTitle','AbstractText','AccessionNumber','Keyword'] for t in art.findall('.//'+tag))
      pmid=art.findtext('./*/PMID')
      hits={lookup[k]:k for k in sorted(lookup,key=len) if k in txt}
      for e,k in (hits or {'':''}).items():out.writerow([e,pmid,k,''.join(art.find('.//ArticleTitle').itertext()),'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
if __name__=='__main__':papers()
