"""Keep all posted primary outcome measurements and separately reported tests."""
from documents import base, cohort
import csv
import json

def fields(d, keys):
  return [d.get(k, '') for k in keys.split()]

def main():
  with open('primary.csv', 'w', newline='') as fm, open('tests.csv', 'w', newline='') as ft:
    measurements = csv.writer(fm)
    tests = csv.writer(ft)
    fixed = 'NCT result_index title timeframe'
    measurements.writerow((fixed+' group_id arm denominator units_denominator other_denominator other_units class category parameter units value dispersion spread lower upper source').split())
    tests.writerow((fixed+' analysis_index group_ids groups method test parameter estimate CI_pct sides lower upper p_value comments source').split())
    for n in sorted(cohort()):
      study = json.loads((base/f'{n}.json').read_bytes())
      source = f'https://clinicaltrials.gov/study/{n}?tab=results'
      outcomes = study['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
      primary = [k for k,x in enumerate(outcomes,1) if x['type']=='PRIMARY']
      assert primary
      for k in primary:
        x = outcomes[k-1]
        key = [n, k, x['title'], x['timeFrame']]
        groups = {g['id']:g['title'] for g in x['groups']}
        denominator = {g['groupId']:[g['value'], x['denoms'][0]['units'], '', ''] for g in x['denoms'][0]['counts']}
        if len(x['denoms'])>1:
          assert len(x['denoms'])==2
          d=x['denoms'][1]
          for g in d['counts']:
            denominator[g['groupId']][2:]=[g['value'], d['units']]
        observed = set()
        for series in x['classes']:
          for cat in series['categories']:
            for m in cat['measurements']:
              g = m['groupId']
              observed.add(g)
              measurements.writerow(key+[g,groups[g],*denominator[g],series.get('title',''),cat.get('title',''),x['paramType'],x['unitOfMeasure'],m['value'],x.get('dispersionType','')]+fields(m,'spread lowerLimit upperLimit')+[source])
        for g in sorted(set(denominator)-observed):
          assert denominator[g][0]=='0'
          measurements.writerow(key+[g,groups[g],*denominator[g],'','No result for this arm',x['paramType'],x['unitOfMeasure'],'','','','','',source])
        for i,t in enumerate(x.get('analyses',[]),1):
          names = ' | '.join(groups[g] for g in t['groupIds'])
          tests.writerow(key+[i,' | '.join(t['groupIds']),names]+fields(t,'statisticalMethod nonInferiorityType paramType paramValue ciPctValue ciNumSides ciLowerLimit ciUpperLimit pValue pValueComment')+[source])

if __name__=='__main__':
  main()
