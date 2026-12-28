from match import *
from urllib.parse import urlencode
import hashlib

def additional():
  rows=inventory()
  base_ct='https://clinicaltrials.gov/api/v2/studies'
  terms=[]
  for e,t in rows.items():
    terms.append('AREA[SecondaryId]"'+e[:14]+'"')
    if t.get('shortTitle'):terms.append('AREA[OrgStudyId]"'+t['shortTitle']+'"')
  for j in range(0,len(terms),30):
    q=' OR '.join(terms[j:j+30])
    url=base_ct+'?'+urlencode({'query.term':q,'pageSize':1000,'countTotal':'true','fields':'IdentificationModule,StatusModule,DesignModule,OutcomesModule,OutcomeMeasuresModule,ConditionsModule,HasResults'})
    d=get('query'+str(j),url)
    assert d['totalCount']==len(d['studies'])
    for s in d['studies']:yield s['protocolSection']['identificationModule']['nctId'],s

if __name__=='__main__':print(len(dict(additional())))
