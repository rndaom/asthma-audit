"""Compare two linked corrections and the original articles without retaining personal data."""
from inspect_notices import u, base, csv
from xml.etree import ElementTree as ET
import json, time

url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=37524574,35247778,36030690,37544812&retmode=xml'
root=ET.fromstring(u.urlopen(url,timeout=20).read())
papers={x.findtext('.//PMID'):x for x in root.findall('PubmedArticle')}
def names(k):
  return [(v.findtext('LastName'),v.findtext('ForeName')) for v in papers[k].findall('.//Author')]
rows=[]
for k in ['37524574','37544812']:
  ref=papers[k]
  doi=ref.findtext(".//ArticleId[@IdType='doi']")
  cr='https://api.crossref.org/works/'+doi
  message=json.load(u.urlopen(cr,timeout=15))['message']
  links=[r['DOI'] for r in message['update-to'] if r['type']=='erratum']
  for other in ['36030690','35247778']:
    t=papers[other]
    pubmed=ref.findtext(".//CommentsCorrections[@RefType='ErratumFor']/PMID")==other
    crossref=t.findtext(".//ArticleId[@IdType='doi']") in links
    title=t.findtext('.//MedlinePgn') in ref.findtext('.//ArticleTitle')
    rows.append([k,other,pubmed,crossref,title,len(names(k)),len(names(other)),len(set(names(k))&set(names(other))),names(k)==names(other),cr])
  time.sleep(1)
with (base/'target_check.csv').open('w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('notice candidate pubmed_link crossref_link article_number_in_title notice_authors candidate_authors exact_matches same_ordered_list crossref_url'.split())
  w.writerows(rows)
