from screen import *
from fetch import fetch
from urllib.parse import urlencode
def run():
  exact,*_=ctlinks()
  ids=sorted(x for x in exact.keys()-{r['eudract'] for r in read('trials')} if x[5]=='0')
  out=writer('secondary-ids','identifier nct query_page title linked_results protocol disposition')
  for i in range(0,len(ids),18):
    group=ids[i:i+18]
    url='search?'+urlencode({'query':' OR '.join(group)})
    src=fetch('extra'+str(i),url,b'Clinical Trials')
    entries={field(b,'EudraCT Number'):b for b in src.split('<table class="result">')[1:]}
    print(i,len(entries),flush=True)
    assert set(entries.keys())<=set(group)
    for key in group:
      b=entries.get(key,'')
      link=re.search(r'href="(/ctr-search/trial/[^/]+/[^"]+)"',b)
      out.writerow([key,'|'.join(sorted(exact[key])),root+url,field(b,'Full Title'),'/results' in b if b else '', 'https://www.clinicaltrialsregister.eu'+link.group(1) if link else '', 'outside keyword results' if b else 'not found by identifier'])
if __name__=='__main__':run()
