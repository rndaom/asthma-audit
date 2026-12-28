"""Screen locally saved Europe PMC pages. Numerical flags require source review."""
from pathlib import Path
from collections import Counter
import csv,gzip,json,os,re,sys
from decimal import Decimal as D
from inventory import text

label=r'(?:(?:adjusted |pooled |crude )?(?:odds ratio|hazard ratio|risk ratio|relative risk|incidence rate ratio|prevalence ratio)|[auc]?(?:OR|RR|HR|IRR|PR))'
num=r'(?:\d{1,5}(?:\.\d+)?|\.\d+)'
pattern=re.compile(r'\b('+label+r')\b[\s,:=()\[\]]*(?:of |was |is )?('+num+r')[\s,;(\[]+95\s*%\s*(?:CI\b|confidence interval(?:\s*\[CI\])?)[\s:=,(\[]*('+num+r')\s*(?:[-–—−,;]|to)\s*((?:\d{1,3}(?:[ ,]\d{3})+(?:\.\d+)?)|'+num+r')(?!\d|\.\d|%|[ ,]\d{3})',re.I)
def interval(v):
    x=D(v)
    half=D(5).scaleb(x.as_tuple().exponent-1)
    return x-half,x+half
def screen(s):
    for l,m,lo,hi in pattern.findall(s):
        if l=='or':continue
        hi=hi.replace(' ','').replace(',','')
        a,b=interval(m)
        c,d=interval(lo)
        e,f=interval(hi)
        flag='in_range_or_rounding'
        if c>f:flag='reversed'
        elif b<c:flag='below'
        elif a>f:flag='above'
        yield l,m,lo,hi,flag
def classify(r):
    body=text(r.get('abstractText'))
    title=text(r.get('title'))
    tag='title' if 'asthma' in title.lower() else ('abstract' if 'asthma' in body.lower() else 'other')
    typ=' '.join(r.get('pubTypeList',{}).get('pubType',[])) or r.get('pubType','')
    notice=bool(re.search(r'retract|corrigend|errat(?:um|a)\b|expressions? of concern|withdrawn|correct(?:ed|ion)\b',typ+' '+title,re.I))
    return tag,notice,body
def write_csv(path,rows):
    p=path.with_suffix('.part')
    with p.open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerows(rows)
    p.replace(path)
def run(name):
    dataset=Path('.local')/name
    dest=Path('data')/name
    dest.mkdir(exist_ok=True)
    files=sorted(dataset.glob('*.json.meta'))
    counts=Counter()
    unique=set()
    repeated=[['source','id','repeat_page_zero_based']]
    for n in range(0,len(files),25):
        group=files[n:n+25]
        target=dest/f'index-{n:04}.csv'
        numbers=dest/f'ratios-{n:04}.csv'
        dupfile=dest/f'repeats-{n:04}.csv'
        if target.exists() and dupfile.exists() and len(group)==25 and sum(1 for line in target.open())+sum(1 for line in dupfile.open())==25002:
            repeated.extend(list(csv.reader(dupfile.open()))[1:])
            with target.open() as f:
                for r in csv.DictReader(f):
                    key=(r['source'],r['id'])
                    assert key not in unique,key
                    unique.add(key)
                    counts[r['match']]+=1
                    counts['notices']+=int(r['notice'])
                    counts['extracted']+=int(r.get('ratios',0))
                    counts['flags']+=int(r.get('flags',0))
            continue
        repeats=[repeated[0]]
        rows=[['source','id','doi','pmcid','year','match','notice','open_access','in_epmc','supplement']]
        stats=[['source','id','position','measure','estimate','lower','upper','check']]
        if name=='direct':rows[0].extend(['abstract','ratios','flags'])
        for i,meta in enumerate(group,n):
            assert i==int(meta.name.split('.')[0])
            with gzip.open(meta.with_suffix('.gz')) as f:items=json.load(f)
            assert len(items)==json.loads(meta.read_text())['n']
            for r in items:
                k=r['source'],r['id']
                if k in unique:
                    repeats.append([*k,i])
                    continue
                unique.add(k)
                tag,notice,body=classify(r)
                counts[tag]+=1
                counts['notices']+=int(notice)
                row=[*k,r.get('doi','').lower(),r.get('pmcid',''),r.get('pubYear',''),tag,int(notice),r.get('isOpenAccess',''),r.get('inEPMC',''),r.get('hasSuppl','')]
                if name=='direct':
                    matches=list(screen(body))
                    flags=sum(m[-1]!='in_range_or_rounding' for m in matches)
                    for j,m in enumerate(matches,1):stats.append([*k,j,*m])
                    row.extend([int(bool(body)),len(matches),flags])
                    counts['flags']+=flags
                    counts['extracted']+=len(matches)
                rows.append(row)
        if name=='direct':write_csv(numbers,stats)
        repeated.extend(repeats[1:])
        write_csv(dupfile,repeats)
        write_csv(target,rows)
    if files:
        first=json.loads(files[0].read_text())
        final=json.loads(files[-1].read_text())
        done=(dataset/'complete').exists() and int((dataset/'complete').read_text())==len(files)-1
        summary=dict(repeated_rows=len(repeated)-1,query=first['query'],first_total=first['total'],last_total=final['total'],latest_page_utc=final['observed'],unique_records=len(unique),cursor_exhausted=done,counts=dict(counts))
        print(name,summary,flush=True)
        if done and len(unique)!=first['total']: print('WARNING: reconcile drifting index',flush=True)
        p=dest/'summary.part'
        p.write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
        p.replace(dest/'summary.json')
if __name__=='__main__':
    for arg in sys.argv[1:]:
        assert arg in ('broad','direct')
        run(arg)
