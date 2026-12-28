import gzip,json,re,csv,html,glob
import xml.etree.ElementTree as ET
from pathlib import Path
import urllib.parse,urllib.request,time
scratch=Path('scratch')
scratch.mkdir(exist_ok=True)
def fetch(name,url):
  path=scratch/name
  if not path.exists():
    time.sleep(5)
    for pause in [15,45,90]:
      try:
        path.write_bytes(urllib.request.urlopen(url,timeout=30).read())
        break
      except OSError as e:
        print(e,flush=True)
        time.sleep(pause)
  return path.read_bytes()
q='(asthma OR asthmatic*) AND (CTRI[All Fields] OR "Clinical Trials Registry India"[All Fields])'
def pubmed():
  u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
  d=json.loads(fetch('search',u+'esearch.fcgi?'+urllib.parse.urlencode(dict(db='pubmed',term=q,retmode='json',retmax=9999))))['esearchresult']
  url=u+'efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(d['idlist'])
  for a in ET.fromstring(fetch('papers',url)):
    title=a.findtext('.//ArticleTitle')
    t=' '.join(''.join(i.itertext()) for i in a.findall('.//AbstractText')+a.findall('.//AccessionNumber')+a.findall('.//Keyword')+a.findall('.//CoiStatement'))
    yield a.findtext('./*/PMID'),title,t

def codes(t):
  return sorted({'CTRI/'+'/'.join(group) for group in re.findall(r'\bCTRI[\s:/-]*(\d{4})[/-]?(\d{2,3}?)[/-]?(\d{5,6})\b',t,re.I)})
def direct():
  for f in sorted(glob.glob('../../../../.local/direct/*.json.gz'))[:74]:
    raw=gzip.open(f).read()
    if b'CTRI' not in raw: continue
    for a in json.loads(raw):
      t=html.unescape(a.get('abstractText',''))
      if codes(t):yield a.get('pmid') or a['id'],a['title'],t
def sources():
  p={k:(title,t) for k,title,t in pubmed()}
  for k,title,t in direct():
    if k not in p:p[k]=(title,t)
  return p

def clean(t):
  return ' '.join(html.unescape(re.sub('<[^>]*>',' ',t)).split())
def who_download():
  import subprocess
  if not (scratch/'india.csv').exists():
    subprocess.run(['python','../who/get.py','india','asthma AND CTRI'],check=True)
  path=scratch/'india.csv'
  csv.field_size_limit(10000000)
  with path.open(errors='replace') as f:
    rr=csv.reader(f)
    header=next(rr)
    for vals in rr:
      if not vals or not vals[0].startswith('CTRI/'):continue
      m=dict(zip(header,vals))
      if len(vals)!=len(header):
        m['diagnosis']='misaligned export'
        m['raw']=vals
      yield m
def detail(code):
  import subprocess
  path=scratch/code.replace('/','-')
  url='https://trialsearch.who.int/Trial2.aspx?TrialID='+code
  if not path.exists():
    time.sleep(3)
    r=subprocess.run(['curl','-fsSL','--max-time','28',url,'-o',str(path)])
    if r.returncode:return {}
  fields={}
  for section,key,text in re.findall('<span id="DataList([0-9]+)_ctl[0-9]+_([^"]*Label)"[^>]*>(.*?)</span>',path.read_text(errors='replace'),re.S):
    fields.setdefault(section+key,[]).append(clean(text))
  return {k:' | '.join(v) for k,v in fields.items()}
def repair(m):
  d=detail(m['TrialID'])
  fields={'Last Refreshed on':'3Last_updatedLabel','Public title':'3Public_titleLabel','Scientific title':'3Scientific_titleLabel','Recruitment Status':'3Recruitment_statusLabel','Primary outcome':'12Outcome_NameLabel','Secondary outcome':'14Outcome_NameLabel','Condition':'8Condition_FreeTextLabel','Date registration':'3Date_registrationLabel','Date enrollement':'3Date_enrollementLabel','Target size':'3Target_sizeLabel','Study type':'3Study_typeLabel','Secondary ID':'16SecondaryIDLabel'}
  out={'TrialID':m['TrialID'],'web address':next((v for v in m.get('raw',[]) if 'ctri.nic.in' in v),''),'diagnosis':'WHO detail' if d.get('3TrialIDLabel')==m['TrialID'] else 'detail unavailable'}
  for k,v in fields.items():
    out[k]=d.get(v,'')
  return out
