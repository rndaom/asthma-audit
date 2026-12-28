from collections import defaultdict, Counter
import csv,re
from reverse import normalize

def read(path):
  with open(path,encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def run(prefix='',who='../who/inventory.csv'):
  rows=[r for r in read(who) if r['register'] in ('ChiCTR','ITMCTR')]
  trials={normalize(r['id']):r for r in rows}
  all_ids={normalize(r['id']):r['id'] for r in rows}
  pairs=defaultdict(set)
  publications=defaultdict(set)
  trial_names=defaultdict(set)
  nct=defaultdict(set)
  aliases=defaultdict(set)
  for r in read('../../inventory.csv'):
    trial_names[normalize(r['title'])].add(r['NCT'])
  for r in read('../secondary-ids.csv'):
    nct[normalize(r['identifier'])].add(r['NCT'])
  for code,r in trials.items():
    for tag in re.split('[;|]',r['secondary_ids']):
      key=normalize(tag).replace('CHIMCTR','ITMCTR')
      if key.startswith(('CHICTR','ITMCTR')) and key!=code:
        aliases[code].add(key)
        if key in trials:
          pairs[code].add(key)
          pairs[key].add(code)
    if r['NCTs']:nct[code].update(r['NCTs'].split('|'))
  sources=defaultdict(set)
  for f in ('../paper-ids.csv','../reverse-papers.csv',prefix+'pubmed.csv'):
    for r in read(f):
      k=normalize(r.get('identifier',r.get('trial','')))
      if k.startswith(('CHICTR','ITMCTR')):
        sources[k,r['PMID']].add(f.split('/')[-1])
        publications[k].add(r['PMID'])
  for r in read('../who/pubmed.csv'):
    k=normalize(r['matched_ID'])
    if k.startswith('ITMCTR') and k in trials:
      sources[k,r['PMID']].add('who/pubmed.csv')
      publications[k].add(r['PMID'])
      notes[r['PMID']]='protocol title only'
  with open(prefix+'papers.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('identifier PMID source in_WHO_export disposition URL'.split())
    for (k,pmid),source in sorted(sources.items()):
      d='identifier only' if k in trials else 'outside export or unresolved spelling'
      if pmid in notes:d=notes[pmid]
      out.writerow([all_ids.get(k,k),pmid,'|'.join(sorted(source)),k in trials,d,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
  def parts(r,key):
    return sorted(normalize(token) for token in r[key].split(';') if token.strip())
  with open(prefix+'registrations.csv','w') as f,open(prefix+'bridges.csv','w') as g:
    out=csv.writer(f,lineterminator='\n')
    bridges=csv.writer(g,lineterminator='\n')
    out.writerow('id WHO_row scope registered enrolled prospective status target primary WHO_results direct_NCT candidate_NCT_by_title paired_registry external_secondary PMIDs disposition WHO_URL'.split())
    bridges.writerow('ChiCTR ITMCTR title_equal date_equal target_equal primary_equal target_unordered primary_unordered NCT'.split())
    for k,r in trials.items():
      matching=trial_names[normalize(r['title'])]-nct[k]
      codes=pairs[k]
      citation=publications[k]
      verdict='identifier link, endpoint requires verification' if citation else 'no direct publication hit'
      if any(i in notes for i in citation): verdict='see paper disposition'
      if not citation and r['results_flag'].lower() in ('1','yes','true'):verdict='results indicated, no publication hit'
      if not citation and any(publications[code] for code in codes):verdict='paper via paired registry only'
      join=lambda s:'|'.join(sorted(s))
      out.writerow([r['id'],r['row'],r['scope'],r['registered'],r['enrolled'],r['prospective'],r['status'],r['target'],r['primary'],r['results_flag'],join(nct[k]),join(matching),join(all_ids[c] for c in codes),join(aliases[k]-codes),join(citation),verdict,r['WHO']])
      if k.startswith('CHICTR'):
        for key in sorted(codes):
          s=trials[key]
          bridges.writerow([r['id'],s['id'],*[normalize(r[t])==normalize(s[t]) for t in ['title','registered','target','primary']],*[parts(r,t)==parts(s,t) for t in ['target','primary']],join(nct[k]|nct[key])])
  print(Counter(r['register'] for r in rows),len(sources))

notes={
 '34612663':'Asthma report cites ChiCTR1800017162, 57 assigned and 55 retained',
 '35343796':'Coronary study shares asthma ID, do not pool',
 '40205578':'Ethics text matches part II only',
 '24341820':'Table 3 reversed RR, see FINDINGS',
 '25189222':'Table 3 RR aligns, independence uncertain, see FINDINGS',
 '36910483':'Primary definition and attrition, see FINDINGS',
 '29755346':'Flow and secondary p values, see FINDINGS',
 '33148308':'Protocol, exacerbations primary, target 72',
 '34524953':'Outcomes, 22 enrolled and 20 followed, see FINDINGS',
 '32727619':'Protocol, FEV1 primary',
 '36539844':'Statistical plan, FEV1 primary',
 '39368543':'Abstract, 61 omalizumab patients, CT emphasis',
 '43008069':'Abstract, 24 benralizumab patients, remission emphasis',
 '40498281':'Abstract, 156 randomized, FEV1 reported',
 '33894543':'Abstract, 112 dyads, caregiver scores and unscheduled visits',
 '31241192':'Abstract, 152 children, exacerbation frequency primary',
 '29337030':'Index only, rhinosinusitis, also NCT02110654',
 '28740537':'Paper primary outcomes and group totals checked',
 '28050193':'Outcome hierarchy, demographics, p and quartile checks, see FINDINGS',
 '37689703':'Spelling differs from ChiCTR-RRC-17011738, verify by topic',
 '21156079':'Protocol, no efficacy inference',
 '30606237':'Protocol, cough VAS primary',
 '32727603':'Protocol, allergic rhinitis in asthmatic children',
 '32410641':'Protocol, acupuncture, AQLQ',
 '33407788':'Protocol, acupuncture, AQLQ',
 '34795951':'Protocol, diagnostic validation',
 '40547124':'Protocol, child education',
}
notes.update({r['PMID']:r['note'] for r in read('review.csv')})
if __name__=='__main__':run()
