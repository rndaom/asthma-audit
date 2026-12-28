from documents import *
for e in ['2013-004630-14','2005-001932-61','2007-006227-12','2007-001187-78']:
  v=squash(fetch(e,'trial/'+e+'/results',b'Clinical Trials'))
  i=v.find('Primary:')
  print(e,v[i:i+360],attachments(e),flush=True)
  for url,_ in attachments(e):
    try:fetchdoc(e,url)
    except Exception as err:print(err)
