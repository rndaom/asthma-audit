from crosscheck import read
from outcomes import writer
from collections import defaultdict,Counter
from pathlib import Path
import csv,re

def main():
  inventory={x['NCT']:x for x in read('inventory')}
  details=defaultdict(set)
  out=writer('manual-links','NCT source_file row disposition URL in_candidate_search')
  links={(x['NCT'],x['paper']) for x in read('links') if x['disposition']!='background only'}
  linked=set()
  def add(n,f,i,d,url):
    if not url:return
    key=re.search('pubmed.ncbi.nlm.nih.gov/([0-9]+)',url)
    hit=(n,key[1]) in links if key else ''
    out.writerow([n,f+'.csv',i,d,url,hit])
    linked.add(n)
  for f,identifier,url,verdict in [
    ('biologics/comparisons','nct','paper_url','assessment'),
    ('controllers/comparisons','nct','source','disposition'),
    ('safety/outcomes','nct','comparator','disposition'),
    ('missing/primary-review','nct','article','disposition'),
    ('missing/additional-review','nct','article','disposition'),
    ('unlinked/recovery','NCT','source','disposition')]:
    for i,r in enumerate(read(f),1):
      n=r[identifier]
      details[n].add(f)
      add(n,f,i,r[verdict],r[url])
  for f,col in [('events/flags','id'),('bounds/review','NCT'),('duplicates/quality','NCT'),('duplicates/pooled','study_A'),('duplicates/pooled','study_B'),('statistical-review','NCT'),('stopped/priority','nct'),('unlinked/submission-tracking','NCT'),('other-trial-links','NCT')]:
    for r in read(f):details[r[col]].add(f)
  details['NCT04026711'].add('bounds/README.md PMID 42660368 probable')
  details['NCT06372496'].add('PERFORM.md')
  assert not details.keys()-inventory.keys(),details.keys()-inventory.keys()
  intervals=Counter(r['NCT'] for r in read('interval-links'))
  checks=Counter(r['NCT'] for r in read('abstract-checks'))
  quality={r['NCT']:r['classification'] for r in read('duplicates/quality')}
  table=writer('dispositions','NCT cohort registry_status type enrollment primary_completion timing candidate_search abstract_comparisons interval_hits manual_link_row quality_review case_files URL')
  for n,r in inventory.items():
    timing='insufficient dates'
    date=r['first_submitted']
    if date and r['primary_completion']:
      last=r['primary_completion']
      if date[:len(last)]>last: timing='submitted after primary completion month or day'
      else: timing='no definite delay beyond primary completion'
    table.writerow([n,r['cohort'],r['status'],r['study_type'],r['enrollment'],r['primary_completion'],timing,r['disposition'],checks[n],intervals[n],n in linked,quality.get(n),' | '.join(sorted(details[n])),r['URL']])
  print('records with additional tables',len([d for d in details.values() if d]),'with manual rows',len(linked))

if __name__=='__main__':main()
