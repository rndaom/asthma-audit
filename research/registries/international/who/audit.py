from pathlib import Path
import csv,html,collections,re,sys,datetime
base='https://trialsearch.who.int/Trial2.aspx?TrialID='
def read(path):
  with open(path,encoding='utf-8-sig') as f:yield from csv.DictReader(f)
def clean(s):
  return ' '.join(html.unescape(re.sub('<br ?/?>',' ',s,flags=re.I)).split())
def normalize(s):
  return re.sub('[^A-Z0-9]','',re.sub('^(JPRN-|EUCTR|CTIS)','',s.upper()))
def keys(s):
  if s.startswith('EUCTR'):s=s[:19]
  yield normalize(s)
def parse(path):
  with open(path,encoding='utf-8-sig') as f:
    rd=csv.reader(f)
    header=next(rd)
    if len(header)!=58 or header[0]!='TrialID' or 'Source Register' not in header:raise ValueError('Unexpected WHO CSV header')
    for i,r in enumerate(rd,1):
      if len(r)!=58:
        if r[0]=='EUCTR2007-005452-16-PT' and len(r)==66:
          for a,b in [(37,41),(32,34),(5,8),(2,5)]:r[a:b]=[''.join(r[a:b])]
        elif r[0]=='ACTRN12606000455561' and len(r)==59:r[28:30]=[''.join(r[28:30])]
        elif r[0]=='NCT02140671' and len(r)==59:r[33:35]=[' '.join(r[33:35])]
        elif r[0] in ['PER-063-12','PER-098-12'] and len(r)==59:r[31:33]=[' '.join(r[31:33])]
        elif r[0]=='EUCTR2011-002248-29-PL' and len(r)==60:r[32:35]=[''.join(r[32:35])]
        elif r[0] in ['NCT06869655','NCT00721240'] and len(r)==59:r[28:30]=[','.join(r[28:30])]
        elif r[0]=='NL-OMON48192' and len(r)==59:r[31:33]=[' '.join(r[31:33])]
        elif r[0]=='CTRI/2023/05/052174' and len(r)==63:r[29:35]=[' '.join(r[29:35])]
        else:
          for j in reversed(range(len(r)-1)):
            if r[j].endswith('Ã¢â?'):
              r[j:j+2]=[r[j]+' '+r[j+1]]
        if len(r)!=58:
          if path.name=='standard.csv':raise ValueError((i,len(r),r[0]))
          continue
      yield i,dict(zip(header,map(clean,r)))
def main():
  scratch=Path('scratch')
  test='--preview' in sys.argv
  path=max([p for p in (scratch/'standard.download',scratch/'partial',scratch/'standard.csv') if p.exists()],key=lambda p:p.stat().st_size)
  if not test:assert path.name=='standard.csv'
  dest=scratch if test else Path('.')
  ncts={r['NCT']:r for r in read('../../inventory.csv')}
  alias={r['identifier']:r['canonical'] for r in read('../../aliases.csv') if r['canonical']}
  secondary=collections.defaultdict(set)
  papers=collections.defaultdict(set)
  for r in read('../secondary-ids.csv'):
    for i in r['normalized'].split('|'):
      if i:secondary[normalize(i)].add(r['NCT'])
  for p in ['../paper-ids.csv','../reverse-papers.csv']:
    for r in read(p):
      if r['identifier']!='unparsed':papers[normalize(r['identifier'])].add(r['PMID'])
  temp=dest/'inventory.csv.part'
  f=open(temp,'w',newline='')
  out=csv.writer(f,lineterminator='\n')
  out.writerow('row id register refreshed registered enrolled prospective status target type title condition primary secondary_ids results_flag results_posted results_url link_type NCTs PMID scope WHO URL'.split())
  counts=collections.Counter()
  seen=set()
  for i,r in parse(path):
    id=r['TrialID']
    if id in seen:raise ValueError(('duplicate',i,id))
    seen.add(id)
    if not id or not r['Source Register'] or r['Prospective registration'] not in ['','No','Yes'] or r['Bridged type'] not in ['','child','parent']:raise ValueError(('unexpected',i,id))
    keys_here=list(keys(id))
    pids=set().union(*(papers[s] for s in keys_here))
    links=set().union(*(secondary[s] for s in keys_here))
    links.update(re.findall(r'NCT[0-9]{8}',r['Secondary ID'].upper()))
    if re.fullmatch('NCT[0-9]{8}',id):links.add(id)
    links={alias.get(x,x) for x in links}
    link='direct' if id in ncts else 'alias' if id in alias and alias[id] in ncts else 'secondary' if links & ncts.keys() else 'outside' if links else 'unlinked'
    scope='other field'
    for k in ['Secondary outcome','Primary outcome','Scientific title','Public title','Condition']:
      if re.search(r'\basthma',r[k],re.I):scope=k
    counts[link]+=1
    out.writerow([i,id,r['Source Register'],r['Last Refreshed on'],r['Date registration'],r['Date enrollement'],r['Prospective registration'],r['Recruitment Status'],r['Target size'],r['Study type'],r['Public title'],r['Condition'],r['Primary outcome'],re.sub(r'[^\s,;|]+@[^\s,;|]+\.[a-zA-Z]{2,}','[contact omitted]',r['Secondary ID']),r['results yes no'],r['results date posted'],r['results url link'],link,'|'.join(sorted(links)),'|'.join(sorted(pids)),scope,base+id,r['web address']])
  f.close()
  if not test and len(seen)!=9763:raise ValueError('Reconcile the new WHO representative count with the search page before replacing this snapshot')
  temp.replace(dest/'inventory.csv')
  print(counts,len(seen))
if __name__=='__main__':main()
