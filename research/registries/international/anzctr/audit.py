from papers import *
import csv,glob
def output(path,fields):
  f=csv.writer(open(path+'.csv','w',newline=''),lineterminator='\n')
  f.writerow(fields.split())
  return f

def url(n):
  return 'https://www.anzctr.org.au/Trial/Registration/TrialReview.aspx?ACTRN='+n[5:]
def normal(s):
  return re.sub('[^a-z0-9]','',s.lower())

def audit():
  reg=registry()
  papers=articles()
  candidate=collections.defaultdict(list)
  ct=collections.defaultdict(set)
  names=collections.defaultdict(set)
  for file in glob.glob('../../scratch/condition[0-5]')+['../../scratch/supplement0']:
    for trial in json.load(open(file))['studies']:
      m=trial['protocolSection']['identificationModule']
      for key in ('briefTitle','officialTitle'):
        if m.get(key):names[normal(m[key])].add(m['nctId'])
      for n in ids(str(m)):ct[n].add(m['nctId']+' identifier')
  bydoi=collections.defaultdict(set)
  bypmid=collections.defaultdict(set)
  for n,r in reg.items():
    for key in ('title','scientific'):
      if len(normal(r[key]))>25:ct[n].update(k+' title' for k in names[normal(r[key])])
    for ref in re.findall('NCT[0-9]{8}',str(r['additional'])+r['related']):ct[n].add(ref+' identifier')
    context=r['publication']+' '+' '.join(' '.join(x[2:4]) for x in r['sources'])
    for d in dois(context):bydoi[d].add(n)
    for i in re.findall(r'(?:pubmed(?:\.ncbi\.nlm\.nih\.gov)?/|pmid[: ]+)(\d{6,9})',context,re.I):bypmid[i].add(n)
  links=output('links','pmid title doi ACTRN evidence status abstract URL')
  foreign=json.load(open('scratch/titles'))
  allids={'ACTRN'+r[0] for r in foreign.values()}
  for k,r in sorted(papers.items()):
    def text(key):return ' '.join(''.join(x.itertext()) for x in r.findall('.//'+key))
    title=text('ArticleTitle')
    abstract=text('AbstractText')
    doi=r.findtext('./PubmedData/ArticleIdList/ArticleId[@IdType="doi"]','').lower()
    evidence={'index':ids(text('AccessionNumber')),'text':ids(title+' '+abstract),'registry DOI':bydoi[doi],'registry PMID':bypmid[k]}
    for n in sorted(set.union(*evidence.values()) or ['']):
      basis=' + '.join(x for x in evidence if n in evidence[x])
      if not n:status='no direct match'
      elif n not in reg:status='outside scope' if n in allids else 'identifier unresolved'
      elif 'protocol' in title.lower():status='protocol title'
      elif not abstract:status='no abstract'
      else:status='candidate'
      links.writerow([k,title,doi,n,basis,status,bool(abstract),'https://pubmed.ncbi.nlm.nih.gov/'+k+'/'])
      if n in reg:candidate[n].append((k,status))
  study=output('inventory','ACTRN id scope status study_type target final registered actual_first actual_last timing NCT match_PMIDs results_rows publication_field disposition reason title conditions registry')
  results=output('results','ACTRN field item type DOI or_citation attachment registry')
  outcomes=output('outcomes','ACTRN level number outcome timepoint')
  for n,r in sorted(reg.items()):
    timing='unknown'
    if r['start'] and r['registered']:
      timing='registered after recorded start' if r['start']<r['registered'] else 'on or before start'
    substantive=len(r['publication'])>=20 and not r['publication'].startswith(('This trial has not been published','None publicly','Estimate - details'))
    if r['sources'] or substantive:dis='registry result or publication field present'
    elif candidate[n]:dis='external candidate only'
    else:dis='no matched link'
    study.writerow([n,r['id'],'|'.join(r['hits']),r['status'],r['type'],r['target'],r['final'],r['registered'],r['start'],r['last'],timing,'|'.join(sorted(ct[n])),'|'.join(k for k,status in candidate[n]),len(r['sources']),substantive,dis,r['reason']+' '+r['other'],r['title'],' | '.join(r['health']),url(n)])
    for j,(kind,peer,doi,citation,attach) in enumerate(r['sources'],1):
      results.writerow([n,'STUDY RESULTS',j,kind,doi,citation[:145] if kind=='Study results article' else '',bool(attach),url(n)])
    if substantive:results.writerow([n,'TRIAL publication',1,'legacy field','|'.join(sorted(dois(r['publication']))),r['publication'][:145],False,url(n)])
    count=collections.Counter()
    for level,measure,method,timepoint in r['sample']:
      count[level]+=1
      outcomes.writerow([n,level,count[level],measure,timepoint])
  context=output('context','ACTRN match_fields status title URL')
  for r in json.load(open(cache/'context')):
    n='ACTRN'+r['number']
    context.writerow([n,'|'.join(r['context']),r['status'],r['title'],url(n)])

if __name__=='__main__':audit()
