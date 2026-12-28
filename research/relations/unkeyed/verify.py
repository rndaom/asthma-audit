"""Validate row lineage and evidence tiers without the source-page archive."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, hashlib, json, re

here = Path(__file__).resolve().parent
def read(name):
  with (here/name).open(encoding='utf-8-sig') as f:
    return list(csv.DictReader(f))

meta = json.loads((here/'summary.json').read_text())
for file, expected in meta['inputs_sha256'].items():
  assert hashlib.sha256((here.parents[2]/file).read_bytes()).hexdigest()==expected, file
source = [(i,r) for i,r in enumerate(read('../unresolved.csv'),1) if r['relation']=='Erratum in']
known = {(r['target'],r['linked_record']) for r in read('../actions.csv') if r['event']=='erratum'}
matches = defaultdict(list)
for c in read('candidates.csv'):
  matches[c['source_row']].append(c)
rows = read('references.csv')
assert len(source)==len(rows)==meta['references']
assert len(set(r['target'] for r in rows))==meta['targets']
assert Counter(r['status'] for r in rows)==meta['by_status']
norm = lambda s: re.sub('[^a-z0-9]','',s.lower())
for (n,s),r in zip(source,rows):
  assert (str(n),s['record'],s['reference'])==(r['source_row'],r['target'],r['reference'])
  doi,pm,status = r['correction_doi'],r['correction_pmid'],r['status']
  assert not doi or (doi.startswith('10.') and doi!=r['target_doi'])
  cs = matches[r['source_row']]
  assert all(c['target']==r['target'] for c in cs)
  if status=='doi_in_reference':
    assert doi and doi in r['reference'].lower() and not pm
  elif status=='keyed_duplicate':
    assert (r['target'],'MED:'+pm) in known and doi in r['matching_reference'].lower()
  elif status in ('title_and_citation','linked_metadata'):
    assert doi and cs
    method = 'full_title' if status=='title_and_citation' else 'target_link'
    evidence = [c for c in cs if c['candidate_doi']==doi and c['match']==method]
    assert evidence
    for c in evidence:
      assert not pm or c['candidate']=='MED:'+pm
      if method=='full_title':
        assert norm(c['original_title']) in norm(c['candidate_title'])
      else:
        assert c['archive_rows'] or r['target'] in c['linked_targets'].split('|')
  else:
    assert not pm and not doi
for tier,report in meta['priority'].items():
  group = [r for r in rows if r['priority']==tier]
  assert len(group)==report['rows']
  assert len({r['target'] for r in group})==report['targets']
  assert Counter(r['status'] for r in group)==report['by_status']
print(len(rows),'references verified.',dict(Counter(r['status'] for r in rows)))
