from fetch import *
from reports import results, document
from collections import defaultdict,Counter
import re,csv
import unicodedata
def norm(x):
  return ''.join(c for c in unicodedata.normalize('NFKD',x.lower().replace('randomised','randomized').replace('multicentre','multicenter').replace('placebo controlled','placebo-controlled')) if c.isalnum())

def us():
  for name in ['condition'+str(i) for i in range(6)]+['supplement0']:
    for s in json.load(open('../../scratch/'+name))['studies']:
      yield s['protocolSection']['identificationModule']['nctId'],s

def matches(records):
  refs=defaultdict(set)
  for n,s in records.items():
    m=s['protocolSection']['identificationModule']
    for k in ['briefTitle','officialTitle','acronym']:
      if m.get(k):refs[norm(m[k])].add(n)
    for v in [m.get('orgStudyIdInfo',{'id':''})]+m.get('secondaryIdInfos',[]):
      refs[norm(v['id'])].add(n)
      if re.fullmatch(r'20\d\d-5\d{5}-\d\d(?:-\d\d)?',v['id']): refs[norm(v['id'][:14])].add(n)
  return refs
