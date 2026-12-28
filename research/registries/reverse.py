from fetch import request, studies
from literature import articles
import urllib.parse

def reverse():
  ids, known, found = [], set(), set()
  for n,l,s in studies():
    ids.append(n)
    known.update(r.get('pmid') for r in s['protocolSection'].get('referencesModule',{}).get('references',[]))
  for i in range(0,len(ids),90):
    q=' OR '.join(ids[i:i+90])
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))
    r=request('reverse'+str(i),u)['esearchresult']
    assert len(r['idlist'])==int(r['count'])
    found.update(r['idlist'])
    print(i,len(found),len(found-known),flush=True)
  yield from articles(found-known)

if __name__ == '__main__':
  print(sum(1 for _ in reverse()))

def extension(known):
  import csv
  from fetch import supplement
  ids=[n for n,_,_ in supplement()]
  ids.extend(r['identifier'] for r in csv.DictReader(open('aliases.csv')) if r['status']=='listed alias')
  found=set()
  for i in range(0,len(ids),90):
    q=' OR '.join(ids[i:i+90])
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))
    r=request('reverse-extra'+str(i),u)['esearchresult']
    assert len(r['idlist'])==int(r['count'])
    found.update(r['idlist'])
  found.difference_update(known)
  yield from articles(found)
