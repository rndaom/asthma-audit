"""Classify each citation without equating a page match with a target link."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, gzip, hashlib, json, re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = HERE/'scratch'
doi_re = re.compile(r'10\.\d{4,9}/[^\s,;]+',re.I)
journal_ref = re.compile(r'^(.+?)\.?\s*((?:19|20)\d\d)\b[^;]*;\s*(\d+)\s*(?:\(([^)]*)\))?\s*:\s*([A-Za-z0-9]+)(?:-[A-Za-z0-9]+)?\.?$')
inputs = {}

def read(f):
  inputs[str(f.relative_to(ROOT))] = hashlib.sha256(f.read_bytes()).hexdigest()
  with f.open(encoding='utf-8-sig') as stream:
    yield from csv.DictReader(stream)

def doi(s):
  m = doi_re.search(s)
  return m[0].rstrip('.').lower() if m else ''

def norm(s):
  return re.sub('[^a-z0-9]','',str(s).lower())

def parse(s):
  clean = re.split(r'\s*\.?\s*doi[:/]',s,flags=re.I)[0].strip()
  m = journal_ref.fullmatch(clean)
  if not m:
    return None
  j,y,v,i,p = m.groups()
  if p.lower() in ('following','followi'):
    return None
  return norm(j),y,v,norm(p),norm(i or '')

def compatible(a,b):
  return a and b and a[:4]==b[:4] and (not a[4] or not b[4] or a[4]==b[4])

def joined(values):
  return '|'.join(sorted(set(values)-{''}))

def write(name,rows):
  with (HERE/name).open('w',newline='') as stream:
    writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

refs = [(i,r) for i,r in enumerate(read(HERE.parent/'unresolved.csv'),1) if r['relation']=='Erratum in']
targets = {r['record'] for _,r in refs}
originals, linked, index = {}, defaultdict(set), defaultdict(set)
result, candidates = [], []
known = {(r['target'],r['linked_record']) for r in read(HERE.parent/'actions.csv') if r['event']=='erratum'}
registries = defaultdict(set)
for r in read(ROOT/'research/registries/links.csv'):
  if r['disposition']=='reported result link':
    registries['MED:'+r['paper']].add(r['NCT'])
prior = defaultdict(set)
for r in read(ROOT/'research/notices/reconciliation/reconciliation_master.csv'):
  if r['source']=='MED' and r['target_or_related_doi']:
    prior[('MED:'+r['record_id'],r['target_or_related_doi'].lower())].add(r['recon_id'])
aliases = defaultdict(set)
for path in sorted((ROOT/'data/direct').glob('index-*.csv')):
  for r in read(path):
    if 'MED:'+r['id'] in targets and r['source']=='MED' and r['pmcid']:
      aliases['MED:'+r['id']].add(r['pmcid'])
metadata = defaultdict(set)
notices = ROOT/'research/notices'
for path in [notices/'reconciliation/reconciliation_master.csv',notices/'extension/ext_direct_audit.csv',
             notices/'extension/ext_broad_part3_audit.csv']:
  for r in read(path):
    if r['source']=='PMC' and r['pmcid']:
      metadata['PMC:'+r['pmcid']].add((r['doi'].lower(),r['target_or_related_id'].removeprefix('PMC:'),
                                       r.get('recon_id') or r['ext_id']))
for line in gzip.open(STAGE/'evidence.jsonl.gz'):
  feed,pmid,identifier,title,types,journal,year,volume,issue,page,links,key = json.loads(line)
  if key in targets and feed=='direct':
    originals[key] = (identifier,title,types)
  for kind,other,citation in links:
    if kind=='Erratum in' and key in targets:
      linked[key].add((citation,other,feed))
  if not (re.search('errat|corrigendum|correction (?:to|for)|^correction\\b',types+' '+title,re.I)
          or any(kind=='Erratum for' for kind,_,_ in links)):
    continue
  loc = (norm(journal),year,str(volume),norm(re.split('[-–,]',page)[0]),norm(issue))
  if all(loc[:4]):
    back = joined('MED:'+p for kind,p,_ in links if kind=='Erratum for' and p)
    index[loc[:4]].add((loc[4],key,identifier,feed,back,title,types))

assert set(originals)==targets
freq = Counter(r['reference'] for _,r in refs)
for n,r in refs:
  key = r['record']
  ref = r['reference']
  target_doi,title,typ = originals[key]
  pos = parse(ref)
  literal = doi(ref)
  assert literal != target_doi or not literal
  assert any(not pm and feed=='direct' and ' '.join(c.split())==ref for c,pm,feed in linked[key])
  evidence = set()
  sources = set()
  title_ids = set()
  candidate_ids = set()
  if pos:
    for citation,pmid,feed in linked[key]:
      if pmid and compatible(pos,parse(citation)):
        sources.add(feed)
        evidence.add((pmid,doi(citation),citation))
    for issue,partner,identifier,feed,back,partner_title,types in sorted(index[pos[:4]]):
      if partner==key or (issue and pos[4] and issue!=pos[4]):
        continue
      reverse = key in back.split('|')
      cached_dois = {d for d,other,label in metadata[partner] if d}
      if identifier:
        cached_dois.add(identifier)
      labels = joined(label for _,other,label in metadata[partner])
      explicit = any(other and other in aliases[key] for _,other,label in metadata[partner])
      title_match = (len(norm(title))>=32 and norm(title) in norm(partner_title)
                     and len(norm(partner_title))<=len(norm(title))+80)
      correction = re.search(r'(^|[|;] *)correction($|[|;])|published erratum', types, re.I) or re.match(
        r'(erratum|corrigendum|correction)\b',partner_title,re.I)
      method = ('target_link' if reverse or explicit else
                'full_title' if title_match and correction and not back else 'citation_only')
      if method != 'citation_only':
        candidate_ids.add(partner)
        pmid = partner[4:] if partner.startswith('MED:') else ''
        if pmid or cached_dois:
          for d in cached_dois or {''}:
            assert not d or d!=target_doi
            evidence.add((pmid,d,partner))
          sources.add(feed)
          if method=='full_title':
            title_ids.add(partner)
      candidates.append(dict(source_row=n,target=key,candidate=partner,candidate_doi=joined(cached_dois),
                             metadata=feed,archive_rows=labels,match=method,linked_targets=back,
                             original_title=title,candidate_title=partner_title))
  ids = {p for p,_,_ in evidence if p}
  dois = {d for _,d,_ in evidence if d} | ({literal} if literal else set())
  conflict = len(ids)>1 or len(dois)>1
  candidate_set = {item['candidate'] for item in candidates if item['source_row']==n}
  if conflict:
    status = 'conflicting_identifiers'
  elif ids and (key,'MED:'+joined(ids)) in known:
    status = 'keyed_duplicate'
  elif literal:
    status = 'doi_in_reference'
  elif ids or dois:
    status = 'title_and_citation' if title_ids else 'linked_metadata'
  elif candidate_ids:
    status = 'pmcid_lead_only'
  elif candidate_set:
    status = 'citation_only_candidate'
  elif pos:
    status = 'no_local_match'
  else:
    status = 'nonstandard_locator'
  source_type = sorted(t for t in typ.split('|') if re.search(r'\bclinical trial\b|randomized controlled trial',t,re.I))
  asthma_title = bool(re.search(r'\basthma',title,re.I))
  ncts = registries[key]
  trial = bool(source_type or ncts)
  priority = ('asthma_title_trial' if asthma_title else 'other_trial') if trial else ('asthma_title' if asthma_title else 'other')
  result.append(dict(source_row=n,target=key,target_doi=target_doi,priority=priority,
                     trial_types=joined(source_type),result_links=joined(ncts),reference=ref,
                     same_text_rows=freq[ref],status=status,correction_pmid='' if conflict else joined(ids),
                     correction_doi='' if conflict else joined(dois),matching_reference=joined(x[2] for x in evidence),
                     link_sources=joined(sources),prior_doi_check=joined(prior[key,literal]),matched_records=joined(candidate_ids),candidates=joined(candidate_set),
                     target_url='https://pubmed.ncbi.nlm.nih.gov/'+key[4:]+'/'))
assert len(refs)==len(result)==1029
write('references.csv',result)
if candidates:
  write('candidates.csv',candidates)
report = json.loads((STAGE/'snapshot.json').read_text())
report['inputs_sha256'] = inputs
report['targets'] = len(targets)
report['references'] = len(refs)
report['distinct_reference_texts'] = len(freq)
report['by_status'] = Counter(row['status'] for row in result)
report['priority'] = {p:dict(rows=len(rows),targets=len({row['target'] for row in rows}),
                              by_status=Counter(row['status'] for row in rows))
                      for p in sorted({r['priority'] for r in result})
                      for rows in [[r for r in result if r['priority']==p]]}
(HERE/'summary.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(report['by_status'],report['priority'])
