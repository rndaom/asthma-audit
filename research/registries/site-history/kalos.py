"""Reconcile the published aggregate trial and pooled counts. Sources in KALOS-LOGOS.md."""
import csv
import json
from documents import base

arms=['BGF 14.4','BGF 28.8','BFF Aerosphere','Symbicort']
# FDA Table 13, in that order. Table 50 gives the model n. PMDA gives events.
trials=[
  ['KALOS','NCT04609878',[373,623,638,640],[29,29,32,35],[342,594,606,602],[342,594,606,602],[341,593,605,601],[201,306,310,346]],
  ['LOGOS','NCT04609904',[390,590,607,600],[5,4,3,4],[384,585,604,594],[383,585,602,590],[382,582,599,587],[235,321,357,352]],
]
# EMA Table 20 and PMDA Table 29
pooled=[726,1179,1208,1196]
events=[436,627,666,698]

def denominator(x):
  return [int(z['value']) for z in x['denoms'][0]['counts']]

def merge(index):
  return [sum(a) for a in zip(*(row[index] for row in trials))]

def adjusted(k,kn,l,ln,kw=2144,lw=2167):
  return 100*(kw*k/kn+lw*l/ln)/(kw+lw)

def main():
  with open('arms.csv','w',newline='') as f:
    out=csv.writer(f)
    out.writerow('trial NCT arm randomized GCP_removed residual_untreated safety repeat_removed efficacy FDA_AUC_model_n CT_AUC_week24_n PMDA_any_AE'.split())
    for name,n,r,g,s,e,m,a in trials:
      j=json.loads((base/f'{n}.json').read_bytes())
      x=j['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
      assert sum(r)==j['protocolSection']['designModule']['enrollmentInfo']['count']
      assert 'AUC0-3' in x[0]['title'] and 'Pooled' in x[1]['title']
      assert denominator(x[1])==merge(5)
      u=denominator(x[0])
      for i,arm in enumerate(arms):
        assert r[i]-g[i]>=s[i]>=e[i]>=m[i]>=u[i]
        out.writerow([name,n,arm,r[i],g[i],r[i]-g[i]-s[i],s[i],s[i]-e[i],e[i],m[i],u[i],a[i]])
  assert [sum(merge(i)) for i in (2,3,4,5,6,7)]==[4461,141,4311,4304,4290,2428]
  with open('safety.csv','w',newline='') as f:
    out=csv.writer(f)
    out.writerow('arm individual_N_sum individual_events_sum pooled_N pooled_events N_difference events_difference crude_pct_individual_sum crude_pct_pooled weighted_pct_from_individual_tables published_pct'.split())
    for i,arm in enumerate(arms):
      n=merge(4)[i]
      a=merge(7)[i]
      y=adjusted(trials[0][7][i],trials[0][4][i],trials[1][7][i],trials[1][4][i])
      pct=[60.0,53.2,55.2,58.4][i]
      assert round(y,1)==pct
      out.writerow([arm,n,a,pooled[i],events[i],n-pooled[i],a-events[i],round(100*a/n,5),round(100*events[i]/pooled[i],5),round(y,5),pct])
  # Illustrative one-event/two-record omissions from BFF in all feasible allocations.
  vals=[]
  for removed_k in range(3):
    removed_l=2-removed_k
    for ae_k in [0,1]:
      if ae_k<=removed_k and 1-ae_k<=removed_l:
        vals.append(adjusted(310-ae_k,606-removed_k,357-(1-ae_k),604-removed_l,2144-removed_k,2167-removed_l))
  assert all(round(x,1)==55.2 for x in vals)
  print('BFF weighted range with two hypothetical omissions',min(vals),max(vals))

if __name__=='__main__':
  main()
