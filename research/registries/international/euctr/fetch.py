from pathlib import Path
import urllib.request as urllib
from time import sleep
import re
root='https://www.clinicaltrialsregister.eu/ctr-search/'
cache=Path('scratch')
cache.mkdir(exist_ok=True)
def fetch(name,url,check):
  file=cache/name
  if not file.exists():
    for pause in (2,15,45):
      sleep(pause)
      try:
        with urllib.urlopen(root+url,timeout=90) as r: raw=r.read()
        if check not in raw:raise ValueError(str(raw[:90]))
        file.write_bytes(raw)
        break
      except Exception as e: print(name,e,flush=True)
  return file.read_text(errors='replace')

def pages(art=False):
  for page in range(1,21 if art else 64):
    name=('art' if art else 'main')+str(page)
    url='search?query=asthma'+('&art45=1' if art else '')+'&page='+str(page)
    raw=fetch(name,url,b'art45Table940' if art else b'Displaying page')
    if not art: assert f'Displaying page {page} of ' in raw
    else: assert f'<strong>{page}</strong>' in raw
    print(name,len(raw),flush=True)
    yield page,root+url,raw

if __name__=='__main__':
  for art in [False,True]:
    for _ in pages(art):pass

  for page in [18,19]:
    fetch(f'recheck{page}',f'search?query=Asthma&page={page}',b'Displaying page')
