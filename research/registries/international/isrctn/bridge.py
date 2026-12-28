from audit import writer,csv,Path,norm
from collections import defaultdict,Counter
import re

def read(file):
  return list(csv.DictReader(open(file)))
def main():
  a={r['ISRCTN']:r for r in read('inventory.csv')}
  b={r['id']:r for r in read('../who/inventory.csv') if r['id'].startswith('ISRCTN')}
  c={r['NCT']:r for r in read('../../inventory.csv')}
  title=defaultdict(set)
  for n,r in c.items():title[norm(r['title'])].add(n)
  paper=defaultdict(set)
  for r in read('../../links.csv'):
    if r['disposition']!='background only' and r['paper'].isdigit():paper[r['paper']].add(r['NCT'])
  out=writer('bridge','ISRCTN WHO_scope registered enrolled prospective primary WHO_output CT_candidates basis PMID status WHO')
  recovered=defaultdict(set)
  if Path('extra-links.csv').exists():
    for row in read('extra-links.csv'):
      if row['ISRCTN']:recovered[row['ISRCTN']].add(row['PMID'])
  for key,pmid in [('15124178','38635834'),('48562837','30945478'),('70810039','39608583'),('07270894','25724847'),('58726678','25670755')]:
    recovered['ISRCTN'+key].add(pmid)
  stats=Counter()
  for i in sorted(a.keys()|b.keys()):
    u=a.get(i,{})
    w=b.get(i,{})
    cand=defaultdict(set)
    for n in filter(bool,u.get('CTgov','').split('|')):cand[n].add(u['CT_basis'])
    for n in re.findall('NCT[0-9]{8}',w.get('NCTs','')):
      if n in c:cand[n].add('WHO secondary')
    for n in title.get(norm(w.get('title','')),[]):cand[n].add('WHO title')
    pmids=set(re.findall('[0-9]{6,9}',u.get('PubMed','')+'|'+w.get('PMID','')))
    pmids.update(re.findall(r'pubmed.ncbi.nlm.nih.gov/([0-9]+)',w.get('results_url','')))
    pmids.update(recovered[i])
    for p in pmids:
      for n in paper[p]:cand[n].add('shared PMID candidate')
    if i=='ISRCTN10376144':cand['NCT06419400'].add('publication and matching design')
    if i=='ISRCTN14254740':cand.pop('NCT00329784',None)
    disposition=('WHO + screen' if w and u else 'WHO only' if w else 'screen only')
    stats[disposition]+=1
    status='publication candidate' if pmids else 'output URL only' if w.get('results_url') else 'no direct link'
    stats[status]+=1
    if cand:stats['ct']+=1
    out.writerow([i,w.get('scope'),w.get('registered'),w.get('enrolled'),w.get('prospective'),w.get('primary'),w.get('results_url'),'|'.join(sorted(cand)),'|'.join('+'.join(sorted(cand[n])) for n in sorted(cand)),'|'.join(sorted(pmids)),disposition+' / '+status,w.get('WHO')])
  print(stats)
if __name__=='__main__':main()
