"""Check public notice URLs for the remaining asthma-title pairs."""
from pathlib import Path
import csv, re, time, html, urllib.request as u, urllib.error as e
base=Path(__file__).resolve().parent
def read(file):
  with (base/file).open() as f:
    return list(csv.DictReader(f))
def selected():
  rows=[r for r in read('../paired/pairs.csv') if r['asthma_title']=='1' and r['assessment'] in ('title_priority','access_limited','methods_title_only','author_title_only')]
  assert len(rows)==len({x['notice'] for x in rows})==94
  return rows
def get(url):
  try:
    f=u.urlopen(url,timeout=9)
    raw=f.read(2200000)
    s=raw.decode('utf8',errors='replace')
    if raw.startswith(b'%PDF'): return (f.url,'PDF','')
    s=re.sub('<(script|style)[^>]*>.*?</\\1>', ' ',s,flags=re.S|re.I)
    txt=' '.join(html.unescape(re.sub('<[^>]+>',' ',s)).split())
    if 'linkinghub.elsevier.com' in f.url: return (f.url,'HTTP 200 redirect page',txt)
    if 'checking your browser' in txt.lower() or 'just a moment' in txt.lower(): return (f.url,'HTTP 200 browser check','')
    return f.url,'HTTP '+str(f.status),txt
  except e.HTTPError as ex: return ex.url,'HTTP '+str(ex.code),''
  except OSError as ex: return url,type(ex).__name__,''
sites={'jaci':'www.jacionline.org','jaip':'www.jaci-inpractice.org','chest':'journal.chestnet.org','anai':'www.annallergy.org','annemergmed':'www.annemergmed.com'}
def journal_url(doi,pii):
  key=doi.split('.')[2] if '10.1016/j.' in doi else ''
  if pii.startswith('S') and len(pii)==17:
    part=pii[:5]+'-'+pii[5:9]+'('+pii[9:11]+')'+pii[11:16]+'-'+pii[16]
    if key in sites: return 'https://'+sites[key]+'/article/'+part+'/fulltext'
    for code,slug in [('S0140','lancet'),('S2213','lanres'),('S2352','lanchi')]:
      if pii.startswith(code): return 'https://www.thelancet.com/journals/'+slug+'/article/PII'+part+'/fulltext'
  return 'https://www.sciencedirect.com/science/article/pii/'+pii
if __name__=='__main__':
  with (base/'access.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('notice initial final result second second_result'.split())
    for r in sorted(selected(),key=lambda x:x['notice'] not in ['MED:40825604','MED:42753763']):
      pmid=r['notice'][4:]
      doi=r['notice_doi']
      url='https://doi.org/'+doi if doi else 'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'
      final,status,a=get(url)
      second=code=''
      if 'linkinghub.elsevier.com' in final:
        second=journal_url(doi,final.split('/')[-1].split('?')[0])
        _,code,a=get(second)
      w.writerow([pmid,url,final,status,second,code])
      f.flush()
      if a: print(pmid,len(a),a[:140],flush=True)
      time.sleep(.65)
