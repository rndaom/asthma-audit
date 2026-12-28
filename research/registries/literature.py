from fetch import studies, cache
import xml.etree.ElementTree as ET
import urllib.request, time, gzip, hashlib, csv

def articles(ids):
  ids = sorted(set(ids))
  for i in range(0,len(ids),150):
    batch = ','.join(ids[i:i+150])
    url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+batch
    path = cache / (hashlib.sha256(batch.encode()).hexdigest()[:20]+'.xml.gz')
    if not path.exists():
      for pause in [4,20,60]:
        time.sleep(pause)
        try:
          raw = urllib.request.urlopen(url, timeout=60).read()
          root = ET.fromstring(raw)
          assert len(root)
          path.write_bytes(gzip.compress(raw,compresslevel=2))
          break
        except Exception as e:
          print(i,e,flush=True)
      else:
        raise RuntimeError(url)
    root = ET.fromstring(gzip.decompress(path.read_bytes()))
    for article in root:
      yield article.findtext('./*/PMID'),article
    print(i,len(root),flush=True)

def linked():
  ids = {r['pmid'] for n,l,s in studies() for r in s['protocolSection'].get('referencesModule',{}).get('references',[]) if r.get('pmid')}
  yield from articles(ids)

if __name__ == '__main__':
  print(sum(1 for _ in linked()))
