from priority import *
import gzip,xml.etree.ElementTree as ET
def load():
  d=collections.defaultdict(list)
  for r in read('../../links'):
    if r['disposition']!='background only':d[r['paper']].append(r['NCT'])
  for f in glob.glob('../../scratch/*.xml.gz'):
    for p in ET.fromstring(gzip.open(f).read()):
      k=p.findtext('./*/PMID')
      if k in d:
        for n in d[k]:yield n,k,' '.join(''.join(x.itertext()) for x in p.findall('.//AbstractText'))
if __name__=='__main__':
  keys=[x[1] for x in targets()]
  for n,k,ab in load():
    if n in keys:(cache/(n+'-'+k)).write_text(ab)
