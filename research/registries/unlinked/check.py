"""Run here after ../fetch.py and the supplementary outcome search."""
import collections
import csv
import json
import math
from pathlib import Path

scratch = Path('../scratch')
rows = []
counts = collections.Counter()
for path in [*sorted(scratch.glob('condition[0-5]')), scratch/'supplement0']:
  for study in json.loads(path.read_bytes())['studies']:
    if study['hasResults']:
      continue
    p = study['protocolSection']
    n = p['identificationModule']['nctId']
    group = 'condition' if path.name.startswith('condition') else 'supplement'
    tracking = study['derivedSection']['miscInfoModule'].get('submissionTracking', {})
    counts[group, bool(tracking)] += 1
    if not tracking:
      continue
    for i, info in enumerate(tracking['submissionInfos'], 1):
      state = 'reset' if info.get('resetDate') else ('unrelease unknown' if info.get('unreleaseDateUnknown') else 'no reset shown')
      rows.append([n, group, p['statusModule']['overallStatus'], tracking['estimatedResultsFirstSubmitDate'], i,
                   info['releaseDate'], info.get('resetDate'), info.get('mcpReleaseN'), state,
                   f'https://clinicaltrials.gov/study/{n}?tab=history'])
with open('submission-tracking.csv','w', newline='') as output:
  w = csv.writer(output,lineterminator='\n')
  w.writerow('NCT cohort status estimated_first_submit index release reset mcpReleaseN state history'.split())
  w.writerows(sorted(rows))
print(counts, len(rows), collections.Counter(r[-2] for r in {r[0]:r for r in rows}.values()))
print('history by study status', collections.Counter(r[2] for r in {r[0]:r for r in rows}.values()))

print('NCT06419400, Figure 1')
assert 6053 - sum((55,87,30,1,7)) == 2929+2944
assert 2929 - 479 - 179 - 476 - 139 == 1656
assert 2944 - 5 - 407 - 159 == 2373
for arm, optouts, analyzed in [(2929,658,1656),(2944,5,2373)]:
  print('opted out %, absent %',100*optouts/arm,100*(arm-analyzed)/arm)
print('asthma analysis %',100*1247/2299,100*1801/2272)
se = math.sqrt(.71**2/1247 + .87**2/1801)
print('Table 3 independent-means check', [round(4.47-4.31+z*se,4) for z in (-1.96,1.96)])
print('intervention missing mean to erase gap', (4.31*2299-4.47*1247)/(2299-1247))
print('NCT02596087 asthma percentages',3164/19309*100,404/23286*100)
print('NCT07436104 relative reduction %',100*(412-280)/412)
