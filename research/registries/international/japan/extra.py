from link import *
def keys():
  out={}
  for n,(scope,r) in json.load(open('scratch/selected')).items():
    p=r[103]
    query=set(re.findall('(?:pubmed/|pubmed.ncbi.nlm.nih.gov/|PMID[ :]+)([0-9]{7,9})',p,re.I))
    query.update(d.rstrip('.') for d in re.findall('10[.][0-9]{4,6}/[a-zA-Z0-9_.-]+',p))
    query.update(d.replace('(','').replace(')','').replace('-','') for d in re.findall('S[0-9()-]{16,23}X?',p))
    if query:out[n]=sorted(query)
  return out
if __name__=='__main__':
  k=keys()
  ids=set(y for x in k.values() for y in x if y.isdigit())
  ids.add('40391128')
  query=' OR '.join(chr(34)+x+chr(34)+'[aid]' for xs in k.values() for x in xs if not x.isdigit())
  r=json.loads(get('esearch',dict(term=query,retmax=9999,retmode='json'),'aid2'))['esearchresult']
  assert int(r['count'])<50
  ids.update(r['idlist'])
  existing={a.findtext('./*/PMID') for f in Path('scratch').glob('*.xml') if f.stem not in ('linked','reach') for a in ET.parse(f).getroot()}
  ids=sorted(ids-existing)
  print('candidates',len(k),'additional',len(ids))
  if ids:get('efetch',dict(id=','.join(ids),retmode='xml'),'linked.xml')
