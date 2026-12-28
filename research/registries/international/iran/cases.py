import csv,re,html
from fetch import check,papers,cache,read

audit={
 '26964827': 'Abstract Results. Both admission counts assigned to control, p=.02 method uncertain. Cochrane extraction and sensitivity in findings.',
 '36332136': 'Abstract Methods and Results. 40 enrolled, respiratory function and inflammatory markers at eight weeks. Several primary measures not mentioned. Companion analyses unresolved.',
 '36929146': 'Abstract Methods and Results. N=72 matches, self-efficacy and adherence reported through three months. Third primary self-management unresolved.',
 '25091714': 'Abstract Results. Spirometry at 8 and 24 weeks matches two windows. No between-arm FEV1 difference at 8 weeks (p=.99), later p<.001. Oscillometry, vitamin D, 16-week measurements and attrition need full text.',
 '25349864': 'Abstract Results. Both peak flow and inhaler skills measured, p<.001 vs control. p=.556 for between-training comparison. Adverse outcome reporting unresolved.',
 '27790333': 'Tables 2 and 3. Eight-week episode count matches. Integer means and SDs conflict, five Fisher labels fit Pearson. See README.',
 '29557573': 'Abstract Methods and Results. Two-month metabolic outcomes null including HOMA-IR and HbA1C. 35 instead of target 28. Authors describe 2014 to 2015, before registration.',
 '29743896': 'Abstract Results. 79/90 completed, IL-4 and spirometry assessed. Check exact visit and instrument, registered asthma control measurement describes St George questionnaire.',
 '30795753': 'Methods and Figure 1 caption give conflicting masking. Probable companion PMID 30509713 covers the registered antibody and spirometry outcomes.',
 '34116330': 'Abstract Results. Eight-month wall thickness null, airway lumen and symptoms improved. TGF-beta outcome unresolved. Compare IRCT20091111002695N9 before pooling controls.',
 '36330147': 'Methods and Tables 2–5. PAB nonsignificant. FEV1/FVC adjusted p=.046 endpoint, .057 change. Mild placebo hsCRP subtraction inconsistent. See README.',
 '36762119': 'Abstract and Methods. Same identifier as PMID 36330147. Clinical symptoms and leukocytes were secondary registry domains. Count one cohort.',
 '37002624': 'Abstract Results. 75 subjects, wall thickness reported improved. TGF-beta outcome unresolved. Compare IRCT20091111002695N8 before pooling controls.',
 '39136011': 'Initial revision 146006 supports prospective 28-week exacerbation endpoint. Table 2 ITT interval crosses -0.20, PP inside margin. NCT05813470.',
 '40205376': 'Table 2. Three-month control non-significant. FEV1/FVC change incompatible with printed denominators. Treatment failure count varies by time. See README.'}
def run():
 with open('comparisons.csv','w') as f:
  out=csv.writer(f,lineterminator='\n')
  out.writerow(['IRCTID','PMID','registration_timing','target','primary','verdict','record','paper'])
  source=papers()
  prior={p['PMID'] for p in source}
  for r in read('pubmed.csv'):
   if r['PMID'] in audit and r['PMID'] not in prior:
    source.append({'identifier':r['IRCTID'],'PMID':r['PMID'],'URL':r['URL']})
  for p in source:
   n=p['identifier']
   if p['PMID'] not in audit:
    out.writerow([n,p['PMID'],'','','','Other indication or protocol only. Excluded from outcome comparison.','',p['URL']])
    continue
   url,s=check(n)
   t=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',s)))
   target=re.search('Target sample size: (\\d+)',t)[1]
   timing=t.split('Registration timing:')[-1].split('Last update')[0].strip()
   primary=' | '.join(re.findall('Description (.+?) Timepoint',t.split('Primary outcomes ')[-1].split('Secondary outcomes')[0]))
   assert primary and len(timing)<45
   out.writerow([n,p['PMID'],timing,target,primary,audit[p['PMID']],url,p['URL']])
 assert '2020-08-06' in (cache/'p043early').read_text()
 assert 'Rate of Asthma exacerbations over the 28 weeks' in (cache/'p043early').read_text()
 assert '2020-11-19' in (cache/'p043').read_text()
if __name__=='__main__': run()
