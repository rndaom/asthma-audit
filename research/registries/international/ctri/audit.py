from match import *
from reverse import reverse
import datetime

def rows(path):
  return list(csv.DictReader(open(path+'.csv')))
def write(path,fields):
  out=csv.writer(open(path+'.csv','w',newline=''),lineterminator='\n')
  out.writerow(fields.split())
  return out

def short_title(t):
  return re.sub(r'(?i)artificial intelligence','[…] ',clean(t)).replace('  ',' ')

def main():
  studies={m['TrialID']:repair(m) if m.get('diagnosis') else m for m in who_download()}
  index=lookup()
  us=defaultdict(list)
  for name in ['registered-primary','additional-registered-primary']:
    for row in rows('../../'+name):
      us[row['NCT']].append(row['measure']+' '+row['timeframe'])
  review={r['paper']:r for r in rows('review')}
  source=sources()
  for k,t,p in reverse():source[k]=(t,p)
  links=defaultdict(list)
  lit=write('literature','paper title registry_or_candidate match evaluation note URL')
  for k,(title,t) in source.items():
    code=codes(t)
    manual={'24553973':'CTRI/2012/11/003148','26108085':'CTRI/2014/08/004833'}
    ref=manual.get(k) or (code[0] if code else '')
    label='candidate via title and population' if k in manual else ('identifier' if ref else 'no CTRI ID extracted')
    if ref in studies: links[ref].append(k)
    if ref and ref not in studies: label+=' outside export'
    r=review.get(k,{})
    if ref in studies: assert r,k
    url='https://pubmed.ncbi.nlm.nih.gov/'+k+'/' if k.isdigit() else 'https://europepmc.org/article/PPR/'+k
    lit.writerow([k,short_title(title),ref,label,r.get('assessment','outside match set'),r.get('note',''),url])
  out=write('registry','CTRI source title condition registered enrollment days_after_registration target study_type recruitment primary secondary_ID US_candidate publication_ID disposition source_link WHO_link')
  cross=write('crosswalk','CTRI stated_NCT protocol_matches title_matches selected_NCT Indian_primary US_primary disposition US_link')
  exceptions={
    'NCT01172808':'Twin identifier conflict. EudraCT and sponsor IDs select 205.418.',
    'NCT06609239':'Safety versus exacerbations and different time horizon. Version check needed.',
    'NCT01449162':'Documented AB07015 amendments. See PMID 35698580.',
    'NCT03771040':'48 weeks versus entire exposure. See sponsor slides 36-37.',
    'NCT02255136':'Interleukin endpoint aligns. Additional primary markers in India.',
    'NCT01444430':'Time to event versus counts. Check time-to-event analysis.',
    'NCT00941798':'Rate versus time to first event. Different summaries.',
    'NCT00839800':'Time to first versus proportion. Different summaries.'}
  for code,m in studies.items():
    cited,protocol,title=match(m,index)
    ncts=sorted(protocol or title or cited)
    if code=='CTRI/2012/02/002419':ncts=['NCT02255136']
    primary=clean(m['Primary outcome'])
    for n in ncts:
      cross.writerow([code,'|'.join(sorted(cited)),str({k:sorted(v) for k,v in protocol.items()}),'|'.join(sorted(title)),n,primary,' | '.join(us[n]),exceptions.get(n,'Related endpoint or design, exact estimand not established'),'https://clinicaltrials.gov/study/'+n])
    def date(field):
      return datetime.datetime.strptime(m[field].replace('-','/'),'%d/%m/%Y').date()
    try:delay=(date('Date enrollement')-date('Date registration')).days
    except ValueError:delay=''
    status=[]
    if ncts: status.append('CT.gov candidate')
    if links[code]:status.append('literature assessed')
    if not status:status=['no ID or title match by screen']
    out.writerow([code,m.get('diagnosis','WHO export'),short_title(m['Scientific title']),clean(m['Condition']),m['Date registration'],m['Date enrollement'],delay,m['Target size'],m['Study type'],m['Recruitment Status'],primary,('contact omitted' if '@' in m['Secondary ID'] else clean(m['Secondary ID'])),'|'.join(ncts),'|'.join(links[code]),' + '.join(status),m['web address'],'https://trialsearch.who.int/Trial2.aspx?TrialID='+code])

if __name__=='__main__':main()
