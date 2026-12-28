from match import *
from search_us import additional
from math import sqrt

def writer(name,header):
  f=csv.writer(open(name+'.csv','w',newline=''),lineterminator='\n')
  f.writerow(header.split())
  return f

def execute():
  core=dict(us())
  records=dict(additional())
  records.update(core)
  refs=matches(records)
  rows=inventory()
  out=writer('inventory','CTIS code EudraCT status EU_end title conditions primary_endpoint secondary_or_other_text NCT link_basis cohort US_status US_results US_enrollment US_primary first_received EU_summary_pdfs EU_CSR disposition URL NCT_URL')
  docs=writer('documents','CTIS title UUID pages document')
  notices=writer('events','CTIS event locator event_key detail URL')
  for e,t in rows.items():
    d=record(e)
    a=d['authorizedApplication']
    ct=a['authorizedPartI']['trialDetails']['clinicalTrialIdentifiers']
    eu=(a.get('eudraCt') or {}).get('eudraCtCode','')
    sec=ct.get('secondaryIdentifyingNumbers',{})
    hits=defaultdict(list)
    for tag,value in [('CTIS',e),('CTIS stem',e[:14]),('sponsor code',t.get('shortTitle')),('title',t.get('ctTitle')),('EudraCT',eu)]:
      if value and len(norm(value))>=4:
        for n in sorted(refs[norm(value)]):hits[n].append(tag)
    for n in re.findall(r'NCT\d{8}',str(sec)):hits[n].append('explicit NCT')
    if e=='2025-524495-39-00':
      hits.clear()  # DIRECTION asthma and diabetes trials have different interventions.
    if e=='2023-505198-34-00':
      hits.pop('NCT04746040',None)  # Same title, different sponsor protocol and dates.
    if len(hits)>1:
      code=norm(t.get('shortTitle','') or '')
      for key in hits:
        org=records[key]['protocolSection']['identificationModule'].get('orgStudyIdInfo',{}).get('id','')
        if len(code)>=8 and norm(org).startswith(code):hits[key].append('protocol prefix')
      high={k:v for k,v in hits.items() if set(v)&{'CTIS','CTIS stem','explicit NCT','protocol prefix','EudraCT'}}
      if len(high)==1:hits=high
    n=next(iter(hits)) if len(hits)==1 else ''
    s=records.get(n,{})
    p=s.get('protocolSection',{})
    eu_results=results(d)
    csr=len(d.get('results',{}).get('clinicalStudyReports',[]))
    status='summary available' if eu_results else 'CSR only' if csr else 'no summary or CSR in response'
    url=base+'retrieve/'+e
    for x in eu_results:
      path=cache/(x['uuid']+'.txt')
      docs.writerow([e,x['title'],x['uuid'],path.read_text().count('\f') if path.exists() else 'unread',document(e,x)])
    if e=='2023-510248-19-00':
      x=next(x for x in d['documents'] if 'CSR Errata' in x['title'])
      from reports import fetch_pdf
      docs.writerow([e,x['title'],x['uuid'],fetch_pdf(e,x).read_text().count('\f'),document(e,x)])
    out.writerow([e,t.get('shortTitle'),eu,d['ctStatus'],d.get('endDateEU'),t['ctTitle'],t.get('conditions'),t.get('primaryEndPoint'),t.get('endPoint'),','.join(hits),' | '.join(', '.join(x) for x in hits.values()),'main inventory' if n in core else 'additional US record' if s else 'explicit ID outside retrieval' if n else 'unresolved',p.get('statusModule',{}).get('overallStatus'),s.get('hasResults'),p.get('designModule',{}).get('enrollmentInfo',{}).get('count'),' | '.join(x['measure'] for x in p.get('outcomesModule',{}).get('primaryOutcomes',[])),t['resultsFirstReceived'],len(eu_results),csr,status,url,'https://clinicaltrials.gov/study/'+n if n else ''])
    ev=d.get('events',{})
    for k in ['temporaryHaltList','seriousBreaches','urgentSafetyMeasures','unexpectedEvents','correctiveMeasures']:
      for i,x in enumerate((d if k=='correctiveMeasures' else ev).get(k,[]),1):
        detail=', '.join(x.get('impactedAreaList',[])) or ', '.join(v.get('name','') for v in x.get('reasonList',[])) or x.get('inResponseTo') or ', '.join(x.get('correctiveMeasureReasons',[]))
        notices.writerow([e,k,i,x.get('businessKey'),detail,url])
    for i,x in enumerate(ev.get('trialEvents',[]),1):
      if x.get('earlyTerminationReason'):
        notices.writerow([e,'trialEvents',i,x.get('mscName'),x['earlyTerminationReason'].get('name'),url])
  print('DUDIMO age SD, minimum after rounding',sqrt((18*9.5**2+4*4.5**2)/23))
  print('DUDIMO IgE weighted mean',(19*329.9+5*90.5)/24)
  print('MANDARA expected upper endpoint',2*.1569-.0067)
  print('PRESERV pooled SD and standardized difference',sqrt((53*406**2+23*265**2)/76),-397/sqrt((53*406**2+23*265**2)/76))

if __name__=='__main__':execute()
