from audit import read
from datetime import datetime
import csv,collections
def date(v,format):
  try:return datetime.strptime(v,format).date()
  except ValueError:return None

def main():
  source=list(read('inventory.csv'))
  ncts={r['NCT']:r for r in read('../../inventory.csv')}
  aliases={r['identifier']:r['canonical'] for r in read('../../aliases.csv') if r['canonical']}
  counts=collections.defaultdict(collections.Counter)
  c=collections.Counter()
  flags=collections.Counter()
  seen=set()
  with open('availability.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('ID NCT refresh US_results_first_posted WHO_flag CTgov_results US_submission WHO_registration disposition CTgov WHO'.split())
    for r in source:
      t=counts[r['register']]
      t['records']+=1
      t[r['link_type']]+=1
      t['explicit']+=r['scope']!='other field'
      t['PMID']+=bool(r['PMID'])
      t['WHO_result_yes']+=r['results_flag']=='Yes'
      t['URL']+=r['results_url'].startswith('http')
      t['retrospective']+=r['prospective']=='No'
      t['URL_without_yes']+=r['results_url'].startswith('http') and r['results_flag']!='Yes'
      if r['link_type'] not in ['direct','alias']:continue
      n=aliases.get(r['id'],r['id'])
      s=ncts[n]
      seen.add(n)
      posted=s['has_results']=='True'
      refreshed=date(r['refreshed'],'%d %B %Y')
      when=date(s['results_first_posted'],'%Y-%m-%d')
      start=date(s['first_submitted'],'%Y-%m-%d')
      registered=date(r['registered'],'%d/%m/%Y')
      c['same_submission']+=bool(start and start==registered)
      c['direct_rows']+=1
      if r['results_flag']=='Yes':decision='both positive' if posted else 'WHO flag only'
      elif not posted:decision='neither flagged'
      elif not when or not refreshed:decision='US only, date unknown'
      elif when>refreshed: decision='US results later than refresh'
      else:decision='US only at or before refresh'
      flags[decision]+=1
      out.writerow([r['id'],n,refreshed,when,r['results_flag'],posted,start,registered,decision,s['URL'],r['WHO']])
  with open('sources.csv','w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    keys='records explicit direct alias secondary outside unlinked PMID WHO_result_yes URL URL_without_yes retrospective'.split()
    out.writerow(['register']+keys)
    for reg,t in sorted(counts.items()):
      assert t['records']==sum(t[k] for k in keys[2:7])
      out.writerow([reg]+[t[k] for k in keys])
  print(sum(counts.values(),collections.Counter()))
  print(c,flags,len(seen))
if __name__=='__main__':main()
