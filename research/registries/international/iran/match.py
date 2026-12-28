from fetch import read,cache
import csv,urllib.parse,urllib.request,time,json,re,xml.etree.ElementTree as ET

def query(name,params,api):
 p=cache/name
 if not p.exists():
  url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+api+'.fcgi?'+urllib.parse.urlencode({'db':'pubmed',**params})
  for delay in (5,25,60):
   try:
    time.sleep(delay)
    with urllib.request.urlopen(url,timeout=60) as f:body=f.read()
    if api=='esearch': json.loads(body)
    else: ET.fromstring(body)
    p.write_bytes(body)
    break
   except OSError as err:print(err,flush=True)
  else:raise RuntimeError(name)
 return p.read_bytes()

def search():
 records=read('scratch/irct.csv')
 ids=sorted(records,key=lambda r:('asthma' not in r['Scientific title'].lower(),r['IRCTID']))
 found=set()
 for off in range(0,len(ids),60):
  term=' OR '.join(x['IRCTID'] for x in ids[off:off+60])
  d=json.loads(query('search'+str(off),dict(term=term,retmode='json',retmax=999),'esearch'))['esearchresult']
  assert len(d['idlist'])==int(d['count'])
  found.update(d['idlist'])
  print(off,len(found),flush=True)
 allids=set(x['IRCTID'] for x in records)
 parsed=set()
 with open('pubmed.csv','w') as f:
  out=csv.writer(f,lineterminator='\n')
  out.writerow(['PMID','IRCTID','NCT','title','asthma_title','URL'])
  for off in range(0,len(found),75):
   ids=','.join(sorted(found)[off:off+75])
   for root in ET.fromstring(query('pub'+str(off),dict(id=ids,retmode='xml'),'efetch')):
    pmid=root.findtext('.//PMID')
    parsed.add(pmid)
    title=''.join(root.find('.//ArticleTitle').itertext()) if root.find('.//ArticleTitle') is not None else ''
    t=title+' '+' '.join(''.join(x.itertext()) for k in ['AbstractText','AccessionNumber','CoiStatement'] for x in root.findall('.//'+k))
    keys=set(re.findall(r'IRCT\d+[A-Z0-9]*',t.upper()))&allids
    for key in sorted(keys or {'unparsed'}):out.writerow([pmid,key,'|'.join(sorted(set(re.findall(r'NCT\d{8}',t.upper())))),title,'asthma' in title.lower(),'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
  assert parsed==found
if __name__=='__main__':search()
