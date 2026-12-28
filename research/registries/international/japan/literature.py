import time,urllib.request,urllib.parse,json,gzip,csv,re,xml.etree.ElementTree as ET
from pathlib import Path
q='(asthma OR asthmatic*) AND (jRCT* OR UMIN* OR JapicCTI* OR JPRN* OR Japic*)'
def get(endpoint,params,name):
  path=Path('scratch')/name
  if not path.exists():
    time.sleep(3)
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'+endpoint+'.fcgi?'+urllib.parse.urlencode({'db':'pubmed',**params})
    for delay in (15,35,90):
      try:
        content=urllib.request.urlopen(url,timeout=50).read()
        break
      except urllib.error.HTTPError as error:
        if error.code!=429: raise
        time.sleep(delay)
    else: raise RuntimeError('rate limited')
    path.write_bytes(content)
  return path.read_bytes()
if __name__=='__main__':
  data=json.loads(get('esearch',dict(term=q,retmode='json',retmax=9999),'search'))['esearchresult']
  print(data['count'],data['querytranslation'][:500],flush=True)
  assert int(data['count'])==len(data['idlist'])<1000
  for i in range(0,len(data['idlist']),90):
    print(i,len(ET.fromstring(get('efetch',dict(id=','.join(data['idlist'][i:i+90]),retmode='xml'),str(i)+'.xml'))),flush=True)
