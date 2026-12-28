from math import erfc, sqrt, log, exp
from screen import cache, squash, writer

def p(z):
  return erfc(abs(z)/sqrt(2))

def run():
  if not (cache/'BE').exists():
    import urllib.request
    (cache/'BE').write_bytes(urllib.request.urlopen('https://pmc.ncbi.nlm.nih.gov/articles/PMC2780558/',timeout=30).read())
  paper=squash((cache/'BE').read_text())
  eu=squash((cache/'2004-001107-36').read_text())
  assert '0.2347' in eu and '0.0029' in eu and '0.5754' in eu
  assert 'p = 0.75' in paper and 'p = 0.09' in paper and '14 25' in paper
  out=writer('salto','comparison ratio log_SE normal_two_sided_p lower95 upper95')
  for name,r,se in [
    ('EU time to first from interval',.645,log(1.329/.313)/3.92),
    ('EU count from interval',.5754,log(.83/.40)/3.92),
    ('EU count using paper event totals ordinary Poisson',.5754,sqrt(1/14+1/25)),
    ('Paper crude affected participant ratio',(12/450)/(19/458),sqrt(1/12-1/450+1/19-1/458))]:
    out.writerow([name,*[round(x,6) for x in (r,se,p(log(r)/se),r*exp(-1.96*se),r*exp(1.96*se))]])
  q=(423-12)/(423-12+458)
  z=(31*q-12)/sqrt(31/4)
  print('Minimum arm share, maximum asymptotic score p',q,p(z))
  print('Dispersion implied by EU interval',(log(.83/.40)/3.92)**2/(1/14+1/25))

if __name__=='__main__':run()
