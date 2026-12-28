"""Classify Europe PMC record links in a fixed prefix of the direct core feed."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse, csv, gzip, hashlib, json, re, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from inventory import text
from screen import classify

# Type -> event, role of the record carrying the link. Retain ordinary comments
# only in counts. They carry no presumption of an editorial action.
TYPES = {}
for event, first, second in [
  ('erratum', 'Erratum in', 'Erratum for'),
  ('concern', 'Expression of concern in', 'Expression of concern for'),
  ('retraction', 'Retraction in', 'Retraction of'),
  ('retraction_republication', 'Retractedand republished in', 'Retractedand republished from'),
  ('correction_republication', 'Correctedand republished in', 'Correctedand republished from'),
  ('withdrawal', 'Withdrawal in', 'Withdrawal of'),
  ('update', 'Update in', 'Update of'),
  ('republication', 'Republished in', 'Republished from'),
  ('reprint', 'Reprint in', 'Reprint of'),
]:
  TYPES[first] = event, 'target'
  TYPES[second] = event, 'linked'
WATCH = ['30688986', '32065213', '24988374', '23251336', '33550651']
CONTROL = {'update', 'republication', 'reprint'}
PRIOR = ROOT / 'research/notices'
FILES = [PRIOR/'master_notices_audit.csv', PRIOR/'reconciliation/reconciliation_master.csv',
         PRIOR/'reconciliation/notice_zero_master_audit.csv', ROOT/'research/registries/publication-notices.csv']


def write(name, header, rows):
  with (HERE/name).open('w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(header.split())
    w.writerows(rows)


def keys(key, doi='', pmcid=''):
  result = {key} if key else set()
  if doi:
    result.add('doi:' + doi.strip().lower())
  if pmcid:
    result.add('PMC:' + pmcid)
  return result


def prior_map():
  out = defaultdict(set)
  for i, path in enumerate(FILES):
    with path.open(encoding='utf-8-sig') as f:
      for row in csv.DictReader(f):
        if i == 3:
          for col in ('PMID','linked_PMID'):
            if row[col].isdigit():
              out['MED:'+row[col]].add('registry:'+row['PMID'])
          continue
        if i == 0:
          label, key = row['source_row_id'], 'MED:'+row['pmid'] if row['pmid'].isdigit() else ''
          ref, doi = row['linked_notice_or_target_id'], row['linked_notice_or_target_doi']
        else:
          label, key = row['recon_id' if i == 1 else 'audit_id'], row['source']+':'+row['record_id']
          ref, doi = row.get('target_or_related_id',''), row.get('target_or_related_doi','')
        for k in keys(key,row['doi'],row['pmcid']):
          out[k].add(label)
        if ref.isdigit():
          ref = 'MED:'+ref
        ids = re.findall(r'(?:MED|PMID):\d+|PMC:PMC\d+', ref)
        for k in keys('',doi) | {v.replace('PMID:','MED:') for v in ids}:
          out[k].add(label+'*')
  return out


def main(limit):
  folder = ROOT/'.local/direct'
  pages = sorted(folder.glob('*.json.meta'))[:limit]
  assert len(pages) == limit
  seen, known, pairs = {}, prior_map(), defaultdict(set)
  counts, kinds = Counter(), Counter()
  unresolved = []
  matches = {}
  marked = {}
  cursor = '*'
  digest = hashlib.sha256()
  for i, path in enumerate(pages):
    meta = json.loads(path.read_text())
    if i == 0:
      info = dict(query=meta['query'], first_page_utc=meta['observed'], first_total=meta['total'])
    assert path.stem.split('.')[0] == f'{i:05d}' and meta['cursor'] == cursor and meta['query'] == info['query']
    cursor = meta['next']
    raw = gzip.decompress(path.with_suffix('.gz').read_bytes())
    digest.update(raw)
    rows = json.loads(raw)
    assert len(rows) == meta['n']
    for r in rows:
      key = r['source']+':'+r['id']
      if key in seen:
        counts['repeated'] += 1
        continue
      access = r.get('isOpenAccess','?')
      counts['access_'+access] += 1
      typ = ' '.join(r.get('pubTypeList',{}).get('pubType',[])) or r.get('pubType','')
      rels = r.get('commentCorrectionList',{}).get('commentCorrection',[])
      if rels:
        counts['records_with_links'] += 1
      marker = re.search(r'\b(?:withdrawn|withdrawal|retracted|retraction|expressions? of (?:serious )?concern|retrait|retirado|zurückgezogen)\b', typ+' '+text(r.get('title')), re.I)
      flag = int(classify(r)[1])
      seen[key] = (access,flag)
      ids = keys(key,r.get('doi',''),r.get('pmcid',''))
      matched = sorted({item for k in ids for item in known.get(k,())})
      if matched:
        matches[key] = '|'.join(matched)
      if marker:
        marked[key] = (marker.group().lower(), r.get('doi',''),text(r.get('title')))
      for ref in rels:
        kind = ref['type']
        kinds[kind] += 1
        if kind not in TYPES:
          if re.search('retract|errat|correct|concern|withdraw',kind,re.I):
            raise ValueError(kind)
          continue
        event, side = TYPES[kind]
        if not ref.get('source') or not ref.get('id'):
          unresolved.append([key,kind,side,access,flag,matches.get(key,''),text(ref.get('reference'))])
          continue
        other = ref['source']+':'+ref['id']
        target, linked = (key,other) if side == 'target' else (other,key)
        pairs[(event,target,linked)].add(side)
  def links(key):
    return matches.get(key,'|'.join(sorted(known.get(key,()))))
  def url(key):
    return 'https://europepmc.org/article/'+key.replace(':','/')
  write('types.csv','relation count event carrying_record',([k,v,*TYPES.get(k,('excluded',''))] for k,v in sorted(kinds.items())))
  write('unresolved.csv','record relation role oa original_flag history reference',sorted(unresolved))
  attached = defaultdict(list)
  issues, versions = [], []
  for (event,target,linked), sides in sorted(pairs.items()):
    if event not in CONTROL:
      attached[target].append(f'{event}={linked}')
      attached[linked].append(f'{event}_for={target}')
    row = [event,target,linked,'|'.join(sorted(sides)),*seen.get(target,('','')),*seen.get(linked,('','')),links(target),links(linked),url(target),url(linked)]
    (versions if event in CONTROL else issues).append(row)
  header = 'event target linked_record cached_link_from target_oa target_flag linked_oa linked_flag target_history linked_history target_url linked_url'
  write('actions.csv',header,issues)
  write('versions.csv',header,versions)
  withdrawals = [row for row in versions if row[0]=='update' and row[2] in marked
                 and re.match(r'^WITHDRAWN[: ]',marked[row[2]][2],re.I)]
  write('withdrawn_updates.csv',header,withdrawals)
  # A withdrawal heading on an updated version is evidence about that version.
  # Do not convert every predecessor into a retracted article.
  summary = Counter((r[0],str(r[5]),r[4],bool(r[8] or r[9])) for r in issues)
  write('summary.csv','event target_flag target_oa either_endpoint_known pairs',
        ([*k,v] for k,v in sorted(summary.items())))
  write('watch.csv','record oa original_flag action_links history url',
        (['MED:'+x,*seen.get('MED:'+x,('','')),'|'.join(attached['MED:'+x]),links('MED:'+x),url('MED:'+x)] for x in WATCH))
  write('markers.csv','record marker doi title oa original_flag action_links history url',
        ([k,*marked[k],*seen[k],'|'.join(attached[k]),links(k),url(k)] for k in sorted(marked)))
  info.update(page_count=limit, last_page_utc=meta['observed'], last_total=meta['total'], unique=len(seen),
              cursor_exhausted=(folder/'complete').exists() and int((folder/'complete').read_text())+1 == limit,
              uncompressed_pages_sha256=digest.hexdigest(), inputs_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES+[ROOT/'scripts/screen.py',ROOT/'scripts/inventory.py']},
              counts=dict(counts), pairs=dict(Counter(x[0] for x in issues+versions)), missing_link_id=len(unresolved), withdrawal_updates=len(withdrawals))
  (HERE/'snapshot.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
  print(info)


if __name__ == '__main__':
  parser = argparse.ArgumentParser()
  parser.add_argument('--pages',type=int,required=True)
  main(parser.parse_args().pages)
