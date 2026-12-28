from link import *
import sys
sys.path.insert(0,'../who')
from audit import parse

def tokens(s):
  return set(re.findall(r'[a-z0-9]{3,}',s.lower()))-set('the and with for trial clinical phase open study placebo controlled randomized double blind multicenter parallel group assess efficacy safety subjects patients adults asthma bronchial observational'.split())

def main():
  titles={}
  for f in [*Path('../../scratch').glob('condition?'),Path('../../scratch/supplement0')]:
    for s in json.load(open(f))['studies']:
      m=s['protocolSection']['identificationModule']
      titles[m['nctId']]=[tokens(m.get(i,'')) for i in ['briefTitle','officialTitle']]
  who=Path('../who/scratch/standard.csv')
  papers_by_id=defaultdict(set)
  for r in csv.DictReader(open('papers.csv')):
    for k in r['Japanese_IDs'].split('|'):
      papers_by_id[k].add(r['PMID'])
  papers_by_id['jRCTs041220003'].add('41113250')
  papers_by_id['UMIN000048438'].add('36767227')
  papers_by_id['jRCT2080221805'].add('31541768')
  selected=json.load(open('scratch/selected'))
  manual={
    'jRCT1030260678':('NCT07933510','BENTEN, 200, BGF quality of life'),
    'jRCT2031260574':('NCT07782996','PERSIST ASTHMA-2'),
    'jRCT2031260575':('NCT07780643','PERSIST ASTHMA-1'),
    'jRCT2031260460':('NCT07671001','GLIDE, ages 6–11, plasma drug levels'),
    'jRCT2051240295':('NCT06748053','GSK5784283 dose finding, ages 18–75'),
    'jRCT2031240008':('NCT06372496','PERFORM design, week 24 trough FEV1, target 1136'),
    'jRCT1031230710':('NCT06041386','REIMAGINE, 12-month remission, design labels differ'),
    'jRCT2031210576':('NCT05202262','VATHOS regional analysis, see Table S3'),
    'jRCT1030230001':('NCT02760329','related parent NOVELTY, subset only'),
    'jRCT2080222698':('NCT02194699','STRATOS 2 by trial name'),
    'jRCT1080222009':('NCT01715493','lysozyme trial, COPD and asthma'),
    'jRCT2080222271':('NCT01868061|NCT01867125','unresolved twin allocation LAVOLTA'),
    'jRCT2080222268':('NCT01868061|NCT01867125','unresolved twin allocation LAVOLTA'),
    'jRCT2061260100':('NCT07772921','MHLW first page protocol C4531037'),
    'jRCT2080224709':('NCT04048343','NOZOMI, tezepelumab, 52 weeks Japan'),
    'jRCT2080223557':('NCT03137784','glycopyrronium, matched doses and crossover'),
    'jRCT2080223351':('NCT02902809','tralokinumab safety in Japan, 52 weeks'),
    'jRCT2080223137':('NCT01875003','lebrikizumab in adolescents, phase 3'),
    'jRCT2080223065':('NCT02336425','52-week QGE031 randomized study'),
  }
  for key,nct in zip('1534 1485 1414 1137 1094 0715 0694 0680 0437 0436 0398 0327 0267 0268 0141 0094'.split(),'01412736 01197794 01328886 01155700 01096017 00839800 00855959 00837967 00509028 00504062 00232648 00403754 00255255 00252785 00219323 00242307'.split()):
    manual['jRCT208022'+key]=('NCT'+nct,'title candidate, verify sponsor number')
  for r in csv.DictReader(open('umin.csv')):
    if r['NCT_mention']:manual[r['ID']]=(r['NCT_mention'],'UMIN NCT mention')
    for field in ('registry_PMIDs','literature_PMIDs'):
      papers_by_id[r['ID']].update(filter(None,r[field].split('|')))
  rows=[]
  for i,r in parse(who):
    if r['Source Register']!='JPRN':continue
    k=r['TrialID'].removeprefix('JPRN-')
    if k=='C000000366':k='UMIN000000366'
    terms=[tokens(r[x]) for x in ('Public title','Scientific title')]
    direct='|'.join(sorted(set(re.findall(r'NCT[0-9]{8}',r['Secondary ID']))))
    nct,why=manual.get(k,('',''))
    if direct:nct,why=direct,'secondary ID'
    if not nct:why='no direct link established'
    best=max((len(t&a)/len(t|a) for n,arr in titles.items() if n==nct for t in terms for a in arr if min(len(t),len(a))>=4),default=0)
    if not nct and not k.startswith('UMIN'):
      print(k,max(((round(len(t&a)/len(t|a),3),n) for n,arr in titles.items() for t in terms for a in arr if min(len(t),len(a))>=4),default=(0,'')),r['Public title'][:48])
    rows.append([k,i,k in selected,'|'.join(sorted(papers_by_id[k])),nct,why,round(best,3) if nct else '',r['results yes no'],bool(r['results outcome measures']),'https://trialsearch.who.int/Trial2.aspx?TrialID='+r['TrialID']])
  print('Japan',len(rows),Counter(x[0][:4] for x in rows),Counter(x[5] for x in rows))
  write('jprn','ID position in_umin_screen PMID CT_candidate basis title_similarity results_flag outcome_text WHO',rows)
if __name__=='__main__':main()
