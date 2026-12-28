"""Extract the site-exclusion cohort and index dated ClinicalTrials.gov documents."""
import csv
import json
import subprocess
import time
from pathlib import Path
from urllib.request import urlopen

base = Path('scratch')
def cohort():
  with open('../duplicates/quality.csv') as f:
    return {r['NCT']: r for r in csv.DictReader(f) if r['classification'] == 'reported GCP or integrity exclusion'}

def studies():
  selected = cohort()
  found = {}
  for stem in [f'condition{i}' for i in range(6)] + ['supplement0']:
    path=Path('../scratch',stem)
    if not path.exists():
      continue
    for study in json.loads(path.read_bytes())['studies']:
      n = study['protocolSection']['identificationModule']['nctId']
      if n in selected:
        assert n not in found
        found[n] = study
  for n in sorted(selected.keys()-found.keys()):
    local=base/(n+'.json')
    if local.exists():
      found[n]=json.loads(local.read_bytes())
    else:
      time.sleep(1.5)
      with urlopen('https://clinicaltrials.gov/api/v2/studies/'+n,timeout=45) as r:
        found[n]=json.load(r)
    assert found[n]['protocolSection']['identificationModule']['nctId']==n
  assert found.keys() == selected.keys()
  return dict(sorted(found.items()))

def download(n, doc):
  name = doc['filename']
  url = f'https://cdn.clinicaltrials.gov/large-docs/{n[-2:]}/{n}/{name}'
  file = base / 'docs' / f'{n}-{name}'
  if not file.exists():
    try:
      time.sleep(1.25)
      with urlopen(url, timeout=45) as stream:
        data = stream.read()
      assert data[:5] == b'%PDF-'
      file.write_bytes(data)
    except Exception as e:
      print(n, name, str(e), flush=True)
      return url, str(e) or 'unexpected file format'
  dest = file.with_suffix('.txt')
  if not dest.exists():
    subprocess.run(['pdftotext','-layout',str(file),str(dest)], check=True)
  print(n, name, len(dest.read_bytes()), flush=True)
  return url, 'text extracted' if dest.read_text().strip() else 'no text'

if __name__ == '__main__':
  (base / 'docs').mkdir(parents=True, exist_ok=True)
  all_studies = studies()
  for n, study in all_studies.items():
    (base / f'{n}.json').write_text(json.dumps(study,indent=2))
  with open('documents.csv','w') as f:
    w = csv.writer(f)
    w.writerow(['NCT','label','document_date','upload_date','primary_completion','URL','retrieval'])
    for kind in ('hasSap','hasProtocol'):
      for n, study in all_studies.items():
        docs = study.get('documentSection',{}).get('largeDocumentModule',{}).get('largeDocs',[])
        pc = study['protocolSection']['statusModule'].get('primaryCompletionDateStruct',{}).get('date','')
        if not docs and kind == 'hasSap':
          w.writerow([n,'no study document in v2 snapshot','','',pc,f'https://clinicaltrials.gov/study/{n}?tab=results','no file listed'])
        for d in docs:
          if not d[kind] or (kind == 'hasProtocol' and d['hasSap']):
            continue
          url, status = download(n,d)
          w.writerow([n,d['label'],d['date'],d['uploadDate'][:10],pc,url,status])
          f.flush()
