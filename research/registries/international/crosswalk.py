import itertools, re, os, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,os.getcwd())
from fetch import studies,supplement
from outcomes import writer
from inventory import publications,content,ids

pattern=re.compile(r'(?<![A-Z0-9])(?:ISRCTN\s*\d{8}|ACTRN\s*\d{14}|UMIN(?:-CTR)?\s*\d{9}|jRCT[a-zA-Z]?\d{9,12}|JapicCTI[- ]?\d{6}|CTRI/\d{4}/\d{2}/\d{5,7}|ChiCTR[-A-Za-z0-9]{8,22}|IRCT\d{8}[A-Za-z0-9-]{3,24}|DRKS\d{8}|KCT\d{7}|PACTR\d{12,20}|RBR-[a-z0-9]{5,12}|NTR\d{3,6}|SLCTR/\d{4}/\d{3}|TCTR\d{10,16}|(?:19|20)\d{2}-\d{6}-\d{2}(?:-\d{2})?)(?!\d)',re.I)
def run():
  out=writer('international/secondary-ids','NCT cohort sponsor_protocol index identifier type domain normalized registry')
  mentions=writer('international/paper-ids','PMID identifier concurrent_NCT title URL')
  for n,l,s in itertools.chain(studies(),supplement()):
    m=s['protocolSection']['identificationModule']
    org=m.get('orgStudyIdInfo',{}).get('id','')
    for i,r in enumerate(m.get('secondaryIdInfos',[]),1):
      token=r['id']
      out.writerow([n,l,org,i,token,r.get('type'),r.get('domain'),'|'.join(t.upper().replace(' ','') for t in pattern.findall(token)),'https://clinicaltrials.gov/study/'+n])
    if pattern.search(org):
      out.writerow([n,l,org,'org',org,'org','','|'.join(t.upper().replace(' ','') for t in pattern.findall(org)),'https://clinicaltrials.gov/study/'+n])
  for pmid,p in publications():
    title=content(p,'ArticleTitle') or content(p,'BookTitle')
    text=' '.join([title,content(p,'AbstractText'),content(p,'AccessionNumber')])
    for token in sorted(set(pattern.findall(text))):
      mentions.writerow([pmid,token,','.join(sorted(ids(text))),title,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
if __name__=='__main__':run()
