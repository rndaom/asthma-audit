from documents import *
for e in ['2005-005974-64','2015-002985-22']:
  text=squash(fetch(e,'trial/'+e+'/results',b'Clinical Trials'))
  i=text.find('Primary:')
  print(e,text[i:i+700],attachments(e),flush=True)
  for url,_ in attachments(e):
    try:fetchdoc(e,url)
    except Exception as err:print(err)
