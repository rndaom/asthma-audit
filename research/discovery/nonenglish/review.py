"""Attach the December title review. Keep unseen IDs separate when rerunning."""
import csv
from collections import Counter
from collect import HERE, plans

labels = {
    'notice-personal-name':'42549135',
    'asthma-report-overlap':'PMC12806674 PMC12806676',
    'asthma-conference':'PMC12806669 PMC12806607',
    'asthma-fact-sheet':'35951847',
    'asthma-title':'40401770 PMC7711611 PMC8111404 PMC9126030 PMC7148847',
    'asthma-vernacular':'25735671 21163397',
    'title-conflict':'2593742 13186314',
    'wheezing-uncertain':'32933630 34020730 27974118 27655539 27817771 27974117 27097575',
    'cardiac':'13377603 14123226',
    'hay-fever':'13060900 13068904',
    'personal-name':'42779441 38245240 33213983 36800750 36800751 11811201',
    'microbial-protein':'42699000 PPR1082559 38305166 40970438 37455811 31607262 19346309 8866482 7476172',
    'antibody':'42015972 26273437 28337446 22206849',
    'marker':'34052675 29033846 28533055',
    'adherence-instrument':'41877857',
    'chemistry':'37375385 25177379 22993874 24273448 22717977',
    'morphometry':'7539416 10732059 10194638 16727794',
}
labels['aerospace-association']='43172927 43180195 41698664 41592729 40925627 39075692 39075699 40029348 39960395 38486314 38356123 35337415 35337414 38176045 34686252 34686251 30880674 30880673 31101150 30487020 30352645 30922421 30219111 30126508 30020051 29789098 28641692 30670114 30020067 30880663 27634601 28095949 30579370 31023401 28539158 27662344 28323581 25945478 26607587 26607586 25945477 25479273 26735226 24919395 26630046 24479266 26607803 25565525 25945668 25945549 26102149 26099132 26102148 24490290 26099131 25329956 24783630 23617027 14620485 9056037 11211048 1741728'

supplement = {'PMC12806674':'10.5327/2237-9622.2025.v34s1.122',
              'PMC12806676':'10.5327/2237-9622.2025.v34s1.227'}


def build():
    dest=HERE/'scratch'
    with (dest/'vernacular.csv').open() as f:
        lang={r[0]:r[1:] for r in csv.reader(f)}
    reviewed={i:label for label, ids in labels.items() for i in ids.split()}
    assert len(reviewed)==sum(len(ids.split()) for ids in labels.values())
    output=[]
    with (dest/'new.csv').open() as f:
        for source,ident,doi,year,language,style,term,codes in csv.reader(f):
            label=reviewed.get(ident,'pending')
            status=('priority' if codes else 'asthma' if label.startswith('asthma-') else
                    'uncertain' if label in {'title-conflict','wheezing-uncertain','pending'} else 'other')
            original,match=lang.get(ident,('unavailable' if source=='MED' else 'outside MED',''))
            source_url = (f'https://pmc.ncbi.nlm.nih.gov/articles/{ident}/' if source=='PMC'
                          else f'https://europepmc.org/article/{source}/{ident}')
            output.append([status,label,source,ident,doi or supplement.get(ident,''),year,
                           language,style,term,original,match,codes,
                           source_url])
    keys={(r[2],r[3]) for r in output}
    counts={k:int((dest/f'{k}.count').read_text()) for k in plans if k!='new'}
    counts['new']=len(output)
    assert len(keys)==counts['new']==counts['all']-counts['broad']
    assert counts['notice']==sum(bool(r[-2]) for r in output)
    for name in ('direct','broad'):
        for part in (HERE.parents[2]/'data'/name).glob('index-*.csv'):
            with part.open() as f:
                for row in csv.reader(f):
                    assert tuple(row[:2]) not in keys
    with (HERE/'queries.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['set','count','query'])
        writer.writerows((k,counts[k],q) for k,q in plans.items())
    with (HERE/'records.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('screen reason source id doi year language title_style visible_term vernacular_field vernacular_term notice source_url'.split())
        writer.writerows(sorted(output,key=lambda r:(r[0]!='priority',r)))
    for n in [0,1,6,7,9]: print(Counter(r[n] for r in output))


if __name__=='__main__':
    build()
