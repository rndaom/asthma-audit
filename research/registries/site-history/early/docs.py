import re,urllib.request,html,time,subprocess
from pathlib import Path
root='https://www.clinicaltrialsregister.eu/ctr-search/trial/'
cache=Path('scratch')
def fetch(name,url):
 f=cache/name
 if not f.exists():
  time.sleep(1.5)
  with urllib.request.urlopen(url,timeout=45) as r:
   raw=r.read(15000000)
   if len(raw)>=15000000:raise ValueError('oversize')
   f.write_bytes(raw)
 return f
def pdf(name,u):
 p=fetch(name+'.pdf',u)
 subprocess.run(['pdftotext','-layout',str(p),str(cache/name)],check=True)
def plain(s):return ' '.join(html.unescape(re.sub('<[^>]+>',' ',s)).split())
if __name__=='__main__':
 for e in ['2015-003538-28','2006-002791-18','2010-020407-73']:
  s=fetch(e,root+e+'/results').read_text()
  v=plain(s);i=v.find('Primary:')
  print(e,v[i:i+320],flush=True)
  for a in re.findall('href="(https://www.clinicaltrialsregister.eu/ctr-search/rest/download/result/attachment/[^"]+)"',s):
   print(a,flush=True)
   try:pdf(e+'-'+a.split('/')[-1],a)
   except Exception as err:print(err)
