"""Run python3 bars.py journal.jpg all.csv > bars.csv. Requires ImageMagick and the publisher Figure 2 image."""
import sys,statistics as st,hashlib,csv,subprocess,math
from pathlib import Path
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='5d328bb775d9d598dd77e95465af6faf31db6a915c5263cc5978297a24a27e49'
a=subprocess.check_output(['magick',sys.argv[1],'-crop','500x650+1600+2740','-colorspace','gray','-depth','8','-strip','gray:-'])
assert len(a)==500*650
def ycenter(x1,x2,y):
    span=range(y-3,y+4)
    ink=[sum(max(0,245-a[j*500+x]) for x in range(x1,x2)) for j in span]
    return sum(i*j for i,j in zip(ink,span))/sum(ink)
ticks=[ycenter(188,196,i) for i in [545,472,400,329,257,187]]
m,b=st.linear_regression(range(6),ticks)
err=[j-i*m-b for i,j in enumerate(ticks)]
print('y-axis',ticks,'slope',m,'intercept',b,'errors',err,'rms',math.sqrt(st.mean(x*x for x in err)),file=sys.stderr)
seen={'POS':[ycenter(264,272,i) for i in (262,289,317)],'NEG':[ycenter(410,417,i) for i in (389,402,412)]}
seen['NEG'][1]=ycenter(422,437,402)
print('cap and bar centers',seen,file=sys.stderr)
w=csv.writer(sys.stdout)
w.writerow('mask,group,mean,SEM,observed_top,observed_mean,observed_bottom,pred_top,pred_mean,pred_bottom,residual_top,residual_mean,residual_bottom'.split(','))
for row in csv.DictReader(open(sys.argv[2])):
    if row['Summary']!='mean':continue
    if not ((row['Last L row']=='59' and row['Mask'] in ('0','3','32','35')) or (row['Last L row']=='63' and row['Mask'] in ('0','63'))):continue
    for g in ('POS','NEG'):
        v=[float(row[f'{g} {i}']) for i in range(1,5)]
        mean=st.mean(v);se=st.stdev(v)/2
        pred=[b+m*(mean+i*se) for i in (1,0,-1)]
        w.writerow([row['Mask']+'-L'+row['Last L row'],g,mean,se,*seen[g],*pred,*[x-y for x,y in zip(seen[g],pred)]])
