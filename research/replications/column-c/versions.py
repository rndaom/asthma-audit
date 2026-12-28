import xml.etree.ElementTree as E,zipfile,sys
def get(fn):
 z=zipfile.ZipFile(fn)
 ss=[''.join(c.itertext()) for c in E.fromstring(z.read('xl/sharedStrings.xml'))]
 d={}
 for i,t in enumerate(E.fromstring(z.read('xl/workbook.xml')).iterfind('.//{*}sheet'),1):
  grid={}
  for c in E.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).iterfind('.//{*}c'):
   v=c.findtext('{*}v')
   if v is None:continue
   if c.get('t')=='s':v=ss[int(v)]
   elif c.get('t') in [None,'n']:v=float(v)
   grid[c.get('r')]=v
  d[t.get('sheetId')]=t.get('name'),grid
 return d
a,b=map(get,sys.argv[1:3])
for i,(name,grid) in a.items():
 k,ng=b[i]
 diff=[(j,grid.get(j),ng.get(j)) for j in sorted(grid.keys()|ng.keys()) if grid.get(j)!=ng.get(j)]
 print(i,name,k,len(grid),len(ng),len(diff),str(diff[:3])[:110])
 if i=='15':print('All changes',str(diff)[:900])
print('New ID 35',b['35'][0],len(b['35'][1]))
