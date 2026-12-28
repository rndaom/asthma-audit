from math import comb,log,exp,erfc,sqrt
from csv import DictReader
from outcomes import writer

def approx(v,l,h):
  z=3.92*v/(h-l)
  return round(erfc(abs(z)/sqrt(2)),5)

# Recreate the directional Fisher calculation from uniquely rounded counts.
print(2*sum(comb(314,k)*comb(191,252-k) for k in range(156,253))/comb(505,252))
print(98/53,[exp(log(98/53)+x*1.96*sqrt(1/53-1/98)) for x in (-1,1)],erfc(sqrt((100*90**2/(2*98*55*45))/2)))
notes={
'NCT03622112':'Scale. FeNO description specifies log scale, displayed effects consistent with ratios centered on 1.',
'NCT01136655':'Scale. Statistical comment specifies log transform. Interval spans 1 and ratio interpretation agrees.',
'NCT01462344':'Noninferiority margin 2.675 above upper bound. One-sided p per nonInferiorityComment.',
'NCT01475721':'Noninferiority margin 2 above upper bound. One-sided p per nonInferiorityComment.',
'NCT02555683':'Adjusted p per closed testing comment. Unadjusted interval cannot adjudicate it.',
'NCT02563067':'Closed testing per statisticalComment. See PMID 32979986 abstract Interpretation.',
'NCT01092143':'Directional p per pValueComment. One-sided alpha 0.025. Large p values oppose tested direction.',
'NCT01172821':'Double directional Fisher tail reproduced. Outside conventional p range, no reversal.',
'NCT02230189':'Invalid negative p duplicates estimate. Correct value unresolved.',
'NCT01455545':'Risk ratio of bad control by reflux reproduces estimate and CI. Denominator conflict remains.',
'NCT01430403':'Likely upper-limit transcription. Log SE 0.68 reproduces lower and p, implies upper near 2.73.',
'NCT02253433':'Unresolved contrast. Interval gives p near 0.62. PCORI reports interaction or reduction p 0.045.',
'NCT00599872':'Unresolved symptom score. Interval crosses zero, p reported below 0.05. Check threshold entry.',
'NCT00069823':'Paper Table 3 ASUI upper 0.05 differs from registry -0.02. Both point and p agree.',
'NCT03257995':'Potential missing minus sign on upper limit. Symmetry yields -0.11 and approximate p 0.008.',
'NCT00113880':'Mastitis, outside asthma endpoints. Exploratory Cox HR interval conflicts with p. Unresolved.',
'NCT04957979':'Blood pressure, outside asthma endpoints. Binomial comment specifies null 1 despite difference label.'}
out=writer('statistical-review','NCT outcome analysis parameter estimate low high p benchmark_p interpretation URL')
for prefix in ('','additional-'):
  for r in DictReader(open(prefix+'analyses.csv')):
    if r['screen'] not in ['p range','p vs CI']:continue
    n=r['NCT']
    pred=''
    if r['low']:
      t=list(map(float,[r['estimate'],r['low'],r['high']]))
      if 'ratio' in r['parameter'].lower() or n in ['NCT03622112','NCT01136655','NCT04957979']:t=list(map(log,t))
      pred=approx(*t)
    out.writerow([r[k] for k in 'NCT outcome analysis parameter estimate low high p'.split()]+[pred,notes[n],'https://clinicaltrials.gov/study/'+n+'?tab=results'])
