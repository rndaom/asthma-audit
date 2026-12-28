"""Build one decision row per frozen item without redistributing attachment text."""
from review import cases, numbers
from context import *
from collections import Counter

skip={}
def omit(keys,why):
    for i in numbers(keys):
        assert i in items and i not in skip and i not in cases
        skip[i]=why

omit('161 162 208 319-322 344-350 354-356 416 418-422 427','experimental, assay or molecular data outside scope')
omit('67-74','aggregate study but file numbering does not identify table content')
omit('142-145 460-464','clinical and laboratory measurements, no verified separation')
omit('201-205','ecological study with unlabelled data sheets, role unclear')
omit('325 326 112','checklists or search methods, no outcome estimate')
omit('328-330','no explicit match from review text to table numbering')
omit('412','mixed registry summaries and genetic analyses')
omit('309-313 457 458','no secure match to a named aggregate table')
omit('122','case report with individual test results')
omit('207','family data, participant-level content possible')
omit('224-239 241-245 306 307','experimental or molecular material outside scope')
omit('18 184-187 193-199','experimental or molecular material outside scope')
omit('10','mixed clinical summaries and genetic instrument data')
omit('22 150 151','subject treatment or dose profiles, aggregate unit unclear')
omit('77','questionnaire item definitions, no result table')
omit('89 94-97 100-102 153','laboratory or specimen-oriented attachment outside scope')
omit('174','species reference list, no outcome estimates')
omit('209 221 289','individual, survey or analysis data')
omit('91 323 440 484','underlying dataset, no summary-only guarantee')
omit('481','mixed clinical and biomarker comparisons in one workbook')

def metadata():
    from preview import previous
    titles=json.loads((scratch/'titles.json').read_text()) if (scratch/'titles.json').exists() else {}
    for i,cap in previous():yield i,(titles.get(items[i]['pmcid'],''),cap,'cached')
    for p in sorted(scratch.glob('PMC*.json')):
        d=json.loads(p.read_text())
        for k,matches in d['captions'].items():
            cap=' '.join(c for c,sections in matches)
            yield int(k),(d['title'],cap,'linked' if matches else 'no exact XML filename')

def category(i,title,cap,link):
    if i in cases:return cases[i]
    if i in skip:return skip[i]
    if link=='no exact XML filename':return 'filename not verified in article supplement links'
    if re.search('patient.level|participant.level|individual.level|individual data|questionnaire data|participant data|clinical data of|raw data|source data|supporting data values|original data|dataset|underlying data|source values|data set',cap,re.I):
        return 'dataset or underlying values, no aggregate-only guarantee'
    if re.search('code|script file|source file',cap,re.I):return 'possible code or project file'
    if re.search('transcriptom|metabolo|cellular|genetic|microbiom|microbiota|gene |[ -]omic|sequencing|genom|genotyp|GWAS|DNA|methylation|protein|fibroblast|mice|mouse|murine|allergen molecules|QTL|locus| loci|peptide|mendelian|RNA|epigen|signaling',title+' '+cap,re.I):
        return 'molecular, experimental or genetic context, no eligible clinical summary identified'
    if not cap:return 'filename without a descriptive caption'
    if re.fullmatch(r'[\s,.:;_-]*(?:supplement(?:ary|al)?|supporting|additional|appendix|information|file|material|data|table|s|e|fig|multimedia|component|[0-9]|[. ,:;-])+',cap,re.I):
        return 'generic attachment label, aggregation not established'
    return 'insufficient summary-only description'

def report():
    notes=dict(metadata())
    assert set(notes)==set(items)
    output=[]
    for i,r in items.items():
        title,cap,link=notes[i]
        assert title, i
        output.append([i,r['pmcid'],r['key'],r['bytes'],link,'eligible' if i in cases else 'unopened',category(i,title,cap,link)])
    with open('decisions.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('item pmcid key bytes context decision reason'.split())
        w.writerows(output)
    print(Counter(r[-1] for r in output))

if __name__=='__main__':report()
