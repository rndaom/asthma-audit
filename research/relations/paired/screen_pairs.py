"""Rebuild the paired erratum inventory using the direct snapshot and notice metadata."""
from pathlib import Path
from collections import defaultdict, Counter
from urllib.request import urlopen
from urllib.parse import urlencode
import csv, gzip, hashlib, html, json, re, time, sys

here = Path(__file__).resolve().parent
root = here.parents[2]
def read(file):
  with file.open(encoding='utf-8-sig') as f:
    return list(csv.DictReader(f))
def save(name, rows):
  with (here/name).open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
def text(x):
  return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', x or '')).split())

pairs = [r for r in read(here.parent/'actions.csv') if r['event']=='erratum' and not (r['target_history'] or r['linked_history'])]
assert len(pairs) == len({(r['target'],r['linked_record']) for r in pairs}) == 626
linked = sorted({r['linked_record'].split(':')[1] for r in pairs})
def retrieve():
  records = {}
  for i in range(0,len(linked),60):
    wanted = linked[i:i+60]
    query = 'SRC:MED AND ('+' OR '.join('EXT_ID:'+v for v in wanted)+')'
    url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urlencode(dict(query=query,format='json',resultType='core',pageSize=100))
    for delay in [1,4,15]:
      time.sleep(delay)
      try:
        data=json.load(urlopen(url,timeout=45))
        break
      except OSError as exc:
        print(i,exc,flush=True)
    else:
      raise RuntimeError(i)
    for r in data['resultList']['result']:
      assert r['id'] in wanted
      refs = r.get('commentCorrectionList',{}).get('commentCorrection',[])
      records[r['id']] = dict(pmid=r['id'],year=r.get('pubYear',''),doi=r.get('doi',''),pmcid=r.get('pmcid',''),title=text(r.get('title')),oa=r.get('isOpenAccess',''),has_abstract=int(bool(r.get('abstractText'))),reverse='|'.join(str(c['id']) for c in refs if c.get('id') and c['type']=='Erratum for'),journal=r.get('journalInfo',{}).get('journal',{}).get('medlineAbbreviation',''))

    print(i,len(records),flush=True)
  save('notices.csv',[records[v] for v in sorted(records)])
if '--retrieve' in sys.argv:
  retrieve()

def collect_targets():
  needed = {p['target'] for p in pairs}
  targets = []
  digest = hashlib.sha256()
  for i in range(225):
    data=gzip.decompress((root/'.local/direct'/f'{i:05d}.json.gz').read_bytes())
    digest.update(data)
    for r in json.loads(data):
      key=r['source']+':'+r['id']
      if key in needed:
        needed.remove(key)
        targets.append(dict(target=key,title=text(r.get('title')),doi=r.get('doi',''),pmcid=r.get('pmcid',''),year=r.get('pubYear',''),types='|'.join(r.get('pubTypeList',{}).get('pubType',[]))))
  assert not needed and digest.hexdigest()==json.loads((here.parent/'snapshot.json').read_text())['uncompressed_pages_sha256']
  save('targets.csv',sorted(targets,key=lambda x:x['target']))
if '--collect' in sys.argv:
  collect_targets()

def prior():
  index=defaultdict(set)
  for file in [root/'research/notices/extension/extension_dispositions.csv',root/'research/notices/extension-next/extension_next_dispositions.csv']:
    for r in read(file):
      ref=r.get('ext_id') or r['ext_next_id']
      for key in [r['source']+':'+r['record_id'],r['doi'],r['pmcid']]:
        if key: index[key.lower()].add(ref)
      for key in [r['target_or_related_id'].replace('PMID:','MED:'),r['target_or_related_doi']]:
        if key: index[key.lower()].add(ref+'*')
  for row in read(root/'research/notices/reconciliation/reconciliation_master.csv'):
    for key in [row['doi'],row['pmcid']]:
      if key: index[key.lower()].add(row['recon_id'])
  return index
def combine():
  ix=prior()
  t={r['target']:r for r in read(here/'targets.csv')}
  n={'MED:'+r['pmid']:r for r in read(here/'notices.csv')}
  def match(key,row):
    return '|'.join(sorted(set.union(*(ix[v.lower()] for v in [key,row.get('doi',''),row.get('pmcid','')]))))
  out=[]
  checks={r['pmid']:r for r in read(here/'checks.csv')}
  for r in pairs:
    x,y=r['target'],r['linked_record']
    a,b=t[x],n.get(y,{})
    review=checks.get(y[4:],{})
    asthma='asthma' in a['title'].lower()
    out.append(dict(target=x,notice=y,asthma_title=int(asthma),asthma_word=int(bool(re.search(r'\basthma\w*',a['title'],re.I))),target_oa=r['target_oa'],target_prior=match(x,a),notice_prior=match(y,b),reverse_link=int(x[4:] in b.get('reverse','').split('|')),notice_pmcid=b.get('pmcid',''),notice_doi=b.get('doi',''),target_url=r['target_url'],notice_url=r['linked_url'],
                    assessment=review.get('assessment','title_priority' if asthma else 'metadata_only'),
                    source=review.get('evidence',''),note=review.get('note','')))
  assert all(k in linked for k in checks)
  assert sum(x['reverse_link'] for x in out)==625
  assert len(n)==621
  save('pairs.csv',out)
if (here/'notices.csv').exists():
  combine()
