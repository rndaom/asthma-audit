from retrieve import *
import re,collections,hashlib

def dois(text):
  return set(x.lower().rstrip('.,;') for x in re.findall(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+',text))

def ids(text):
  return set('ACTRN'+x for x in re.findall(r'(?<!\d)(126\d{11})(?!\d)',text,re.I))

def registry():
  return {'ACTRN'+r['number']:r for r in json.loads((cache/'screen').read_text()).values()}

def articles():
  base='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
  trials=registry()
  papers={r.findtext('./*/PMID'):r for r in pubmed()}
  explicit=set()
  codes=set()
  for r in trials.values():
    text=r['publication']+' '+' '.join(' '.join(x[2:4]) for x in r['sources'])
    explicit.update(re.findall(r'(?:pubmed(?:\.ncbi\.nlm\.nih\.gov)?/|pmid[: ]+)(\d{6,9})',text,re.I))
    codes.update(dois(text))
  for queue,block in [(sorted(trials),52),([n[5:] for n in sorted(trials)],65),(['"'+d+'"[doi]' for d in sorted(codes)],20)]:
    for i in range(0,len(queue),block):
      query=' OR '.join(queue[i:i+block])
      key=hashlib.sha256(query.encode()).hexdigest()[:12]
      url=base+'esearch.fcgi?'+p.urlencode(dict(term=query,db='pubmed',retmax=9999,retmode='json'))
      result=json.loads(fetch(key,url).read_bytes())['esearchresult']
      assert int(result['count'])==len(result['idlist'])
      explicit.update(result['idlist'])
      print(i,len(result['idlist']),len(explicit),flush=True)
  candidates=sorted(explicit-papers.keys())
  for i in range(0,len(candidates),100):
    q=','.join(candidates[i:i+100])
    doc=fetch('pub-extra-'+hashlib.sha256(q.encode()).hexdigest()[:12],base+'efetch.fcgi?db=pubmed&retmode=xml&id='+q)
    for r in ET.parse(doc).getroot():
      papers[r.findtext('./*/PMID')]=r
  print('papers',len(papers),'unreturned',explicit-papers.keys())
  return papers
if __name__=='__main__':articles()
