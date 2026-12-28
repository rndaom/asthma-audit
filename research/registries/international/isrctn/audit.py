from pubmed import *
import collections,hashlib,itertools,glob

def writer(name,fields):
  out=csv.writer(open(name+'.csv','w',newline=''),lineterminator='\n')
  out.writerow(fields.split())
  return out

def numbers(s):
  return {'ISRCTN'+m for m in re.findall(r'ISRCTN[\s:,.#-]*(\d{8})(?!\d)',s,re.I)}

def norm(s):
  return re.sub(r'[^a-z0-9]','',s.lower())

def trial_index():
  linked=collections.defaultdict(dict)
  titles=collections.defaultdict(set)
  for f in sorted(glob.glob('../../scratch/condition[0-9]*'))+['../../scratch/supplement0']:
    for s in json.load(open(f))['studies']:
      i=s['protocolSection']['identificationModule']
      n=i['nctId']
      for k in ('briefTitle','officialTitle'):
        if k in i: titles[norm(i[k])].add(n)
      for iss in numbers(str(i)):
        linked[iss][n]='registry identifier'
      for r in i.get('secondaryIdInfos',[]):
        if r.get('domain','').upper()=='ISRCTN':
          if re.fullmatch('[0-9]{8}',r['id']):linked['ISRCTN'+r['id']][n]='registry domain and number'
          elif r['id'].isdigit():print('Short domain number',n,r['id'])
  return linked,titles

def articles(ids):
  initial=dict(pubmed())
  extra=set()
  ids=sorted(ids)
  for i in range(0,len(ids),65):
    q=' OR '.join(ids[i:i+65])
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+p.urlencode({'term':q,'db':'pubmed','retmax':9999,'retmode':'json'})
    r=json.loads(get(url,'reverse'+hashlib.md5(q.encode()).hexdigest()[:12]))['esearchresult']
    assert len(r['idlist'])==int(r['count'])
    extra.update(r['idlist'])
  print('reverse found',len(extra),'new',len(extra-initial.keys()))
  new=sorted(extra-initial.keys())
  initial.update(fetch(new,'added'+hashlib.md5(str(new).encode()).hexdigest()[:10]))
  return initial

def info(x):
  return text(x,'ArticleTitle'),text(x,'AbstractText'),text(x,'AccessionNumber')

def run():
  r=registry()
  ct,titles=trial_index()
  core={i for i,x in r.items() if 'asthma' in str(x.get('title','')).lower() and not re.search(r'non[- ]?asthma',str(x.get('title','')),re.I)}
  pubids=set()
  for pmid,x in pubmed():
    pubids.update(numbers(' '.join(info(x))))
  print('registry',len(r),'core',len(core),'PubMed ids',len(pubids),'ct',len(ct))
  papers=articles(core|pubids|ct.keys())
  out=writer('links','PMID ISRCTN evidence title source_type article_disposition URL')
  refs=collections.defaultdict(set)
  ctinv={r['NCT'] for r in csv.DictReader(open('../../inventory.csv'))}
  for pmid,x in sorted(papers.items()):
    title,ab,si=info(x)
    ids=numbers(' '.join((title,ab,si)))
    article='protocol or design' if re.search('protocol|design and rationale|rationale and design',title,re.I) else 'no abstract' if not ab else 'candidate only'
    for i in sorted(ids or ['']):
      ev=[]
      if i:
        if i in numbers(title+' '+ab):ev.append('text')
        if i in numbers(si):ev.append('index')
        refs[i].add(pmid)
        if len(ids)==1:
          for n in set(re.findall('NCT[0-9]{8}',ab+' '+si))&ctinv:
            ct[i].setdefault(n,'same paper candidate')
      out.writerow([pmid,i,'+'.join(ev),title,text(x,'PublicationType'),article if i else 'no complete ID','https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
  out=writer('inventory','ISRCTN title DOI_created registry_title_asthma CTgov CT_basis PubMed disposition registry DOI')
  for i in sorted(core|refs.keys()|ct.keys()):
    item=r.get(i,{})
    title=' '.join(item.get('title',[]))
    if norm(title):
      for n in titles.get(norm(title),[]):ct[i].setdefault(n,'matching title candidate')
    if i in core:state='asthma title'
    elif i in ct:state='CT identifier or co-mention'
    else:state='publication context only, possibly incidental'
    if not item:state+=' / DOI absent'
    if not refs[i]:state+=' / no PubMed ID match'
    out.writerow([i,title,item.get('created',{}).get('date-time','')[:10],i in core,'|'.join(sorted(ct[i])),'|'.join(ct[i][n] for n in sorted(ct[i])),'|'.join(sorted(refs[i])),state,'https://www.isrctn.com/'+i,'https://doi.org/'+item['DOI'] if item else ''])
if __name__=='__main__':run()
