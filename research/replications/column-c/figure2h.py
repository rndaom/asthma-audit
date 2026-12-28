"""Reconstruct Fig. 2H using original workbook as the only command-line argument."""
import csv,hashlib,math,sys,statistics as st,xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='1301d0466036967e90d11dcec2bce0464b8f305a3c828afdc90b9c6f8be141a1'
z=ZipFile(src)
s=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
data={}
for row in ET.fromstring(z.read('xl/worksheets/sheet14.xml')).findall('.//{*}row'):
    idx=int(row.get('r'))
    cs={c.get('r').rstrip('0123456789'):c for c in row if c.findtext('{*}v')}
    for tag,col in zip('BEHK','CFIL'):
        if col not in cs:continue
        group=s[int(cs[tag].findtext('{*}v'))]
        data.setdefault((group,col),[]).append((idx,float(cs[col].findtext('{*}v')),cs[col].get('s')))
observed=[[154.5,148.5,134.5,133],[114.5,107,94,58.5]]
# Y positions on a 190 x 250 crop starting at (750,1240) of the 1470 x 1757 PMC image.
def test(a,b):
    t=(st.mean(b)-st.mean(a))/math.sqrt((st.variance(a)+st.variance(b))/4)
    q=t/math.sqrt(6+t*t)
    return 1-(15/8)*(q-2*q**3/3+q**5/5)
def score(mask,stop,stat=st.mean):
    groups=[]
    for group in ['NEG','POS']:
        series=[]
        for col in 'CFIL':
            bit='CFI'.find(col)
            if bit!=-1 and group=='POS':bit+=3
            series.append(stat(v for r,v,s in data[group,col] if (col!='L' or r<=stop) and (s!='48' or (mask>>bit)&1)))
        groups.append(series)
    err=[abs(205.5-31.4*v-y) for g,o in zip(groups,observed) for v,y in zip(sorted(g),o)]
    return test(*groups),max(err),math.sqrt(st.mean(x**2 for x in err)),*groups
w=csv.writer(sys.stdout)
w.writerow(['Summary','Mask','Last L row','Unpaired p (df 6)','Max dot error px','RMS error px','NEG 1','NEG 2','NEG 3','NEG 4','POS 1','POS 2','POS 3','POS 4'])
matches=[]
for stat in (st.mean,st.median):
    for mask in range(64):
        for stop in range(40,64):
            p,peak,rms,a,b=score(mask,stop,stat)
            w.writerow([stat.__name__,mask,stop,p,peak,rms,*a,*b])
            if peak<=1 and round(p,4)==.0107:matches.append((stat.__name__,mask,stop))
print('Matching settings',matches,file=sys.stderr)
for mask,stop in [(63,63),(0,63),(0,59)]:
    p,peak,rms,a,b=score(mask,stop)
    print(mask,stop,p,peak,rms,a,b,file=sys.stderr)
    for arr in (a,b):
        m=st.mean(arr);se=st.stdev(arr)/2
        print('mean SEM px',m,se,205.5-31.4*m,se*31.4,file=sys.stderr)
