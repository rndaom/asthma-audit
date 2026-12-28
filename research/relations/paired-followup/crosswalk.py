"""Compare identifiers frozen in the erratum list to PubMed and Crossref."""
import csv, json, time, re, html
from xml.etree import ElementTree as ET
from inspect_notices import base, selected, u

def match_ids():
  rows=selected()
  ids=[r['notice'][4:] for r in rows]
  paper={r['notice_doi']:r for r in rows if r['notice_doi']}
  paper['10.20452/pamw.3226']=next(x for x in rows if x['notice']=='MED:26787635')
  paper['10.20452/pamw.2924']=next(x for x in rows if x['notice']=='MED:26181654')
  pm=ET.fromstring(u.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&dbfrom=pubmed&retmode=xml&id='+','.join(ids),timeout=25).read())
  rec={a.findtext('.//PMID'):a for a in pm.findall('PubmedArticle')}
  assert set(rec)==set(ids)
  cr={}
  for i in range(0,92,20):
    time.sleep(3)
    query=','.join('doi:'+doi for doi in list(paper)[:92][i:i+20])
    result=json.load(u.urlopen('https://api.crossref.org/works?filter='+query+'&select=DOI,abstract,title&rows=25',timeout=20))
    cr.update({r['DOI'].lower():r for r in result['message']['items']})
  for doi in list(paper)[92:]:
    time.sleep(2)
    cr[doi]=json.load(u.urlopen('https://api.crossref.org/works/'+doi,timeout=12))['message']
  assert set(cr)==set(paper)
  with (base/'metadata.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('notice pmid_target_confirmed pubmed_doi checked_doi issue pages crossref_title crossref_has_abstract'.split())
    for d,r in paper.items():
      n=r['notice'][4:]
      a,b=rec[n],cr[d]
      refs=[v.findtext('PMID') for v in a.findall('.//CommentsCorrections') if v.attrib.get('RefType')=='ErratumFor']
      title=html.unescape(re.sub('<[^>]+>',' ', ' '.join(b.get('title',[]))))
      w.writerow([n,int(r['target'][4:] in refs),a.findtext(".//ArticleId[@IdType='doi']",'').lower(),d,a.findtext('.//Issue',''),a.findtext('.//MedlinePgn',''),' '.join(title.split()),int(bool(b.get('abstract')))])
if __name__=='__main__':
  match_ids()
