"""Check aggregate PERFORM table arithmetic from the paper and supplement."""
from pathlib import Path
import xml.etree.ElementTree as ET
import csv, urllib.request, zipfile
from screen import records

def cached(name,url):
  path=Path('scratch')/name
  path.parent.mkdir(exist_ok=True)
  if not path.exists():
    path.write_bytes(urllib.request.urlopen(url,timeout=60).read())
  return path

xml=cached('perform.xml','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13159957/fullTextXML')
paper=ET.parse(xml)
doc=next(x.get('{http://www.w3.org/1999/xlink}href') for x in paper.findall('.//ext-link') if x.get('{http://www.w3.org/1999/xlink}href','').endswith('materials.docx'))
supp=cached('supp.docx',doc)
with zipfile.ZipFile(supp) as z:
  src=ET.fromstring(z.read('word/document.xml'))
def txt(x):
  return ''.join(t.text or '' for t in x.findall('.//{*}t'))
lines=[txt(x) for x in src.findall('.//{*}p')]
def table(i):
  first=next(j for j,x in enumerate(lines) if x.startswith(f'Supplementary Table {i}.'))
  return lines[first:next((j for j,x in enumerate(lines) if j>first and x.startswith('Supplementary Table ')),len(lines))]
main=next(' '.join(t.itertext()) for t in paper.findall('.//table-wrap') if ''.join(t.itertext()).startswith('Table 2'))
s=next(s for n,s in records() if n=='NCT06372496')
f=s['resultsSection']['participantFlowModule']['periods'][0]
excluded=[int(v['numSubjects']) for r in f['dropWithdraws'] if 'integrity' in r['type'] for v in r['reasons']]
assert [int(t) for t in table(3) if t.isdigit()][-18:-9]==[619,617,1236,604,600,1204,678,671,1349]
with open('perform.csv','w',newline='') as out:
  w=csv.writer(out,lineterminator='\n')
  w.writerow(['metric','arm','modified1_table2','full_supplement','delta','site_exclusions','source_supplement_table'])
  for label,values,offset,idx in [('Analysis set',[619,617],0,3),('FEV1 n',[562,546],1,8),('ACQ responders',[489,443],2,10),('ACQ missing nonresponders',[61,72],3,10)]:
    for j,(group,x) in enumerate(zip(['FF/UMEC/VI','ICS/LABA'],values)):
      assert str(x) in main
      t=table(idx)
      pos=t.index('FAS') if idx!=3 else t.index('FAS, nc')
      y=int(t[pos+[1,1,7,13][offset]+j].split('/')[0].replace('n=','').split()[0])
      if offset in (0,1): assert y-x==excluded[j]
      w.writerow([label,group,x,y,y-x,excluded[j],idx])
