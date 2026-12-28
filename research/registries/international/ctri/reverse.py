from extract import *
def reverse():
  records=sorted(m['TrialID'] for m in who_download())
  hits=set()
  for i in range(0,len(records),40):
    term=' OR '.join('"'+c+'" [All Fields]' for c in records[i:i+40])
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=term,retmode='json',retmax=9999))
    r=json.loads(fetch('reverse'+str(i),u))['esearchresult']
    hits.update(r['idlist'])
    print(i,len(hits),len(r['idlist']),flush=True)
  extra=sorted(hits-{k for k,title,t in pubmed()})
  if extra:
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(extra)
    for a in ET.fromstring(fetch('extra',u)):
      t=' '.join(''.join(i.itertext()) for i in a.findall('.//AbstractText')+a.findall('.//AccessionNumber')+a.findall('.//Keyword')+a.findall('.//CoiStatement'))
      yield a.findtext('./*/PMID'),a.findtext('.//ArticleTitle'),t
if __name__=='__main__':
  for k,title,t in reverse():print(k,title[:70],codes(t))
