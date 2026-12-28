import sys,re,csv,urllib.parse
from pathlib import Path
sys.path.insert(0,'../..')
from fetch import request
from literature import articles
from inventory import content
from outcomes import writer
q='(asthma[tiab] OR asthmatic*[tiab]) AND (NTR*[tiab] OR "Netherlands Trial Register"[tiab] OR "Dutch Trial Register"[tiab] OR "trialregister.nl"[tiab] OR "Netherlands Trial Registry"[tiab] OR "Netherlands Trial Register"[si])'
url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))
r=request('nl',url)['esearchresult']
assert len(r['idlist'])==int(r['count'])
print('total',len(r['idlist']))
out=writer('papers','PMID identifiers title DOI URL')
with open('scratch/abstracts','w') as f:
  for pid,p in articles(r['idlist']):
    title=content(p,'ArticleTitle')
    ab=content(p,'AbstractText')
    text=title+' '+ab+' '+content(p,'AccessionNumber')
    codes=sorted(set(re.sub('[ .:#-]','',x.upper()) for x in re.findall(r'\b(?:NTR|NL)[ .:#-]*\d{2,5}\b',text,re.I)))
    print(pid,text,file=f)
    out.writerow([pid,'|'.join(codes),title,p.findtext('.//PubmedData/ArticleIdList/ArticleId[@IdType="doi"]',''),'https://pubmed.ncbi.nlm.nih.gov/'+pid+'/'])
