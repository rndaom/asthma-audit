"""Log supplementary EU registry lookups where the index did not yield a public protocol."""
from documents import base, cohort
import csv
import time
import subprocess

queries={
  'NCT00783198': ('2008-003863-38','P05233','MK-3641-002'),
  'NCT01431950': ('2011-001895-20','114496','FFA114496'),
  'NCT01436071': ('2011-001901-29','115283','FFA115283'),
  'NCT01629823': ('','ALA-ACRC-13'),
  'NCT01995175': ('','200150'),
  'NCT06372496': ('','219912'),
}
source='https://www.clinicaltrialsregister.eu/ctr-search/'

def check(query, mode):
  cache=base/('search'+query.replace('/','-'))
  url=source+('search?query=' if mode=='search' else 'trial/')+query
  if not cache.exists():
    time.sleep(3)
    raw=subprocess.check_output(['curl','-fsSL','--max-time','55',url])
    cache.write_bytes(raw)
  page=cache.read_text(errors='replace')
  message={'search':'Query did not match any clinical trials','result':'There are no public results for the specified EudraCT number','protocol':'The Trial requested was not found'}[mode]
  assert message.lower() in page.lower(), url
  return [mode,query,url,{'search':'no matches','result':'no public results','protocol':'trial not found'}[mode]]

def main():
  matched={r['NCT'] for r in csv.DictReader(open('eu-history.csv'))}
  assert set(queries)==cohort().keys()-matched
  with open('eu-lookup.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('NCT EudraCT ID_source mode query URL response'.split())
    for n,terms in queries.items():
      source_id='https://clinicaltrials.gov/api/v2/studies/'+n
      if n in ('NCT01431950','NCT01436071'):
        source_id='https://www.gsk-studyregister.com/trials/'+terms[1]
      items=[(q,'search') for q in (n,*terms) if q]
      if terms[0]:
        items.append((terms[0]+'/results','result'))
      if n=='NCT01431950':
        items.append((terms[0]+'/FR','protocol'))
      for q,mode in items:
        w.writerow([n,terms[0],source_id,*check(q,mode)])

if __name__=='__main__':
  main()
