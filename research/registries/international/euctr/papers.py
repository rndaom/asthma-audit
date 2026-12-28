from screen import *
from expand import urllib,time
import gzip,xml.etree.ElementTree as ET
def cached(k,url):
  f=cache/k
  if not f.exists():
    for wait in [4,20,60]:
      time.sleep(wait)
      try:
        with urllib.request.urlopen(url,timeout=45) as r: raw=r.read()
        if b'"error"' in raw[:50] or b'<ERROR>' in raw[:350]: raise ValueError(str(raw[:120]))
        f.write_bytes(raw)
        break
      except Exception as e:print(k,e,flush=True)
  return f.read_bytes()

def run():
  rows={r['eudract']:r for r in read('trials')}
  ids=sorted(rows)
  papers=set()
  base='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
  for i in range(0,len(ids),68):
    query=' OR '.join('"'+e+'"' for e in ids[i:i+68])
    u=base+'esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=query,retmax=9999,retmode='json'))
    res=json.loads(cached('pm'+str(i),u))['esearchresult']
    assert len(res['idlist'])==int(res['count'])
    papers.update(res['idlist'])
    print(i,len(papers),flush=True)
  papers.update(r['PMID'] for name in ['../paper-ids','../reverse-papers'] for r in read(name) if r['identifier'] in rows)
  records={}
  def ingest(root):
    for p in root:
      k=p.findtext('./*/PMID')
      if k in papers:
        get=lambda field:' '.join(''.join(e.itertext()) for e in p.findall('.//'+field))
        records[k]=(get('ArticleTitle'),get('AbstractText'),get('AccessionNumber'))
  for f in glob.glob('../../scratch/*.xml.gz'): ingest(ET.fromstring(gzip.open(f).read()))
  other=sorted(papers-records.keys())
  for i in range(0,len(other),125):
    u=base+'efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(other[i:i+125])
    ingest(ET.fromstring(cached('pub'+str(i),u)))
  out=writer('papers','PMID eudract EU_results US_match paper_NCT evidence title URL')
  for k in sorted(papers):
    title,ab,si=records.get(k,('','',''))
    text=' '.join([title,ab,si])
    hits=set(re.findall(r'20\d\d-\d{6}-\d\d',text))&set(rows)
    for e in sorted(hits or {''}):
      row=rows.get(e,{})
      nct=sorted(set(re.findall(r'NCT\d{8}',text)))
      reason='ID in abstract/title' if e and e in title+ab else 'ID in index' if e else 'search only'
      out.writerow([k,e,row.get('eu_results'),row.get('nct'),'|'.join(nct),reason,title,'https://pubmed.ncbi.nlm.nih.gov/'+k+'/'])
    if hits:(cache/('pmid'+k)).write_text(ab)

if __name__=='__main__':run()
