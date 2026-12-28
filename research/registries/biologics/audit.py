"""Run from research/registries/biologics after ../fetch.py."""
import csv, json, re, urllib.request
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

cache = Path('scratch')
cache.mkdir(exist_ok=True)
date = '2026-12-28'
extra = set('05761028 07359846 06323213 07098403 07782996 07869043 07276724 07372287 07780643 06829784 07772921 06488755 06653322'.split())
mites = {'01433523','03654976'}
manual = {}
for line in Path('checks.csv').read_text().splitlines()[1:]:
    nid, name, pmid, category, result = next(csv.reader([line]))
    manual['NCT'+nid] = name,pmid,category,result
pmids = sorted({val[1] for val in manual.values() if val[1]})
query = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(pmids)
path = cache/'pubmed.xml'
if not path.exists():
    path.write_bytes(urllib.request.urlopen(query,timeout=60).read())
articles = {a.findtext('.//PMID'):a for a in ET.parse(path).findall('PubmedArticle')}
assert set(pmids)==set(articles)
rows = []
seen = set()
hits = 0
for file in sorted(Path('../scratch').glob('condition[0-9]*')):
    page = json.loads(file.read_bytes())
    if not seen: total=page['totalCount']
    for s in page['studies']:
        p=s['protocolSection']
        i=p['identificationModule']
        n=i['nctId']
        assert n not in seen
        seen.add(n)
        d=p['designModule']
        a=p.get('armsInterventionsModule',{}).get('interventions',[])
        primary = p.get('outcomesModule',{}).get('primaryOutcomes',[])
        if 'PHASE3' not in d.get('phases',[]) or not re.search('exacerbat|oral cort|OCS|oral gluco|prednis',' '.join(x['measure'] for x in primary),re.I):
            continue
        hits += 1
        if re.search('mab',str(a),re.I):
            sample='mab'
        elif n[3:] in extra:
            sample='code extension'
        elif n[3:] in mites:
            sample='mite comparator'
        else:
            continue
        status=p['statusModule']['overallStatus']
        if n in manual:
            name,pmid,category,result=manual[n]
        else:
            assert status in ['RECRUITING','NOT_YET_RECRUITING','ACTIVE_NOT_RECRUITING','ENROLLING_BY_INVITATION'] and not s['hasResults']
            name=i.get('acronym',i['orgStudyIdInfo']['id'])
            pmid,category,result='','active','Registry status only. No posted results for numerical comparison.'
        refs = [r['type'] for r in p.get('referencesModule',{}).get('references',[]) if pmid and r.get('pmid')==pmid]
        urls = 'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/' if pmid else ''
        if pmid:
            article=articles[pmid]
            ids=' '.join(sorted({x.text for x in article.findall('.//DataBank/AccessionNumberList/AccessionNumber') if x.text.startswith('NCT')}))
            notices=' '.join(x.findtext('PMID','') for x in article.findall(".//CommentsCorrections[@RefType='ErratumIn']"))
            doi=article.findtext(".//ArticleId[@IdType='doi']",'')
            assert article.find('.//Article/Abstract') is not None
        else:
            ids=doi=notices=''
        outcomes=[]
        for k,x in enumerate(s.get('resultsSection',{}).get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1):
            if x['type']!='PRIMARY':
                continue
            groups={g['id']:g['title'] for g in x['groups']}
            chunks=[str(k)+'. '+x['title'],x['timeFrame'],x['paramType'],x['unitOfMeasure']]
            chunks.append(' / '.join(g+' '+t for g,t in groups.items()))
            for denom in x.get('denoms',[]):
                chunks.append(denom['units']+' '+' / '.join(z['groupId']+'='+z['value'] for z in denom['counts']))
            for c in x.get('classes',[]):
                for z in c.get('categories',[]):
                    chunks.append(c.get('title','')+' '+z.get('title','')+' '+' / '.join(t['groupId']+'='+t['value'] for t in z['measurements']))
            for b in x.get('analyses',[]):
                chunks.append(' '.join(['/'.join(b['groupIds']),b.get('paramType',''),b.get('paramValue',''),(b['ciPctValue']+'% CI' if 'ciPctValue' in b else ''),b.get('ciLowerLimit',''),b.get('ciUpperLimit',''),('p '+b['pValue'] if 'pValue' in b else '')]))
            outcomes.append(' | '.join(chunks))
        rows.append([n,name,sample,status,d['enrollmentInfo']['count'],d['enrollmentInfo']['type'],s['hasResults'],pmid,doi,' '.join(refs),ids,category,result,' | '.join(x['measure'] for x in primary),' || '.join(outcomes),'https://clinicaltrials.gov/study/'+n+('?tab=results' if s['hasResults'] else ''),urls,date,notices])
assert len(seen)==total
assert set(manual)<=set(r[0] for r in rows)
print(len(seen),hits,len(rows),len(pmids),Counter(r[2] for r in rows),Counter(r[11] for r in rows),sum(r[6] for r in rows),sum(bool(r[7]) for r in rows))
with open('comparisons.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('nct label screen status enrollment enrollment_type has_results pmid doi ctgov_reference_type pubmed_accessions assessment paper_finding_and_check primary_protocol_measures primary_results_and_locators registry_url paper_url checked_utc erratum_pmids'.split())
    w.writerows(sorted(rows))
for n in ['NCT05398263','NCT03406078']:
    r=next(r for r in rows if r[0]==n)
    pairs=[list(map(int,t)) for t in re.findall(r'OG000=(\d+) / OG001=(\d+)',r[14])]
    assert len(pairs)==6
    for j,denom in enumerate(pairs[0]):
        assert sum(x[j] for x in pairs[1:])==denom
    a,b=pairs[0]
    for k in range(1,5):
        x,y=[sum(v[j] for v in pairs[1:k+1]) for j in (0,1)]
        print(n,k,x,a,y,b,round(x*(b-y)/((a-x)*y),3))
for label,lo,hi in [('P043 PP',-.146,.065),('P043 ITT',-.286,.011)]:
    print(label,'within margin',-.2<lo and hi<.2,'distance to nearer boundary',round(min(lo+.2,.2-hi),3))
