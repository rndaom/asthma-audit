from screen import *
from fetch import fetch
def targets():
  i={r['NCT']:r for r in read('../../inventory')}
  return sorted([(int(i[r['nct']]['enrollment'] or 0),r['nct'],r['eudract']) for r in read('trials') if r['disposition']=='EU only lists results' and int(i[r['nct']]['enrollment'] or 0)>=700],reverse=True)
if __name__=='__main__':
  for size,n,e in targets():
    res=fetch(e,'trial/'+e+'/results',b'Clinical Trials')
    print(size,n,e,len(res),flush=True)
