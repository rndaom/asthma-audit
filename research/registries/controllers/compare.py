"""Rebuild selected CT.gov contrasts from the parent condition exports."""
import csv
import json
import re
from pathlib import Path

# Trial, NCT suffix, result and analysis (one-based), PMID or synopsis, published summary, disposition
rows = [
  ('SYGMA 1','02149199',1,1,'29768149','34.4 vs 31.1%, OR 1.14 [1.00,1.30] p=.046','match'),
  ('SYGMA 1','02149199',1,2,'29768149','34.4 vs 44.4%, OR .64 [.57,.73]','match'),
  ('SYGMA 1','02149199',19,1,'29768149','RR .36 [.27,.49]','match'),
  ('SYGMA 1','02149199',19,2,'29768149','RR .83 [.59,1.16]','match'),
  ('SYGMA 2','02224157',1,1,'29768147','0.11 vs 0.12, RR .97 upper bound 1.16','match'),
  ('SYGMA 2','02224157',2,1,'29768147','HR .96 [.78,1.17]','rounding'),
  ('PREPARE','02995733',1,1,'35213105','0.69 vs 0.82, HR .85 [.72,.999] p=.048','match after site exclusion'),
  ('MANDALA','03769090',1,1,'35569035','ITT HR .74 [.62,.89] p=.001, on-treatment .73 [.61,.88]','Fig 2B on-treatment matches'),
  ('MANDALA','03769090',1,2,'35569035','ITT HR .84 [.71,1.00] p=.052, on-treatment .83 [.70,.99]','Fig 2B on-treatment rounding, threshold depends on analysis'),
  ('MANDALA','03769090',2,1,'35569035','on-treatment RR .76 [.62,.93]','Table 2 match'),
  ('MANDALA','03769090',2,2,'35569035','on-treatment RR .80 [.66,.98]','Table 2 match'),
  ('DENALI','03847896',1,3,'37003355','80.7 mL [28.4,132.9] p=.003','match'),
  ('DENALI','03847896',2,3,'37003355','132.8 mL [63.6,201.9] p<.001','match'),
  ('DENALI','03847896',2,5,'37003355','120.8 mL [51.5,190.1] p<.001','match'),
  ('TYREE','04234464',1,1,'34699967','5.45 vs 18.97%, -13.51 [-16.94,-10.09] p<.001','opposite sign, consistent reversed contrast'),
  ('CARE4ALL','05440097',1,1,'41689572','12.8%, OR 1.761 [1.497,2.072] p<.0001','change rounds, interval scales differ'),
  ('BATURA','05505734',1,1,'40388330','5.1 vs 9.1%, HR .53 [.39,.73] p<.001','rounding'),
  ('BATURA','05505734',2,1,'40388330','5.3 vs 9.4%, HR .54 [.40,.73] p<.001','rounding'),
  ('BATURA','05505734',5,1,'40388330','0.15 vs 0.32, RR .47 [.34,.64]','match'),
  ('ALTA','05555290',1,1,'D6930C00017','Part 1 lower bound above -150 mL','synopsis p12 margin met'),
  ('ALTA','05555290',3,1,'D6930C00017','Part 2 lower bound above -150 mL','synopsis p12 margin met'),
  ('BREATH','06245551',1,1,'AZ-RU-00004','6.95 vs 24.46%, -17.52 [-19.78,-15.25] p<.001','synopsis p7 match')
]
source = {
  'D6930C00017':'https://www.astrazenecaclinicaltrials.com/study/D6930C00017/',
  'AZ-RU-00004':'https://www.astrazenecaclinicaltrials.com/study/AZ-RU-00004/'
}
wanted = {'NCT'+r[1] for r in rows}
studies = {}
screen = []
acronyms = re.compile(r'\b(SYGMA\d?|NOVEL[ -]?START|PRACTICAL|MANDALA|BATURA|DENALI|PREPARE|CARE|TYREE|NCT02149199|NCT02224157)\b',re.I)
titles = re.compile(r'\b(BATURA|NOVEL START|PRACTICAL|albuterol.budesonide|budesonide.albuterol)\b',re.I)
for path in sorted(Path('../scratch').glob('condition[0-9]*')):
  for study in json.loads(path.read_bytes())['studies']:
    nct = study['protocolSection']['identificationModule']['nctId']
    ident = study['protocolSection']['identificationModule']
    if acronyms.search(ident.get('acronym','')+' '+nct) or titles.search(str(ident)):
      status = 'checked' if nct in wanted else ('unresolved observational' if nct=='NCT07787117' else 'unrelated term or acronym')
      screen.append([nct,ident['briefTitle'],study['hasResults'],status,'https://clinicaltrials.gov/study/'+nct])
    if nct in wanted:
      studies[nct] = study
assert studies.keys() == wanted
with open('screen.csv','w',newline='') as output:
  w = csv.writer(output)
  w.writerow(['nct','title','posted','disposition','url'])
  w.writerows(sorted(screen))
with open('comparisons.csv','w',newline='') as out:
  w = csv.writer(out)
  w.writerow('trial nct registry outcome analysis type title groups values statistic estimate low95 high95 p pmid_or_study source reported disposition'.split())
  for name,suffix,i,j,pub,summary,decision in rows:
    nct = 'NCT'+suffix
    o = studies[nct]['resultsSection']['outcomeMeasuresModule']['outcomeMeasures'][i-1]
    a = o['analyses'][j-1]
    groups = {g['id']:g['title'] for g in o['groups']}
    values = [m['value'] for c in o['classes'] for k in c['categories'] for m in k['measurements'] if m['groupId'] in a['groupIds']]
    w.writerow([name,nct,'https://clinicaltrials.gov/study/'+nct+'?tab=results',i,j,o['type'],o['title'],
                ' | '.join(groups[g] for g in a['groupIds']),' | '.join(values),
                *(a.get(k,'') for k in ('paramType','paramValue','ciLowerLimit','ciUpperLimit','pValue')),
                pub,source.get(pub,'https://pubmed.ncbi.nlm.nih.gov/'+pub+'/'),summary,decision])
print('MANDALA unadjusted risk ratios', (207/1013)/(266/1014), (241/1054)/(276/1056))
print('BATURA percentages', [round(100*x/n,1) for x,n in [(62,1209),(110,1212),(64,1209),(114,1212)]])
print('CARE4ALL crude change in points',100*(723/1314-571/1362))
print('ANZ published rate ratios from rounded rates', .195/.400, .119/.172, .23/.41)
