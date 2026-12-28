from audit import output,url
import csv
def rows(f):
  return list(csv.DictReader(open(f+'.csv')))
native={r['ACTRN']:r for r in rows('inventory')}
context={r['ACTRN']:r for r in rows('context')}
who={r['id']:r for r in rows('../who/inventory') if r['id'].startswith('ACTRN')}
out=output('who-links','ACTRN scope WHO_scope native_status WHO_status WHO_refreshed screen registry WHO')
for n in sorted(native.keys()|who.keys()):
  r=native.get(n,context.get(n,{}))
  w=who.get(n,{})
  status=r.get('status')
  if not w:screen='native only in these queries'
  elif not r:screen='WHO only in these queries'
  elif n in context:screen='context only'
  elif status=='Withdrawn' and not w['status']:screen='withdrawal, WHO status empty'
  elif (status=='Recruiting')!=(w['status']=='Recruiting'):screen='recruitment status differs'
  else:screen='compatible broad recruitment flag'
  out.writerow([n,r.get('scope',r.get('match_fields')),w.get('scope'),status,w.get('status'),w.get('refreshed'),screen,url(n),w.get('WHO')])
