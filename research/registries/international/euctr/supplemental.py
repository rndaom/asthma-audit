from screen import *
from fetch import fetch
for e,c in [('2009-010914-31','ES'),('2019-004085-17','GB'),('2013-003145-42','ES'),('2005-001242-17','HU')]:
  try:
    s=squash(fetch(e+c,'trial/'+e+'/'+c,b'EudraCT'))
    for q in ['E.5.1','F.4.1']:
      i=s.find(q)
      print(e,c,s[i:i+365],flush=True)
  except Exception as err: print(err)
