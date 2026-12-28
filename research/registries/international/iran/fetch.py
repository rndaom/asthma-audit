import csv,re,urllib.request,urllib.parse,time
from pathlib import Path
cache=Path('scratch')
cache.mkdir(exist_ok=True)
def fetch(file,url,data=None):
 path=cache/file
 if not path.exists():
  time.sleep(2)
  request=urllib.request.Request(url,data=data,headers={'Referer':'https://en.irct.ir/search/result?query=asthma'}) if data else url
  with urllib.request.urlopen(request,timeout=150) as r:
   raw=r.read()
   if len(raw)<200:raise ValueError(url)
   path.write_bytes(raw)
 return path.read_text()
def read(name):
 return list(csv.DictReader(open(name,encoding='utf-8-sig')))
def papers():
 return [x for x in read('../reverse-papers.csv') if x['identifier'].startswith('IRCT')]
def check(number):
 s=fetch(number,'https://en.irct.ir/search/result?query='+number)
 code=re.findall(r'class="result-title"><a href="/trial/(\d+)"',s)
 if len(code)!=1:raise ValueError((number,code))
 url='https://en.irct.ir/trial/'+code[0]
 text=fetch('p043' if code[0]=='48770' else 'trial'+code[0],url)
 assert number in text
 return url,text
if __name__=='__main__':
 fetch('search','https://en.irct.ir/search/result?query=asthma')
 fetch('irct.csv','https://en.irct.ir/search/result/save',b'type=query&data=asthma&format=csv&query=asthma')
 for number in sorted(set(x['identifier'] for x in papers() if x['PMID'] not in ['31420057','33397429','33461602'])):
  try:print(number,check(number)[0],flush=True)
  except Exception as e:print(e,flush=True)
 check('IRCT20250201064582N1')
 for number in ['IRCT2013022412588N1','IRCT20191220045830N1','IRCT20170902036026N3','IRCT201209302695N4','IRCT201408052695N6','IRCT201108042695N3','IRCT138804222118N1']:
  check(number)
 fetch('p043early','https://en.irct.ir/trial/48770?revision=146006')
 fetch('p043rev','https://en.irct.ir/trial/48770?revision=270359')
 fetch('paper','https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2024.1425906/full')
