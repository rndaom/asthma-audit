"""Compare posted trial summaries to manually transcribed aggregate reports."""
import csv
import json
from pathlib import Path
from math import ceil, sqrt
import time
from urllib.request import urlopen

base = Path(__file__).resolve().parent
cache = base / 'scratch'
cache.mkdir(exist_ok=True)

# PMID, analyzed N, safety counts and HR (95% CI), exacerbation counts and HR (95% CI).
# Order is combination, then corticosteroid alone. See README for locators.
papers = {
    'NCT01475721': (26949137, 11679, (34,33), '1.03 0.64 1.66', (480,597), '0.79 0.70 0.89'),
    'NCT01462344': (27579634, 6208, (27,21), '1.28 0.73 2.27', (265,309), '0.86 0.73 1.01'),
    'NCT01444430': (27579635, 11693, (43,40), '1.07 0.70 1.65', (539,633), '0.84 0.74 0.94'),
    'NCT01471340': (30537475, 11729, (39,32), '1.22 0.76 1.94', (708,779), '0.89 0.80 0.98'),
    'NCT01845025': (None, 820, (3,3), '', None, ''),
}
# Busse Table 2, combination first. Children excluded.
pooled = {
    'NCT01444430': ((5846,5847), (43,40), (539,636)),
    'NCT01475721': ((5874,5876), (34,33), (497,624)),
    'NCT01471340': ((5872,5872), (39,32), (688,779)),
    'NCT01845025': ((412,411), (3,3), (44,61)),
}
for i, expected in enumerate([(18004,18006),(119,108),(1768,2100)]):
    assert tuple(map(sum, zip(*(v[i] for v in pooled.values())))) == expected
eu = 'https://www.clinicaltrialsregister.eu/ctr-search/trial/2012-004854-27/results'
notes = {
    'NCT01475721': 'Overall counts agree. Registry HRs are subgroup-specific. FDA overall HR 0.787.',
    'NCT01462344': 'Counts and HR agree. Registry text mentions subgroup despite full denominators.',
    'NCT01444430': 'Counts agree with article. HR compatible at displayed precision.',
    'NCT01471340': 'Counts and HR agree with individual paper. Pooled combination count 20 lower.',
    'NCT01845025': 'EU means agree. Full-arm interpretation conflicts with pooled incidence if same endpoint.',
}
rows = []
for nct, (pmid, n, saf, shr, ex, ehr) in papers.items():
    url = 'https://clinicaltrials.gov/api/v2/studies/' + nct
    file = cache / (nct + '.json')
    if not file.exists():
        time.sleep(1.5)
        with urlopen(url, timeout=45) as response:
            file.write_bytes(response.read())
    study = json.loads(file.read_bytes())
    prot = study['protocolSection']
    assert prot['identificationModule']['nctId'] == nct
    for i, outcome in enumerate(study['resultsSection']['outcomeMeasuresModule']['outcomeMeasures'][:2],1):
        den = outcome['denoms'][0]['counts']
        obs = outcome['classes'][0]['categories'][0]['measurements']
        assert [x['groupId'] for x in den] == [x['groupId'] for x in obs] == ['OG000','OG001']
        ns = tuple(int(x['value']) for x in den)
        assert sum(ns) == n
        counts, hr = (saf,shr) if i == 1 else (ex,ehr)
        if counts:
            assert counts == tuple(int(x['value']) for x in obs)
        analysis = outcome.get('analyses', [])
        reg_hr = ''
        if analysis and len(analysis) <= 2:
            a = analysis[0]
            assert 'Hazard Ratio' in a['paramType']
            reg_hr = ' '.join(a[k] for k in ('paramValue','ciLowerLimit','ciUpperLimit'))
            assert all(abs(float(x)-float(y)) <= 0.005001 for x,y in zip(reg_hr.split(),hr.split()))
        for j, item in enumerate(obs):
            pool = pooled.get(nct)
            is_mean = outcome['paramType'] == 'MEAN'
            bound = ''
            if is_mean:
                lo = float(item['value']) - .05
                hi = float(item['spread']) + .005
                bound = ceil(ns[j]*lo**2/(lo**2+hi**2))
                # Illustrative frequencies for 1, 2 and 3 events among those affected.
                freq = [(36,4,4),(52,6,3)][j]
                k = sum(freq)
                assert pool[i][j] == k
                mean = sum(c*t for t,c in enumerate(freq,1))/k
                sd = sqrt(sum(c*(t-mean)**2 for t,c in enumerate(freq,1))/(k-1))
                assert f'{mean:.1f}' == item['value'] and f'{sd:.2f}' == item['spread']
                print(nct,ns[j],bound,freq,mean,sd)
            rows.append(dict(nct=nct, registry=url, registry_updated=prot['statusModule']['lastUpdatePostDateStruct']['date'],
                enrollment=prot['designModule']['enrollmentInfo']['count'], outcome_number=i, role=outcome['type'],
                outcome=outcome['title'], timeframe=outcome['timeFrame'], arm=outcome['groups'][j]['title'],
                n=ns[j], measure=outcome['paramType'], value=item['value'], sd=item.get('spread',''),
                min_affected_if_full_arm=bound, registry_overall_hr_low_high=reg_hr,
                comparator=f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/' if pmid else eu,
                comparator_total_n=n, comparator_count=counts[j] if counts else '',
                comparator_mean=['1.3','1.2'][j] if is_mean else '', comparator_hr_low_high=hr,
                busse_table2='https://doi.org/10.1056/NEJMoa1716868' if pool else '',
                pooled_arm_n=pool[0][j] if pool else '', pooled_affected=pool[i][j] if pool else '',
                disposition=('Safety counts agree' if i==1 else notes[nct])))
with (base/'outcomes.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
