from pathlib import Path
import json, zipfile, csv, io, re, subprocess
source='https://drks.de/search/de/download/all-json'
archive=Path('scratch/DRKS.zip')
archive.parent.mkdir(exist_ok=True)
if not archive.exists():
  subprocess.run(['curl','-fsSL','--max-time','1200',source,'-o',str(archive)],check=True)

def stream(handle):
  buf=''
  decoder=json.JSONDecoder()
  while chunk:=handle.read(128*1024):
    buf+=chunk
    pos=0
    while True:
      while pos<len(buf) and buf[pos] in ' \t\r\n[,':pos+=1
      if pos==len(buf) or buf[pos]==']':break
      try:r,pos=decoder.raw_decode(buf,pos)
      except json.JSONDecodeError:break
      yield r
    buf=buf[pos:]
    assert len(buf)<8000000
  assert buf.strip()==']'

def english(a):
  return next((x for x in a if x['idLocale']['locale']=='en'),a[0] if a else {})
def write(f,cols):
  w=csv.writer(open(f+'.csv','w'),lineterminator='\n')
  w.writerow(cols.split())
  return w
out=write('inventory','DRKS scope title registration timing start completion status planned total primary secondary NCT results_date summary publications registry')
refs=write('references','DRKS position type link description attachment reference')
seen={}
import hashlib
count=0
with zipfile.ZipFile(archive) as z, io.TextIOWrapper(z.open(z.namelist()[0]),encoding='utf-8-sig') as handle:
  for r in stream(handle):
    n=r['drksId']
    digest=hashlib.sha256(str(r).encode()).digest()
    if n in seen:
      print(n,"duplicate",digest==seen[n])
      continue
    seen[n]=digest
    title=english(r['trialDescriptions']).get('title')
    desc=(r.get('studyCharacteristic') or {}).get('characteristicDescriptions',[])
    primary=english(desc).get('primaryOutcome')
    secondary=english(desc).get('secondaryOutcome')
    scope=''
    for k,v in [('condition',r['studiedHealthConditions']),('title',[t.get('title') for t in r['trialDescriptions']]),('primary',[t.get('primaryOutcome') for t in desc]),('secondary',[t.get('secondaryOutcome') for t in desc])]:
      if re.search(r'asthma|\bJ4[56]\b' if k=='condition' else 'asthma',str(v),re.I):
        scope=k
        break
    if not scope:continue
    rec=r.get('recruitment') or {}
    result=r.get('trialResults') or {}
    pubs=result.get('publications') or []
    ids=','.join(sorted(set(re.findall(r'NCT\d{8}',str([r.get('secondaryIds'),r.get('otherSecondaryIds')]).upper()))))
    summary=any(d.get('briefSummaryOfResultsDescription') for d in result.get('trialResultsDescriptions',[]))
    out.writerow([n,scope,title,r.get('registrationDrks'),r.get('registrationType'),rec.get('actualStartDate'),rec.get('actualCompletionDate'),rec.get('status'),rec.get('plannedParticipants'),rec.get('totalParticipants'),primary,secondary,ids,result.get('firstResultPublication'),summary,len(pubs),'https://drks.de/search/en/trial/'+n])
    for i,p in enumerate(pubs,1):
      if p.get('document'):print(n,str(p['document'])[:200])
      refs.writerow([n,i,p.get('type'),p.get('link'),p.get('description'),(p.get('document') or {}).get('name'),(p.get('document') or {}).get('reference')])
    count+=1
print(len(seen),count)
