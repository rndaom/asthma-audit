from inventory import publications,content
from outcomes import writer
import csv,re,collections

def read(name):
  return list(csv.DictReader(open(name+'.csv')))

def run():
  links=collections.defaultdict(set)
  for r in read('links'):
    if r['abstract']=='yes' and r['disposition']!='background only':
      links[r['paper']].add(r['NCT'])
  trials=collections.defaultdict(list)
  for a in read('analyses')+read('additional-analyses'):
    if a['sides']!='TWO_SIDED' or a['CI_percent']!='95':continue
    try:v,l,h=map(float,(a['estimate'],a['low'],a['high']))
    except ValueError:continue
    if l<v<h:trials[a['NCT']].append((v,l,h,a))
  out=writer('interval-links','NCT PMID outcome analysis type registry_estimate low high p paper_estimate paper_low paper_high paper_p scale p_review URL')
  num=r'[+−-]?(?:[0-9]+(?:[.][0-9]+)?|[.][0-9]+)'
  pattern=re.compile(r'('+num+r')\s*%?\s*[,;:(\[]?\s*95\s*%\s*(?:CI|confidence interval)\s*[:,(\[]?\s*('+num+r')\s*(?:to|[-–—,;])\s*('+num+r')\s*%?\s*[)\]]?\s*[,;.]?\s*(?:p\s*([<>=]\s*'+num+r'))?',re.I)
  for pmid,p in publications():
    if pmid not in links:continue
    ab=content(p,'AbstractText').replace('−','-').replace('·','.')
    for match in pattern.finditer(ab):
      tokens=match.groups()[:3]
      vals=list(map(float,tokens))
      if not vals[1]<vals[0]<vals[2]:continue
      tol=[.5001*10**(-len(x.partition('.')[2])) for x in tokens]
      for n in sorted(links[pmid]):
        for v,l,h,a in trials[n]:
          for scale in [1,1000,.001,100,.01]:
            if not all(abs(x*scale-y)<=z for x,y,z in zip((v,l,h),vals,tol)):continue
            if scale!=1 and not any(w in a['parameter'].lower() for w in ['diff','change']):continue
            paper=match.group(4) or ''
            status='unpaired'
            if paper and a['p']:
              try:
                p1=float(paper.lstrip('=<> '))
                p2=float(a['p'].lstrip('=<> '))
                status='threshold differs' if (p1<.05)!=(p2<.05) else 'same side'
                if any(k in (paper+a['p']) for k in '<>') and .05 in (p1,p2): status='check inequality'
              except ValueError:pass
            out.writerow([n,pmid,a['outcome'],a['analysis'],a['type'],v,l,h,a['p'],*tokens,paper,scale,status,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
            break
if __name__=='__main__':run()
