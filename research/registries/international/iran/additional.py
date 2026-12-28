from match import query
import xml.etree.ElementTree as ET
pmids='33628717,28210282,32411260,24250478,30509713,26083948,29724395'
for p in ET.fromstring(query('additional',dict(id=pmids,retmode='xml'),'efetch')):
 print(p.findtext('.//PMID'),p.findtext('.//ArticleId[@IdType="pmc"]'),' '.join(''.join(x.itertext()) for x in p.findall('.//AbstractText'))[-950:])
