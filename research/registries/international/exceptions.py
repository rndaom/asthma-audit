import csv
issues={
'18803532':'ACTRN012605000305628',
'20477733':'ACTRN012605000718640',
'22854412':'ACTRN012606000286549',
'24004637':'2004-003892-35',
'24553973':'REF/2012/09/004035',
'26414124':'UMIN000003254',
'26493456':'UMIN000016724',
'27809421':'2011-001093-26',
'27880056':'UMIN000013994|UMIN000016741',
'30337921':'R000019325',
'30426824':'UMIN000013994|UMIN000013998|UMIN000016741',
'31134337':'DRKS00011550',
'31482693':'ACTRN126150000985583',
'32557974':'UMIN000022390',
'33328851':'Chi-CTR-15007442',
'33776882':'Chi-CTR-15007442',
'34329624':'ISRCTN86534580',
'38006971':'UMIN000003254',
'38489532':'ISRCTN70022881',
'39296585':'ISRCTN11676160',
'39379505':'DRKS00010574',
'40317054':'TCTR20230529001',
'40937391':'CTRI/2022/02/040681',
'41113250':'jRCTs04122000',
'41625872':'CTRI/2023/12/060605'}
def read(f):return csv.DictReader(open(f+'.csv'))
keys=set(x['identifier'] for x in read('registry-index'))
with open('identifier-review.csv','w') as out:
  w=csv.writer(out,lineterminator='\n')
  w.writerow('PMID candidate_codes matched_index_codes disposition URL'.split())
  for r in read('reverse-papers'):
    if r['identifier']!='unparsed':continue
    pid=r['PMID']
    code=issues.get(pid,'')
    matches='|'.join(k for k in code.split('|') if k.upper() in keys)
    status='no complete code found in fields checked'
    if code:status='spacing, punctuation or length variant'
    if pid=='42698296':status='registration pending in abstract'
    if pid=='41113250':status='truncated, see Japan report'
    if pid=='24553973':status='reference only'
    if pid=='30337921':status='alternate UMIN reference format'
    w.writerow([pid,code,matches,status,r['URL']])
