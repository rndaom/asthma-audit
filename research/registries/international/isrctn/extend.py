from audit import *
from bridge import read

def run():
  seen={x['PMID'] for x in read('links.csv')}
  ids=sorted(r['ISRCTN'] for r in read('bridge.csv') if r['status'].startswith('WHO only'))
  extra=set()
  for i in range(0,len(ids),60):
    q=' OR '.join(ids[i:i+60])
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?'+p.urlencode({'term':q,'db':'pubmed','retmax':9999,'retmode':'json'})
    r=json.loads(get(url,'who'+str(i)))['esearchresult']
    assert len(r['idlist'])==int(r['count'])
    extra.update(r['idlist'])
  print('additional ids',len(ids),'PMIDs',len(extra),'new',len(extra-seen))
  out=writer('extra-links','PMID ISRCTN title evidence URL')
  for pmid,x in fetch(sorted(extra-seen),'epub'):
    title,ab,si=info(x)
    iss=numbers(title+' '+ab+' '+si)&set(ids)
    for key in sorted(iss or ['']):
      out.writerow([pmid,key,title or text(x,'BookTitle'),'candidate' if key else 'no extracted identifier','https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
if __name__=='__main__':run()
