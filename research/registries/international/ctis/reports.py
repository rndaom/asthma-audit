from fetch import *
import subprocess

def results(d):
  return [x for x in d.get('documents',[]) if x.get('documentTypeLabel','').startswith('Summary of results')]

def document(e,x):
  return base+'documents/'+e+'/'+x['uuid']+'/download'

def fetch_pdf(e,x):
  f=cache/(x['uuid']+'.pdf')
  if not f.exists():
    time.sleep(1.5)
    r=session.get(document(e,x),timeout=40)
    r.raise_for_status()
    if r.content.startswith(b'{'):
      r=session.get(r.json()['url'],timeout=60)
      r.raise_for_status()
    if not r.content.startswith(b'%PDF'):
      print(e,'not PDF',r.content[:30]);return
    f.write_bytes(r.content)
  ftxt=f.with_suffix('.txt')
  if not ftxt.exists():
    subprocess.run(['pdftotext','-layout',str(f),str(ftxt)],check=True)
  return ftxt

if __name__=='__main__':
  for e,t in inventory().items():
    if t['resultsFirstReceived']!='Yes':continue
    if not (cache/(e+'.json')).exists():continue
    d=record(e)
    for x in results(d):
      try:print(e,t.get('shortTitle'),fetch_pdf(e,x),flush=True)
      except requests.RequestException as err:print(e,str(err).split(' for url')[0],flush=True)
