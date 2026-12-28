from fetch import request,base
from outcomes import writer
from literature import linked
from extra import extra
from reverse import reverse
from inventory import content,ids,publications
import itertools,csv,urllib.parse,hashlib

def audit():
  docs={}
  notices=writer('publication-notices','PMID publication_type relation linked_PMID URL')
  differences=writer('index-differences','PMID text index title URL')
  inv={r['NCT']:r for r in csv.DictReader(open('inventory.csv'))}
  for pmid,p in publications():
    if pmid in docs: continue
    title=content(p,'ArticleTitle') or content(p,'BookTitle')
    yr=p.findtext('.//PubDate/Year','') or p.findtext('.//PubDate/MedlineDate','')[:4] or p.findtext('.//ArticleDate/Year','')
    text=ids(title+' '+content(p,'AbstractText'))
    si=ids(content(p,'AccessionNumber'))
    docs[pmid]=yr
    url='https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'
    if text and si and not text&si and (text|si)&inv.keys():
      differences.writerow([pmid,','.join(sorted(text)),','.join(sorted(si)),title,url])
    for rel in p.findall('.//CommentsCorrections'):
      kind=rel.get('RefType','')
      if kind in ['RetractionIn','RetractionOf','ExpressionOfConcernIn','ExpressionOfConcernFor','ErratumIn','ErratumFor','CorrectedandRepublishedIn']:
        notices.writerow([pmid,content(p,'PublicationType'),kind,rel.findtext('PMID'),url])
  links=[r for r in csv.DictReader(open('links.csv')) if r['disposition']=='different ID in PubMed']
  outside=sorted({n for r in links for n in r['other_IDs'].split(',') if n not in inv})
  titles={n:r['title'] for n,r in inv.items()}
  if outside:
    q=','.join(outside)
    url=base+'studies?'+urllib.parse.urlencode({'filter.ids':q,'pageSize':100,'fields':'NCTId,BriefTitle'})
    for s in request('mismatch'+hashlib.sha256(q.encode()).hexdigest()[:10],url)['studies']:
      m=s['protocolSection']['identificationModule']
      titles[m['nctId']]=m['briefTitle']
  out=writer('other-trial-links','NCT PMID paper_year study_start disposition other_ID other_title registry paper')
  for r in links:
    n=r['NCT']
    year=docs[r['paper']]
    start=inv[n]['start']
    reason='Different identifier, shared or prior cohort unresolved'
    if year and start and year<start[:4]:
      reason='Publication predates start, exclude as prospective result'
    for x in r['other_IDs'].split(','):
      out.writerow([n,r['paper'],year,start,reason,x,titles.get(x),inv[n]['URL'],r['URL']])

if __name__=='__main__':audit()
