from collect import *
import xml.etree.ElementTree as ET

def pubmed():
  q='(asthma OR asthmatic*) AND (ISRCTN[si] OR ISRCTN*[tiab])'
  url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+p.urlencode({'term':q,'db':'pubmed','retmax':9999,'retmode':'json'})
  r=json.loads(get(url,'pubsearch'))['esearchresult']
  assert len(r['idlist'])==int(r['count'])
  yield from fetch(r['idlist'],'pub')

def fetch(ids,tag):
  for i in range(0,len(ids),120):
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(ids[i:i+120])
    root=ET.fromstring(get(url,tag+str(i)))
    for x in root:
      yield x.findtext('./*/PMID'),x

def text(x,key):
  return ' '.join(''.join(i.itertext()) for i in x.findall('.//'+key))

if __name__=='__main__':
  rec=list(pubmed())
  print(len(rec))
  for pmid,x in rec:
    print(pmid,text(x,'AccessionNumber')[:50],text(x,'ArticleTitle')[:90])
