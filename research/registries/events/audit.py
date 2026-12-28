import itertools
import sys, csv, re, collections
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import fetch
fetch.cache = here.parent / 'scratch'

def cached(name, url):
  return fetch.json.loads((fetch.cache / name).read_bytes())

fetch.request = cached
summary, groups, findings = [], [], []
for nid, query, study in itertools.chain(fetch.studies(),fetch.supplement()):
  if not study.get('hasResults'):
    continue
  p = study['protocolSection']
  results = study.get('resultsSection', {})
  ae = results.get('adverseEventsModule', {})
  flow = results.get('participantFlowModule', {})
  arms = ae.get('eventGroups', [])
  arm_ids = [g['id'] for g in arms]
  loc = 'https://clinicaltrials.gov/study/'+nid+'?tab=results#AdverseEvents'
  stats = collections.defaultdict(list)
  start = len(findings)
  def flag(gid, kind, test, detail):
    findings.append([nid, gid, kind, test, detail, loc])
  if len(set(arm_ids)) != len(arm_ids):
    flag('', 'groups', 'duplicate ID', str(arm_ids))
  counts = {}
  for kind in ('serious', 'other'):
    counts[kind] = 0
    for pos, event in enumerate(ae.get(kind+'Events', []), 1):
      ids = set()
      for stat in event.get('stats', []):
        counts[kind] += 1
        gid = stat['groupId']
        a, n, e = [stat.get(k) for k in ('numAffected','numAtRisk','numEvents')]
        note = f"{pos} {event.get('term','(unnamed)')} affected={a}, at risk={n}, events={e}"
        if gid not in arm_ids or gid in ids:
          flag(gid, kind, 'unknown or duplicate ID', note)
        ids.add(gid)
        if any(x is not None and x < 0 for x in (a,n,e)) or (None not in (a,n) and a>n):
          flag(gid, kind, 'term count out of range', note)
        if None not in (e,a) and (e<a or (e and not a)):
          flag(gid, kind, 'events incompatible with affected', note)
        if a and re.search(r'\b(death|deceased|fatal|died)\b',event.get('term',''),re.I):
          d = next((g.get('deathsNumAffected') for g in arms if g['id']==gid),None)
          if kind=='other' or (d is not None and a>d):
            flag(gid,kind,'fatal wording outside mortality count or in other',note+f', deaths={d}')
        stats[gid,kind].append((a,n))
  flow_deaths = []
  for period in flow.get('periods',[]):
    for drop in period.get('dropWithdraws',[]):
      if re.fullmatch(r'death|deaths|died|deceased', drop.get('type','').strip(), re.I):
        flow_deaths.extend(int(r['numSubjects']) for r in drop.get('reasons',[]) if r.get('numSubjects','').isdigit())
  deaths = [arm.get('deathsNumAffected') for arm in arms]
  if deaths and None not in deaths and sum(flow_deaths)>sum(deaths):
    flag('', 'flow', 'death withdrawals exceed deaths', f'{sum(flow_deaths)} vs {sum(deaths)}')
  for arm in arms:
    gid = arm['id']
    row = [nid,gid,arm['title']]
    for kind in ('deaths','serious','other'):
      a,n = arm.get(kind+'NumAffected'),arm.get(kind+'NumAtRisk')
      row.extend([a,n])
      if any(x is not None and x<0 for x in (a,n)) or (None not in (a,n) and a>n):
        flag(gid, kind, 'total out of range', f'{a}/{n}')
      if kind == 'deaths':
        continue
      values = stats[gid,kind]
      nums = [v for v,_ in values if v is not None]
      low, high = max(nums,default=0),sum(nums)
      row.extend([low,high,len(nums),sum(b!=n for v,b in values if b is not None)])
      if a is not None and (a<low or (kind=='serious' and a>high and len(nums)==len(values))):
        flag(gid,kind,'total outside term bounds',f'{a} vs max {low}, sum {high}')
    if None not in (row[3],row[5]) and row[3]>row[5]:
      flag(gid,'deaths','deaths exceed serious',f'{row[3]} vs {row[5]}')
    groups.append(row)
  summary.append([nid,query,p['identificationModule']['briefTitle'],len(arms),len(deaths)-deaths.count(None),sum(d for d in deaths if d is not None) if any(d is not None for d in deaths) else '',sum(flow_deaths) if flow_deaths else '',counts['serious'],counts['other'],ae.get('timeFrame'),len(findings)-start,loc])
for name, header, rows in [
  ('studies','id query title groups mortality_groups reported_death_sum death_withdrawal_sum serious_cells other_cells timeframe flags url',summary),
  ('groups','id group title deaths death_n serious serious_n serious_max serious_sum serious_terms serious_diff_n other other_n other_max other_sum other_terms other_diff_n', groups),
  ('flags','id group type test calculation url',findings)]:
  with (here / (name+'.csv')).open('w',newline='') as stream:
    out=csv.writer(stream)
    out.writerow(header.split())
    out.writerows(rows)
  print(name,len(rows))
print(collections.Counter(r[3] for r in findings))
