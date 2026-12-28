"""Check explicit same-sentence totals against lists of participant counts."""
from pathlib import Path
import csv, gzip, hashlib, html, json, re
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
N = r'(?<![\w./–-])(?:[1-9]\d{0,2}(?:,\d{3})+|[1-9]\d{0,6})(?![\w/]|\.\d|\s*[%–-])'
people = r'(?:patients?|participants?|children|controls?|volunteers?|subjects?|infants?|individuals?|students?|adults?|adolescents?|cases?|people|women|men|boys|girls|males?|females?|schoolchildren|persons?|newborns?|babies|youths?|asthmatics?|respondents?)'
unit = r'(?:(?:asthmatic|eligible|adult|pediatric|paediatric|allergic|school-aged|randomi[sz]ed|enrolled|consecutive|symptomatic|healthy|young|outpatient|hospitali[sz]ed|pregnant) ){0,3}'
count = re.compile(r'('+N+r')\s+'+unit+people+r'\b')
allocated = re.compile(r'\b(?:randomi[sz]ed|randomly (?:allocated|assigned|divided)|assigned|allocated|divided|split|distributed)\b')
two = re.compile(r'\b(?:two|2) (?:treatment |parallel |study |equal |comparison |experimental )?(?:groups|arms)\b')
labelled = re.compile(r'\bn\s*[=:]\s*('+N+r')')
case_pair = re.compile(r'('+N+r')\s+'+unit+r'(?:cases|patients|asthmatics|children with asthma)\b(?:\s*\([^)]{1,20}\))?\s*(?:and|,|vs\.?|&)\s*('+N+r')\s+(?:(?:age.matched|sex.matched|matched|normal|healthy|non.?asthmatic|control|unaffected|population) )*(?:controls?|subjects?|volunteers?|children|individuals?|participants?)\b')
sex_pair = re.compile(r'\(\s*('+N+r')\s*(boys|girls|males?|females?|men|women)(?:\s*\([^)]{1,15}%\))?\s*(?:,? and|,|;|/|&)\s*('+N+r')\s*(boys|girls|males?|females?|men|women)\b')
arm = re.compile(r'(?:(?:\bgroup|\barm)\s*[abi0123]+\s*[:=,\-]?\s*\(?\s*('+N+r')\s*'+people+r'\b|\b('+N+r')\s+(?:'+people+r'\s+)?(?:received|were (?:given|assigned|randomi[sz]ed|allocated)|to (?:receive|[a-z])|in (?:the |each |group)|inhaled|took|underwent|treated)\b|\(\s*('+N+r')\s*'+people+r'\s*\))')
parallel = re.compile(r'\b(?:and|respectively|versus|vs|each|two|2|placebo|control|intervention)\b')
sents = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9])')
cues = re.compile(r'\b(?:excluded|exclusions|attrition|lost|dropouts?|dropped|withdrew|withdrawals?|completed|eligible|consented|remaining|analy[sz]ed|assessed|responded|available|missing|subgroup|subset|among|including|included|screened|at least|follow.up)\b')
def number(v):
  return int(v.replace(',',''))

def clean(s):
  return ' '.join(re.sub('</?[a-zA-Z][^>]*>', ' ',html.unescape(s or '')).split())

def partitions(sentence):
  s = sentence.lower()
  totals = list(count.finditer(s))
  if not totals:
    return
  found = set()
  for m in totals:
    t = number(m[1])
    if t<10 or re.search(r"\bcontrols?\b",m[0]):
      continue
    rest = s[m.end():]
    tests = []
    sex = sex_pair.match(rest.lstrip())
    if sex and ((sex[2] in ('men','boys','male','males'))!=(sex[4] in ('men','boys','male','males'))):
      tests.append(('sex',[number(sex[1]),number(sex[3])]))
    pair = case_pair.search(rest)
    if pair and pair.start()<=75 and not re.search(r'\d+\s+'+people+r'\b',rest[:pair.start()]):
      tests.append(('case_control',[number(pair[1]),number(pair[2])]))
    allocation = allocated.search(s)
    if allocation and (allocation.start()>=m.end() or m.start()-allocation.end()<=15) and parallel.search(rest):
      tags = [number(k[1]) for k in labelled.finditer(rest)]
      if 2<=len(tags)<=6:
        tests.append(('allocation_n',tags))
      elif not tags and two.search(rest):
        named = [number(next(v for v in k.groups() if v)) for k in arm.finditer(rest)]
        if len(named)==2:
          tests.append(('allocation_named',named))
        elif len(named)<2:
          sizes = [number(k[1])for k in count.finditer(rest)]
          if len(sizes)==2:
            tests.append(('two_groups',sizes))
    for label,parts in tests:
      if max(parts)>=t:
        continue
      key=(label,t,tuple(parts))
      if key not in found:
        found.add(key)
        yield label,t,parts,'|'.join(sorted(set(cues.findall(s))))

def run():
  with (ROOT/'research/intervals/queue.csv').open() as f:
    excluded={(r['source'],r['id']) for r in csv.DictReader(f)}
  stats=Counter()
  rows=[]
  digest=hashlib.sha256()
  for i in range(225):
    raw=gzip.decompress((ROOT/'.local/direct'/f'{i:05d}.json.gz').read_bytes())
    digest.update(raw)
    records=json.loads(raw)
    for j,r in enumerate(records):
      stats['records']+=1
      if (r['source'],r['id']) in excluded:
        stats['interval_exclusions']+=1
        continue
      if not r.get('abstractText'):
        continue
      stats['abstracts']+=1
      start=len(rows)
      for k,s in enumerate(sents.split(clean(r['abstractText'])),1):
        if not re.search(r'\d{2}',s):
          continue
        for method,t,p,cue in partitions(s):
          typ='|'.join(r.get('pubTypeList',{}).get('pubType',[]))
          rows.append(dict(record=r['source']+':'+r['id'],page=i,index=j,sentence=k,
                           method=method,total=t,parts='|'.join(map(str,p)),sum_parts=sum(p),difference=sum(p)-t,
                           asthma_title=int('asthma' in clean(r.get('title')).lower()),trial=int('clinical trial' in typ.lower() or 'randomized controlled trial' in typ.lower()),
                           cues=cue,linked_erratum=int(any(e['type']=='Erratum in'for e in r.get('commentCorrectionList',{}).get('commentCorrection',[]))),
                           url='https://europepmc.org/article/'+r['source']+'/'+r['id']))
      stats['records_matched']+=len(rows)>start
  assert digest.hexdigest()==json.loads((ROOT/'research/relations/snapshot.json').read_text())['uncompressed_pages_sha256']
  stats['sets']=len(rows)
  stats['unequal_sets']=sum(bool(r['difference']) for r in rows)
  stats['records_with_unequal_sets']=len({r['record'] for r in rows if r['difference']})
  with (HERE/'checks.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
  print(stats,Counter((r['method'],bool(r['difference'])) for r in rows),flush=True)
  (HERE/'counts.json').write_text(json.dumps(dict(totals=stats,sha256=digest.hexdigest()),indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
  run()
