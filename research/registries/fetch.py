import json, time, urllib.parse, urllib.request
from pathlib import Path

base = 'https://clinicaltrials.gov/api/v2/'
cache = Path('scratch')
cache.mkdir(exist_ok=True)

def request(name, url):
  path = cache / name
  if not path.exists():
    time.sleep(4 if name.startswith('reverse') else 1.5)
    for pause in [15, 40, 90]:
      try:
        with urllib.request.urlopen(url, timeout=90) as response:
          raw = response.read()
        break
      except OSError as e:
        print(name,e,flush=True)
        time.sleep(pause)
    else:
      raise RuntimeError(name)
    json.loads(raw)
    path.write_bytes(raw)
  return json.loads(path.read_bytes())

def pages(label, key, query):
  params = {key:query, 'pageSize':1000, 'countTotal':'true'}
  seen = set()
  i = 0
  while True:
    url = base + 'studies?' + urllib.parse.urlencode(params)
    data = request(label+str(i), url)
    if i == 0: total = data['totalCount']
    print(label, i, len(data['studies']), total, flush=True)
    for study in data['studies']:
      nid = study['protocolSection']['identificationModule']['nctId']
      assert nid not in seen
      seen.add(nid)
      yield study
    if not data.get('nextPageToken'):
      assert len(seen) == total
      break
    params['pageToken'] = data['nextPageToken']
    i += 1

def studies():
  seen = set()
  for label, key, query in [('condition','query.cond','asthma'),('title','query.term','(AREA[BriefTitle]asthma OR AREA[OfficialTitle]asthma) AND NOT AREA[ConditionSearch]asthma')]:
    for study in pages(label,key,query):
      nid = study['protocolSection']['identificationModule']['nctId']
      if nid not in seen:
        yield nid,label,study
        seen.add(nid)

if __name__ == '__main__':
  print(request('version',base+'version'))
  print(sum(1 for _ in studies()))

def supplement():
  q='(AREA[PrimaryOutcomeMeasure]asthma OR AREA[SecondaryOutcomeMeasure]asthma) AND NOT AREA[ConditionSearch]asthma'
  for s in pages('supplement','query.term',q):
    yield s['protocolSection']['identificationModule']['nctId'],'supplement',s
