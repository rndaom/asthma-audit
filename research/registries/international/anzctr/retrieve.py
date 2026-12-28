from pathlib import Path
import subprocess,json,urllib.parse as p,time,xml.etree.ElementTree as ET
from html.parser import HTMLParser

cache=Path('scratch')
cache.mkdir(exist_ok=True)
url='https://www.anzctr.org.au/TrialSearch.aspx'
class Form(HTMLParser):
  def __init__(self):
    super().__init__()
    self.form={}
  def handle_starttag(self,t,a):
    d=dict(a)
    if t=='input' and 'name' in d and d.get('type')=='hidden':
      self.form[d['name']]=d.get('value','')

def fetch(name,target,extra=()):
  path=cache/name
  if not path.exists():
    time.sleep(5)
    subprocess.run(['curl','-fsSL','--retry','3','--retry-delay','25','--max-time','120',*extra,target,'-o',str(path)],check=True)
  return path

def search(term='asthma',prefix='',registry='',condition=''):
  cookies=str(cache/(prefix+'cookies'))
  page=fetch(prefix+'form',url,['-c',cookies])
  for dest,fields in [('post',{'SearchSubmit':'SEARCH'}),('download',{'btnDownload':'DOWNLOAD','drpDwnLstDownload':'all.xls'})]:
    f=Form()
    f.feed(page.read_text())
    f.form.update({'ctl00$body$'+k:v for k,v in dict(searchTxtBx=term,registryRdBtnLst=registry,healthConditionTxtBx=condition,**fields).items()})
    data=cache/(prefix+'body')
    data.write_text(p.urlencode(f.form))
    page=fetch(prefix+dest,url,['-b',cookies,'--data-binary','@'+str(data)])
  return page

def pubmed():
  base='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
  query='(asthma OR asthmatic*) AND (ACTRN126*[All Fields] OR ANZCTR[si] OR ANZCTR[tiab] OR "Australian New Zealand Clinical Trials Registry"[tiab])'
  result=json.loads(fetch('pub',base+'esearch.fcgi?'+p.urlencode(dict(term=query,db='pubmed',retmax=9999,retmode='json'))).read_bytes())['esearchresult']
  assert int(result['count'])==len(result['idlist'])
  for i in range(0,len(result['idlist']),100):
    link=base+'efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(result['idlist'][i:i+100])
    doc=fetch('pub'+str(i),link)
    yield from ET.parse(doc).getroot()
if __name__=='__main__':
  print(sum(1 for r in pubmed()))
  print(search())
