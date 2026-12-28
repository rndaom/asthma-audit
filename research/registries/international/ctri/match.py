from extract import *
from collections import defaultdict,Counter
def norm(t):
  return re.sub('[^a-z0-9]','',t.lower())
def lookup():
  titles=defaultdict(set)
  codes=defaultdict(set)
  for f in glob.glob('../../scratch/condition*')+['../../scratch/supplement0']:
    for a in json.load(open(f))['studies']:
      m=a['protocolSection']['identificationModule']
      n=m['nctId']
      for title in [m.get('briefTitle',''),m.get('officialTitle','')]:
        if len(norm(title))>=45:titles[norm(title)].add(n)
      for identifier in [m.get('orgStudyIdInfo',{})]+m.get('secondaryIdInfos',[]):
        token=identifier.get('id','').strip().lower()
        if (len(token)>=7 or re.fullmatch(r'\d{3}\.\d{3}',token)) and re.search(r'\d{2}',token):codes[token].add(n)
  return titles,codes
def match(m,lookup):
  titles,code=lookup
  names=set().union(*(titles.get(norm(m[k]),set()) for k in ['Public title','Scientific title']))
  secondary=m['Secondary ID'].lower()
  direct=set(re.findall(r'nct\d{8}',secondary))
  protocol=defaultdict(set)
  for tok,studies in code.items():
    if tok in secondary and re.search(r'(?<![a-z0-9])'+re.escape(tok)+r'(?![a-z0-9])',secondary):
      for n in studies:
        protocol[n].add(tok)
  return {x.upper() for x in direct},dict(protocol),names
if __name__=='__main__':
  db=lookup()
  for m in who_download():
    if not m.get('diagnosis'):
      a,b,c=match(m,db)
      if a or b or c:print(m['TrialID'],a,b,c,m['Public title'][:30])
