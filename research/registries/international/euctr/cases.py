from documents import *
for e,c in [('2004-004905-11','DE'),('2004-004905-11','ES'),('2004-000679-32','FI'),('2004-001107-36','BE'),('2005-005531-99','GB'),('2005-005557-22','GB'),('2015-004867-35','3rd'),('2015-004883-12','3rd')]:
  s=squash(fetch(e+c,'trial/'+e+'/'+c,b'EudraCT'))
  i=s.find('E.5.1')
  print(e,c,s[i:i+200],flush=True)
  if e.startswith('2005') or e.startswith('2015'):
    v=squash(fetch(e,'trial/'+e+'/results',b'Clinical Trials'))
    j=v.find('Primary:')
    print(e,v[j:j+420],attachments(e),flush=True)

    if e.startswith('2005'):
      for u,_ in attachments(e):fetchdoc(e,u)
