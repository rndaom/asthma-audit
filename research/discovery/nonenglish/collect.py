"""Screen non-English title terms in Europe PMC."""
from probe import base,cut,get
import csv, re, html
from pathlib import Path

HERE=Path(__file__).resolve().parent
terms = ['asma','asthme','Asthma bronchiale','asma bronquial','asma brônquica',
         '哮喘','喘息','気管支喘息','астма','астмой','астмы','астму','астме','천식',
         'الربو','آسم','astma','astm bronșic','άσθμα','astım','astmaa','astmy','astmą',
         'asthmatiques','asthmatique','哮喘病','支气管哮喘','支氣管哮喘','หอบหืด',
         'hen phế quản','दमा','אסתמה']
titles='('+' OR '.join(f'TITLE:"{v}"' for v in terms)+')'
query=f'{titles} AND {cut}'
outside=f'{query} NOT {base}'
alerts='('+' OR '.join(f'PUB_TYPE:"{v}"' for v in ['Published Erratum','Expression of Concern','Retraction of Publication','Retracted Publication','Corrected and Republished Article'])+')'
plans={'notice':outside+' AND '+alerts,'all':query,'direct':query+' AND TITLE_ABS:asthma*','broad':query+' AND '+base,'new':outside}

def run():
    dest=HERE/'scratch'
    dest.mkdir(exist_ok=True)
    for key,q in plans.items():
        if key == 'new':
            compact(key)
            continue
        target=dest/f'{key}.count'
        if not target.exists():
            page=get(q,1,'lite')
            target.write_text(str(page['hitCount']))
        print(key,target.read_text(),flush=True)




def compact(key):
    page=get(plans[key],1000)
    rows=page['resultList']['result']
    assert len(rows)==page['hitCount']
    slim=[]
    for r in rows:
        t=re.sub('<[^>]+>','',html.unescape(r.get('title','')))
        hits=[]
        for x in terms:
            literal = re.escape(x)
            if not re.search(r'[一-龥]', x):
                literal = r'(?<!\w)' + literal + r'(?!\w)'
            if re.search(literal,t,re.I):
                hits.append(x)
        language=r.get('language','unknown')
        publication_types=r.get('pubTypeList',{}).get('pubType',[])

        codes='|'.join(p for p in publication_types if re.search('erratum|retract|concern|correct',p,re.I))
        slim.append([r['source'],r['id'],r.get('doi',''),r.get('pubYear',''),language,
                     'bracketed' if t.startswith('[') else 'unmarked',
                     '|'.join(hits) or 'not visible',codes])
    with (HERE/'scratch'/f'{key}.csv').open('w') as f:
        csv.writer(f,lineterminator='\n').writerows(slim)


if __name__=='__main__':
    run()
