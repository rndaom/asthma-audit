from retrieve import cache,search
import os,zipfile,shutil,html,re,collections,datetime as dt,json
from array import array

def extract():
  path=cache/'all.xlsx'
  if not path.exists():
    with zipfile.ZipFile(search()) as z, path.open('wb') as f:
      shutil.copyfileobj(z.open(next(n for n in z.namelist() if n.endswith('.xlsx'))),f)
  z=zipfile.ZipFile(path)
  table=cache/'strings'
  if not table.exists():
    with table.open('wb') as out:
      shutil.copyfileobj(z.open('xl/sharedStrings.xml'),out)
  f=table.open('rb')
  idx=array('I')
  tail=b''
  end=0
  while data:=f.read(1048576):
    buf=tail+data
    idx.extend(m.start()+end-len(tail) for m in re.finditer(b'<x:si>',buf))
    tail=buf[-5:]
    end+=len(data)
  idx.append(end)
  def lookup(x):
    i=int(x)
    f.seek(idx[i])
    return ' '.join(html.unescape(re.sub('<[^>]+>','',f.read(idx[i+1]-idx[i]).decode())).split())
  pattern=re.compile(rb'<x:c [^>]*?( t="s")?><x:v>([^<]*)</x:v></x:c>')
  def rows(k):
    tail=b''
    source=z.open('xl/worksheets/sheet%d.xml'%k)
    skip=True
    while data:=source.read(524288):
      *block,tail=(tail+data).split(b'</x:row>')
      for row in block:
        if skip:
          skip=False
          continue
        yield pattern.findall(row)
  def value(cell):
    t,v=cell
    return lookup(v) if t else v.decode()
  def date(cell):
    v=value(cell)
    return str(dt.date(1899,12,30)+dt.timedelta(days=int(float(v)))) if v else ''
  records={}
  stem=re.compile('asthma',re.I)
  for row in rows(1):
    assert len(row)==65,len(row)
    r={k:value(row[i]) for i,k in [(0,'id'),(1,'number'),(4,'title'),(5,'scientific'),(8,'related'),(20,'type'),(46,'target'),(47,'final'),(51,'status'),(53,'reason'),(54,'other'),(63,'publication')]}
    r.update(submit=date(row[2]),registered=date(row[3]),start=date(row[43]),end=date(row[45]),last=date(row[50]),hits=[],sample=[],sources=[],additional=[],health=[],codes=[])
    r['context']=[k for i,k in [(9,'intervention'),(10,'comparator'),(12,'inclusion'),(19,'exclusion'),(30,'statistics'),(61,'summary'),(63,'publication'),(64,'notes')] if stem.search(value(row[i]))]
    if stem.search(r['title']+' '+r['scientific']):r['hits'].append('title')
    assert r['id'] not in records
    records[r['id']]=r
  print(len(records),flush=True)
  for k,key in [(2,'additional'),(3,'health'),(4,'codes'),(6,'primary'),(7,'secondary')]:
    for row in rows(k):
      r=records[value(row[0])]
      vals=list(map(value,row[1:]))
      if k<=4:r[key].append(vals[-1])
      if k!=2 and stem.search(' '.join(vals)) and key not in r['hits']:r['hits'].append(key)
    print(key,sum(key in r['hits'] for r in records.values()),flush=True)
  keep={i:r for i,r in records.items() if r['hits']}
  for k,key in [(6,'primary'),(7,'secondary'),(18,'results')]:
    for row in rows(k):
      rid=value(row[0])
      if rid in keep:
        vals=[value(cell) for cell in row[1:]]
        if k==18:keep[rid]['sources'].append(vals)
        else:keep[rid]['sample'].append([key]+vals)
  print(len(keep))
  (cache/'context').write_text(json.dumps([r for r in records.values() if r['context'] and not r['hits']]))
  (cache/'screen').write_text(json.dumps(keep))
  (cache/'titles').write_text(json.dumps({i:[r['number'],r['title'],r['scientific']] for i,r in records.items()}))
if __name__=='__main__':extract()
