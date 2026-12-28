from audit import *
import math
def words(txt):
  return set(re.findall('[a-z0-9]+',txt.lower()))-set('and a by the from in to as with of or for on an trial study asthma patients treatment'.split())

def run():
  inv=collections.defaultdict(set)
  titles={}
  for file in glob.glob('../../scratch/condition[0-5]')+['../../scratch/supplement0']:
    for trial in json.load(open(file))['studies']:
      m=trial['protocolSection']['identificationModule']
      for key in ('briefTitle','officialTitle'):
        if m.get(key):
          k=m['nctId'],m[key]
          titles[k]=words(m[key])
          for t in titles[k]:inv[t].add(k)
  out=output('title-pairs','ACTRN NCT similarity AU_title US_title AU_URL US_URL disposition')
  for n,r in sorted(registry().items()):
    found={}
    for title in (r['title'],r['scientific']):
      w=words(title)
      if len(w)<5:continue
      for k in set().union(*(inv[t] for t in w)):
        nct,us=k
        inter=w&titles[k]
        if len(inter)<5:continue
        score=len(inter)/math.sqrt(len(w)*len(titles[k]))
        if score>=.72 and score>found.get(nct,(0,))[0]:found[nct]=score,title,us
    for nct,(score,title,us) in sorted(found.items()):
      decision={
        'NCT00346398':'explicit cross-reference',
        'NCT03667651':'explicit cross-reference',
        'NCT05064631':'explicit cross-reference',
        'NCT04585997':'strong counterpart, shared start and primary outcome',
        'NCT00640016':'probable counterpart, matched CAT-354 schedule and phenotype',
        'NCT06661252':'related follow-up per ANZCTR, separate',
        'NCT04873193':'related device, different study codes and locations',
        'NCT04520165':'different outcomes and locations',
        'NCT01101126':'generic disease wording only'
      }.get(nct,'different compound or sponsor')
      out.writerow([n,nct,round(score,3),title,us,url(n),'https://clinicaltrials.gov/study/'+nct,decision])
if __name__=='__main__':run()
