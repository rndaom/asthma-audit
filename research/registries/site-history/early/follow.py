from docs import *
for n,u in [('stat','https://www.accessdata.fda.gov/drugsatfda_docs/pediatric/103976s5149_Omalizumab_Statistical_PREA.pdf'),('montcsr','https://portal.dimdi.de/data/ctr/O-4032094-2-0-3D861C-20130626172132.pdf'),('ragcsr','https://www.alk.net/media/816/download')]:
 try:pdf(n,u)
 except Exception as e:print(n,e)
