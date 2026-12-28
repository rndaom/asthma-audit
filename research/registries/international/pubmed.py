from crosswalk import pattern,writer,content,ids
from fetch import request
from literature import articles
import urllib.parse
q='(asthma[tiab] OR asthmatic*[tiab]) AND (ISRCTN*[tiab] OR ACTRN*[tiab] OR DRKS*[tiab] OR IRCT*[tiab] OR UMIN*[tiab] OR ChiCTR*[tiab] OR PACTR*[tiab] OR CTRI[tiab] OR TCTR*[tiab] OR jRCT*[tiab] OR EudraCT[tiab] OR ISRCTN[si])'
url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))
r=request('nonus',url)['esearchresult']
assert len(r['idlist'])==int(r['count'])
def run():
  out=writer('international/reverse-papers','PMID identifier concurrent_NCT title URL')
  for pmid,p in articles(r['idlist']):
    title=content(p,'ArticleTitle') or content(p,'BookTitle')
    text=' '.join([title,content(p,'AbstractText'),content(p,'AccessionNumber')])
    for token in sorted(set(pattern.findall(text)) or {'unparsed'}):
      out.writerow([pmid,token,','.join(sorted(ids(text))),title,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])

if __name__=='__main__': run()
