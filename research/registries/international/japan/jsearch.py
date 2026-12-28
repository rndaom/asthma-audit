from bridge import *
ids=set()
for i,r in parse(Path('../who/scratch/standard.csv')):
  if not r['TrialID'].startswith('JPRN-jRCT'):continue
  ids.add(r['TrialID'][5:])
  ids.update(re.findall(r'JapicCTI-\d+',r['Secondary ID']))
found=set()
for i in range(0,len(ids),70):
  q=' OR '.join(sorted(ids)[i:i+70])
  data=json.loads(get('esearch',dict(term=q,retmode='json',retmax=9999),'jsearch'+str(i)))['esearchresult']
  assert int(data['count'])==len(data['idlist'])<250
  found.update(data['idlist'])
known={a.findtext('./*/PMID') for f in Path('scratch').glob('*.xml') if f.stem not in ('reach','jlinked') for a in ET.parse(f).getroot()}
print('jRCT/Japic',len(ids),len(found),len(found-known),flush=True)
if found-known:get('efetch',dict(id=','.join(sorted(found-known)),retmode='xml'),'jlinked.xml')
