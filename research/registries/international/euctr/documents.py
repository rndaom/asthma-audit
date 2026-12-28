from priority import *
import subprocess,time,urllib.request
def attachments(e):
  src=(cache/e).read_text()
  return re.findall(r'href="(https://www.clinicaltrialsregister.eu/ctr-search/rest/download/result/attachment/[^"]+)">([^<]+)',src)
def fetchdoc(e,url):
  name=cache/(e+'-'+url.split('/')[-1])
  if not name.exists():
    time.sleep(2)
    with urllib.request.urlopen(url,timeout=50) as r: raw=r.read(8000000)
    if not raw.startswith(b'%PDF') or len(raw)>=8000000:raise ValueError(raw[:30])
    name.write_bytes(raw)
  subprocess.run(['pdftotext','-layout',str(name),str(name)+'.txt'],check=True)
  return name
if __name__=='__main__':
  for size,n,e in targets():
    if not (cache/e).exists():continue
    for u,f in attachments(e):
      print(n,e,u,f,flush=True)
      try:fetchdoc(e,u)
      except Exception as err:print(err)
