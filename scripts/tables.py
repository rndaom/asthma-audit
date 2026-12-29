"""Screen aggregate t and p columns and rows in open-access PMC article XML."""
from pathlib import Path
import sys,subprocess,urllib.request,urllib.error,time,math,csv,json,re,hashlib,fcntl
import xml.etree.ElementTree as ET

def token(v):
    return re.sub(r'[.\s−_-]','',''.join(v.itertext()).lower())
def kind(v):
    s=token(v)
    if s in ('t','tvalue','tstatistic','tscore'):return 't'
    if s in ('p','pvalue','probability'):return 'p'
    return ''
def number(v):
    s=''.join(v.itertext()).strip().replace('−','-')
    if re.fullmatch(r'[-+]?\d{0,4}\.\d{1,7}',s):
        return s
def half(n):return .5*10**(-len(n.split('.')[1]))
def evaluate(t,p):
    if not (t and p and 0<float(p)<=1):return None
    limit=math.erfc((abs(float(t))+half(t))/math.sqrt(2))
    return limit, float(p)+half(p)<limit-1e-12

def spans(row):
    try:
        widths = [int(cell.get('colspan', '1')) for cell in row]
    except ValueError:
        return None
    return widths if all(width > 0 for width in widths) else None

def candidates(table):
    rows=[list(row) for row in table.iter('tr')]
    for i,row in enumerate(rows):
        labels = [kind(cell) for cell in row]
        if 't' not in labels:
            continue
        widths = spans(row)
        if not widths:
            continue
        if (labels[0]=='t' and i+1<len(rows) and len(rows[i+1])==len(row)
                and kind(rows[i+1][0])=='p' and spans(rows[i+1])==widths):
            for j in range(1,len(row)):
                yield (i+1,j+1,'down',number(row[j]),number(rows[i+1][j]))
        col=0
        for j,label in enumerate(labels):
            if label=='t' and j+1<len(row) and labels[j+1]=='p':
                width=sum(widths)
                for k in range(i+1,len(rows)):
                    data=rows[k]
                    if len(data)!=width or any(x.get('colspan','1')!='1' for x in data):continue
                    if col+1<len(data):
                        yield (k+1,col+1,'across',number(data[col]),number(data[col+1]))
            col+=widths[j]
def summarize(raw):
    if b'<!ENTITY' in raw:raise ValueError('entity')
    root=ET.fromstring(raw)
    if root.tag!='article':raise ValueError('unexpected root')
    tables=root.findall('.//table-wrap')
    results=[]
    for i,tb in enumerate(tables,1):
        for a,b,d,t,p in sorted(set(candidates(tb)),key=str):
            res=evaluate(t,p)
            if res:results.append([i,a,b,d,t,p,format(res[0],'.10g'),int(res[1])])
    return len(tables),results
def get(pmc):
    url=f'https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml'
    for attempt in range(3):
        start=time.monotonic()
        try:
            with urllib.request.urlopen(url,timeout=20) as response:
                raw=response.read(8000001)
            if len(raw)>8000000:return ['size_limit','',0,[]]
            digest=hashlib.sha256(raw).hexdigest()
            n,found=summarize(raw)
            return ['parsed',digest,n,found]
        except urllib.error.HTTPError as e:
            error=f'HTTP_{e.code}'
            if e.code in (400,401,403,404):break
            if e.code in (429,503):time.sleep(max(60,int(e.headers.get('Retry-After','0'))))
        except (ET.ParseError,ValueError,OverflowError,IndexError) as e:
            return [type(e).__name__,'',0,[]]
        except (TimeoutError,OSError) as e:
            error=type(e).__name__
        finally:time.sleep(max(.15,1.05-(time.monotonic()-start)))
        if attempt<2:time.sleep(3**(attempt+1))
    return [error,'',0,[]]
def work():
    folder=Path('.local/aggregate')
    folder.mkdir(parents=True,exist_ok=True)
    lock=(folder/'lock').open('w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    done=set()
    for f in folder.glob('*.jsonl'):
        with f.open() as fp:done.update(json.loads(x)[0] for x in fp)
    n=0
    for path in sorted(Path('data/direct').glob('index-*.csv')):
        with path.open() as f:rows=list(csv.DictReader(f))
        rows.sort(key=lambda r:(r['match']!='title',r['notice']!='1',r['id']))
        for row in rows:
            pmc=row['pmcid']
            if pmc in done or row['open_access']!='Y' or not re.fullmatch('PMC[0-9]+',pmc):continue
            if Path('.local/stop').exists():return
            result=get(pmc)
            with (folder/(path.stem+'.jsonl')).open('a') as out:
                out.write(json.dumps([pmc,*result],separators=(',',':'))+'\n')
            done.add(pmc)
            if len(done)%100==0:print(len(done),flush=True)
            n=n+1 if result[0]!='parsed' else 0
            if n>=12:raise RuntimeError('Check consecutive unavailable sources')
def export():
    dest=Path('data/tables')
    dest.mkdir(exist_ok=True)
    status=[['pmcid','result','sha256','tables','pairs','flags']]
    pairs=[['pmcid','table','row','column','direction','t','p','normal_lower_bound','flag']]
    for path in sorted(Path('.local/aggregate').glob('*.jsonl')):
        with path.open() as f:
            for line in f:
                if not line.endswith('\n'):continue
                pmc,s,d,t,obs=json.loads(line)
                status.append([pmc,s,d,t,len(obs),sum(r[-1] for r in obs)])
                for r in obs:pairs.append([pmc,*r])
    assert len(set(r[0] for r in status))==len(status)
    for name,values in [('checks',status),('pairs',pairs)]:
        with (dest/f'{name}.csv').open('w') as f:csv.writer(f,lineterminator='\n').writerows(values)
    print('attempts',len(status)-1,'parsed',sum(r[1]=='parsed' for r in status),'pairs',len(pairs)-1,'flags',sum(r[-1] for r in pairs[1:]))
if __name__=='__main__':
    if sys.argv[1]=='work':work()
    elif sys.argv[1]=='export':export()
    else:
        count,rows=summarize(Path(sys.argv[1]).read_bytes())
        print(count,len(rows),sum(i[-1] for i in rows))
        for i in rows:
            if i[-1]:print(i)
