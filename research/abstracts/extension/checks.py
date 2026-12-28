"""Apply the six abstract methods to another inventory without retaining article text."""
from collections import Counter
import importlib.util
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/'probabilities'))
sys.path.insert(0,str(BASE.parents[1]/'scripts'))
import screen as ratios


def load(name,rel):
    spec=importlib.util.spec_from_file_location(name,BASE/rel)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


counts=load('count_rules','counts/counts.py')
part=load('partition_rules','partitions/scan.py')
prob=load('probability_rules','probabilities/check.py')
signed=load('signed_rules','signed/screen.py')
sig=load('significance_rules','significance/check.py')
FAMILIES=('ratio','count','partition','probability','signed','significance')


def calculate(title,abstract):
    result=Counter()
    flags=[]
    if not abstract or not re.search(r'\d',abstract):
        return result,flags
    s=sig.clean(abstract)
    for index, (measure,m,a,b,state) in enumerate(ratios.screen(s),1):
        result['ratio']+=1
        if state!='in_range_or_rounding':
            flags.append(('ratio',index,state,measure,m,a,b))
    for pos,tag,n,d,p in counts.triples(counts.normalize(abstract)):
        result['count']+=1
        if counts.check(n,d,p)=='review':
            flags.append(('count',pos,tag,n,d,p))
    for idx,sentence in enumerate(part.sents.split(part.clean(abstract)),1):
        if re.search(r'\d{2}',sentence):
            for method,total,parts,cue in part.partitions(sentence):
                result['partition']+=1
                if sum(parts)!=total:
                    flags.append(('partition',idx,method,total,*parts))
    c=Counter()
    for m,check,*values in prob.inspect(prob.normalize(abstract),c):
        flags.append(('probability',m.start(),check,*values))
    result['probability']=sum(v for k,v in c.items() if k in ('r','p') or k.endswith('_ci') or k.startswith('checked_'))
    for label,pos,value,a,b,state in signed.extract(signed.clean(abstract)):
        result['signed']+=1
        if state!='compatible':
            flags.append(('signed',pos,state,label,value,a,b))
    if '95' in s and not sig.CONTEXT.search(s+' '+sig.clean(title)):
        for pos,label,value,a,b,op,p,state in sig.pairs(s):
            result['significance']+=1
            if state.endswith('_p'):
                flags.append(('significance',pos,state,label,value,a,b,op,p))
    return result,flags
