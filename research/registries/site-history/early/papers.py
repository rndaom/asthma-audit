from docs import *
for n,d,pii in [('lanier','jacionline','S0091-6749(09)01409-2'),('mont','annallergy','S1081-1206(11)00059-7'),('rw','annallergy','S1081-1206(13)00208-1')]:
 for end in ['fulltext','pdf']:
  u=f'https://www.{d}.org/article/{pii}/{end}'
  try:
   if end=='pdf':pdf(n+'pub',u)
   else: (cache/(n+'pub.txt')).write_text(plain(fetch(n+'pubhtml',u).read_text()))
  except Exception as e:print(u,e)
