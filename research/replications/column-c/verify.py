"""Pass a saved copy of https://pmc.ncbi.nlm.nih.gov/articles/PMC10698450/ as argument."""
import re,sys,html,csv,math
def txt(s):
    return ' '.join(html.unescape(re.sub('<[^>]*>','',s)).split())
source=open(sys.argv[1]).read()
tables=[[[txt(x) for x in re.findall('<t[hd].*?</t[hd]>',r,re.S)] for r in re.findall('<tr.*?</tr>',table,re.S)] for table in re.findall('<table.*?</table>',source,re.S)]
between=[]
within=[]
for i,tab in enumerate(tables[2:8],3):
    if i<6:
        for r in tab[2:]:
            between += [(str(i),r[3],r[4]),(str(i),r[7],r[8])]
    else:
        between += [(str(i),t,p) for t,p in zip(tab[4][1:],tab[5][1:]) if t]
        for j in range(3,len(tab[2]),4):
            within += [(str(i),r[j],r[j+1]) for r in tab[2:4]]
rows=list(csv.DictReader(open('pairs.csv')))
assert between+within==[(r['Table'],r['Printed t'],r['Printed p']) for r in rows]
print(len(rows),'printed pairs match archived HTML.')
def integral(t,df):
    n=2000
    a=math.atan(t/math.sqrt(df));h=(math.pi/2-a)/n
    scale=2/math.sqrt(math.pi)*math.exp(math.lgamma((df+1)/2)-math.lgamma(df/2))
    return scale*h/3*sum((1 if i in [0,n] else 4 if i%2 else 2)*math.cos(a+i*h)**(df-1) for i in range(n+1))
def check(df1,df2,half):
    ok=[];tolerant=[];errors=[]
    edges=[]
    for i,r in enumerate(rows):
        t=abs(float(r['Printed t']));p=float(r['Printed p']);delta=.5*10**-len(r['Printed t'].split('.')[1])
        lo=integral(t+delta,df2);hi=integral(t-delta,df1)
        if (df1,df2)==(64,128):
            errors.extend([abs(lo-float(r['Smallest p df 64-128'])),abs(hi-float(r['Largest p df 64-128']))])
        def match(a,b,width):return a<=p+width and b>=p-width
        ok.append(match(lo,hi,.0005))
        tolerant.append(match(lo,hi,.001) or (half and match(lo/2,hi/2,.001)))
        edges.append([j for j,k in enumerate(rows) if lo<=float(k['Printed p'])+.0005 and hi>=float(k['Printed p'])-.0005])
    print('df',df1,df2,'failures',len(rows)-sum(ok),'failures liberal tolerance',len(rows)-sum(tolerant),'allowed one-sided too?',half)
    if errors:print('Maximum discrepancy between numerical integral and exact recurrence',max(errors));assert max(errors)<1e-9
    print('Any compatible p anywhere for',sum(bool(e) for e in edges),'test statistics')
check(64,128,False);check(64,128,True);check(30,200,True)
