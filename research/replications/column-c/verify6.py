"""Run with Python 3 and NIHMS2212242-supplement-2.xlsx as the sole argument."""
import csv,hashlib,math,statistics,sys,zipfile
from xml.etree import ElementTree as ET
from pathlib import Path
path=Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest()=='1301d0466036967e90d11dcec2bce0464b8f305a3c828afdc90b9c6f8be141a1'
z=zipfile.ZipFile(path)
xml=ET.fromstring(z.read('xl/worksheets/sheet21.xml'))
blocks=[]
last=0
for row in xml.iterfind('.//{*}row'):
    i=int(row.get('r'))
    cells={c.get('r').rstrip('0123456789'):c.findtext('{*}v') for c in row.iterfind('{*}c')}
    if i==1 or not cells.get('E'):
        continue
    if i>last+1:
        blocks.append([])
    last=i
    double,total,hhip,ratio1,ratio2=[float(cells[k]) for k in 'EFGIJ']
    assert math.isclose(100*double/hhip,ratio1) and math.isclose(100*double/total,ratio2)
    blocks[-1].append([i,total,ratio1,ratio2])
assert len(blocks)==10
writer=csv.writer(sys.stdout)
writer.writerow(['Group','Rows','Mean ACTA2+ count','Mean double-positive / HHIP+ (%)','Mean double-positive / ACTA2+ (%)'])
for group,b in zip(['Control PBS']*2+['Control HDM']*4+['Mutant HDM']*4,blocks):
    writer.writerow([group,str(b[0][0])+'-'+str(b[-1][0]),*[round(statistics.mean(x),5) for x in list(zip(*b))[1:]]])
for name,subset in [('All control HDM',blocks[2:6]),('Control HDM except rows 11-13',blocks[3:6]),('All mutant HDM',blocks[6:])]:
    ratios=[statistics.mean(x[2] for x in b) for b in subset]
    print(name,'HHIP percentage mean, SEM',statistics.mean(ratios),statistics.stdev(ratios)/math.sqrt(len(ratios)),file=sys.stderr)
