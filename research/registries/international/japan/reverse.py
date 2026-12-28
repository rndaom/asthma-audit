from screen import *
ids=sorted(json.load(open('scratch/selected')))
known=set(json.load(open('scratch/search'))['esearchresult']['idlist'])
allpm=set()
for i in range(0,len(ids),80):
  query=' OR '.join(ids[i:i+80])
  r=json.loads(get('esearch',dict(term=query,retmax=9999,retmode='json'),'reverse'+str(i)))['esearchresult']
  assert len(r['idlist'])==int(r['count'])
  allpm.update(r['idlist'])
  print(i,len(allpm),len(allpm-known),flush=True)
extra=sorted(allpm-known)
for i in range(0,len(extra),90):
  print('additional',i,len(ET.fromstring(get('efetch',dict(id=','.join(extra[i:i+90]),retmode='xml'),'new'+str(i)+'.xml'))),flush=True)
