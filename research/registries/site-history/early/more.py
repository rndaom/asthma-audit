from docs import *
for n,u in [('fda','https://www.fda.gov/media/78283/download'),('ema','https://www.ema.europa.eu/en/documents/variation-report/xolair-h-c-606-ii-0018-epar-assessment-report-variation_en.pdf'),('rag','https://www.fda.gov/media/147810/download'),('az','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5942163/fullTextXML'),('lanier','https://doi.org/10.1016/j.jaci.2009.09.021'),('mont','https://doi.org/10.1016/j.anai.2011.01.017'),('rw','https://doi.org/10.1016/j.anai.2013.03.013')]:
 try:
  if n in ['fda','ema','rag']:pdf(n,u)
  else: (cache/(n+'.txt')).write_text(plain(fetch(n,u).read_text()))
 except Exception as e:print(n,e)
