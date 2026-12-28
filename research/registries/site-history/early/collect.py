import json, re, csv, gzip, glob, xml.etree.ElementTree as ET
from pathlib import Path
cache=Path('scratch')
cache.mkdir(exist_ok=True)
ids=['NCT00079937','NCT00337675','NCT00783198','NCT01197794']
for n in ids:
 s=json.load(open('../scratch/'+n+'.json'))
 p=s['protocolSection'];r=s['resultsSection']
 print(n,p['identificationModule'].get('orgStudyIdInfo'),p['identificationModule'].get('secondaryIdInfos'))
 f=r['participantFlowModule']
 print(f.get('preAssignmentDetails'),str(f['periods'][0]['milestones'])[:1000])
 for i,m in enumerate(r['outcomeMeasuresModule']['outcomeMeasures'],1):
  if m['type']=='PRIMARY':
   print(i,m['title'],m.get('populationDescription'),str(m.get('denoms')),str(m.get('classes'))[:550],str(m.get('analyses'))[:860])
 print(r.get('moreInfoModule',{}).get('limitationsAndCaveats'))
for f in glob.glob('../../scratch/*.xml.gz'):
 for p in ET.fromstring(gzip.open(f).read()):
  k=p.findtext('./*/PMID')
  if k in ['19910033','21624752','23706715','29765200']:
   print(k,[x.text for x in p.findall('./PubmedData/ArticleIdList/ArticleId')],[(x.get('RefType'),x.findtext('PMID')) for x in p.findall('.//CommentsCorrections')])
   (cache/k).write_text(' '.join(''.join(x.itertext()) for x in p.findall('.//AbstractText')))
