"""Fill the numerical signature results missing from an earlier retrieval."""
from collections import Counter
import fcntl
from hashlib import sha256
import json
from pathlib import Path

import collect


def main():
    path=collect.CACHE/'direct-patterns.jsonl'
    local={f.name.split('.')[0]:f for f in Path(__file__).parent.glob('review-*/scratch/**/PMC*.1.xml')}
    with path.open('a+') as out:
        fcntl.flock(out,fcntl.LOCK_EX|fcntl.LOCK_NB)
        out.seek(0)
        past=[json.loads(line) for line in out]
        seen=0
        counts=Counter()
        pace=collect.Pace(1.25)
        for original in collect.records(collect.CACHE/'direct.jsonl'):
            if original['status'] not in ('parsed','case_report_skipped') or 'patterns' in original:
                continue
            k=original['pmcid']
            if seen<len(past):
                if (past[seen]['pmcid'],past[seen]['source_hash'])!=(k,original['sha256']):
                    raise ValueError('Existing results are out of order')
                seen+=1
                continue
            if (collect.ROOT/'.local/stop').exists():
                break
            row={'pmcid':k,'source_hash':original['sha256'],'version':original['version']}
            if k in local and sha256(local[k].read_bytes()).hexdigest()==original['sha256']:
                result=collect.analyze(k,local[k].read_bytes())
                result.update(sha256=original['sha256'],date=original['date'],attempts=['cached_match'])
            else:
                result=collect.fetch((k,original['part'],original['version']),pace)
                if result is None:
                    break
            row.update(date=result['date'],attempts=result['attempts'],sha256=result.get('sha256',''))
            if not row['sha256']:
                row['status']=result['status']
            elif row['sha256']!=row['source_hash']:
                row['status']='version_content_changed'
            else:
                for key in ('checks','flags','pairs','status','mentions','tables'):
                    if original.get(key)!=result.get(key):
                        raise ValueError(f'Different {key} for {k}')
                row.update(status='matched',patterns=result['patterns'],article_type=result.get('article_type',''))
            out.write(json.dumps(row,separators=(',',':'))+'\n')
            out.flush()
            counts[row['status']]+=1
            seen+=1
            if seen%500==0:
                print(seen,dict(counts),flush=True)
            if sum(counts.values())-counts['matched']>=10:
                raise RuntimeError('Inspect access or version changes')
        if seen<len(past):
            raise ValueError('Source missing from current inventory')
        print(seen,dict(counts),flush=True)


if __name__=='__main__':
    main()
