from screen import *

def strings(obj, path=''):
  if isinstance(obj,dict):
    for k,v in obj.items():
      yield from strings(v,path+'.'+k)
  if isinstance(obj,list):
    for i,v in enumerate(obj,1):
      yield from strings(v,path+f'[{i}]')
  if isinstance(obj,str):
    yield path,obj

pattern=r"\bGCPs?\b|good clinical practi[cs]e|data (?:integrity|reliability|quality|validity|irregularit|falsif|fabricat)|fraud|misconduct|falsifi(?:ed|cation)|unreliable data|site (?:non.?(?:compli|adher)|misconduct|irregularit)|quality concerns|compliance issues|quality issues|(?:sites?|cent(?:er|re)s?|investigator).{0,45}(?:exclu|terminat|closed|omitted|removed)|(?:exclu|omit|remov).{0,52}(?:sites?|cent(?:er|re)s?)(?:\b)|(?:unreliable|invalid|questionable|compromised|unverifiable|untrustworthy) (?:clinical |study )?data"
def hits():
  for n,s in records():
    for section in ('protocolSection','resultsSection'):
      for loc,st in strings(s.get(section),section):
        if '.referencesModule.' in loc: continue
        match=re.search(pattern,st,re.I)
        if match: yield n,loc,st,match
# Numbers describe the affected set in the specified field, not all attrition.
review = {
'04250337':(17,'One site excluded due to GCP issues'),
'04178967':(18,'One site excluded due to GCP issues'),
'04157335':(8,'Japan GCP breach, 295 to 287'),
'02258542':(10,'BORA extension, 2133 to 2123 after GCP exclusions'),
'02452190':(4,'Terminated site excluded for ITT but retained for safety, 468 to 464 for ITT'),
'01995175':(10,'Invalid consent or fraudulent data at extension entry, no breakdown of the two reasons'),
'05243680':(12,'Safety set excludes data integrity/GCP sites, extension may overlap earlier trials'),
'04719832':(11,'One site. Two further participants randomized in error'),
'05274750':(4,'One site. Another participant randomized in error'),
'01199289':(10,'One site excluded even from flow, 315 to 305'),
'01576718':('', 'One site omitted following blinded review, count unresolved'),
'04609878':(125,'KALOS all populations. Five more untreated'),
'05281523':(7,'Two sites'),
'01436071':('', 'One investigator omitted after site audit, count unresolved'),
'02054130':(34,'One site, 584 to 550'),
'05755906':(17,'LITHOS four sites. Four further untreated'),
'00337675':(9,'Five further untreated, 1771 to 1757'),
'06372496':(113,'PERFORM one site. Falsification evidence reported in publication, 59 + 54 exclusions'),
'04609904':(16,'LOGOS all populations. Four further untreated'),
'00079937':('', 'Two sites replaced. 628 in flow, 576 for outcome 2. Attribution of all 52 uncertain'),
'01197794':(3,'Centre 4323, identified after completion, one active and two placebo'),
'01479621':('', 'One site omitted, count unresolved'),
'00783198':(5,'One site omitted from efficacy and safety analyses'),
'05274815':(7,'WAYFINDER potential data fraud, 305 to 298'),
'04718103':(12,'Two sites excluded. Five further randomized in error'),
'01629823':(15,'One site with data irregularities, 209 to 194'),
'05202262':(60,'VATHOS 11 sites. Four further untreated'),
'04718389':(27,'Four sites. FAS 1717 minus 27 minus three untreated yields 1687. Safety-modified set 1714'),
'01431950':('', 'One investigator omitted after site audit, count unresolved'),
'05398263':(3,'SUNRISE one site, three of 125 randomized plus a screen failure'),
'04570657':(15,'Unable to confirm data validity at one centre, 250 to 235'),
}
other={
'01920893':'Technical problems affecting reliability',
'04092582':'Pandemic pause due to missed visits/doses',
'01479595':'Diary analysis unavailable, implausible values and variability',
'04613739':'One plus three potential duplicate or fraudulent entries recorded as noncompletion',
'00556673':'Seven excluded from PD analysis after inadvertent unblinding',
'01508936':'Two centres omitted, reason unspecified. 511 minus 15 not analyzed minus four untreated yields 492',
'00687531':'Possible reporting quality problems due to protocol deviations, no quantified effect',
}

def main():
  by=defaultdict(list)
  for n,loc,st,m in hits():
    by[n].append((loc,m.group()))
  assert set(review.keys()|other.keys())<={n[3:] for n in by}
  with open('quality.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['NCT','classification','reported_exclusions','disposition','first_result_or_protocol_locator','matched_fields','registry'])
    count=Counter()
    for n,fields in sorted(by.items()):
      k=n[3:]
      fields.sort(key=lambda x:not x[0].startswith('resultsSection'))
      loc=fields[0][0]
      category='no explicit integrity exclusion in hit'
      num=''
      note='Eligibility, study planning, definition, routine oversight or administrative mention'
      if k in review:
        category='reported GCP or integrity exclusion'
        num,note=review[k]
      elif k in other:
        category='other quality or attrition issue'
        note=other[k]
      elif 'participantFlowModule' in loc or 'statusModule' in loc:
        note='Closure or termination context without an identified integrity reason'
      count[category]+=1
      w.writerow([n,category,num,note,loc,len(fields),'https://clinicaltrials.gov/study/'+n])
    print(len(by),sum(len(x) for x in by.values()),count)

if __name__=='__main__':
  main()
