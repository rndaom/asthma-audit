from screen import *
from html import unescape
def write(name,fields,rows):
  with open(name+'.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(fields.split())
    w.writerows(rows)
def mhlw():
  if not Path('scratch/page').exists():return {}
  src=Path('scratch/page').read_text()
  rows=json.loads(unescape(re.search('id="jsonRaw" value="([^"]*)"',src)[1]))
  return {x['trial_id']:x for x in rows}
def papers():
  for f in sorted(Path('scratch').glob('*.xml')):
    if f.stem=='reach':continue
    for a in ET.parse(f).getroot():
      pmid=a.findtext('./*/PMID')
      title=a.findtext('.//ArticleTitle','')
      abstract=' '.join(''.join(x.itertext()) for x in a.findall('.//AbstractText')+a.findall('.//AccessionNumber'))
      yield pmid,title,abstract
def pubkeys(info):
  keys=re.findall(r'(?i)(?:UMIN(?:[- ]?(?:CTR|ID|No\.?|number|registration|C))?[- :　#]*\d{5,10}|jrct[a-z]?\d{7,11}|JapicCTI(?: number)?[- :]*\d{5,8})',info)
  return sorted(set('UMIN'+re.search('[0-9]+',k)[0].zfill(9) if k.lower().startswith('umin') else k for k in keys))
def main():
  subset=json.load(open('scratch/selected'))
  trial={r['NCT']:r for r in csv.DictReader(open('../../inventory.csv'))}
  links=defaultdict(set)
  for r in csv.DictReader(open('../../links.csv')):
    if r['paper'].isdigit():links[r['paper']].add(r['NCT'])
  from extra import keys
  numeric=defaultdict(set)
  urlkeys=keys()
  for f in sorted(Path('scratch').glob('*.xml')):
    if f.stem=='reach':continue
    for a in ET.parse(f).getroot():
      for e in a.findall('./PubmedData/ArticleIdList/ArticleId'):
        if e.text:
          numeric[e.text.replace('(','').replace(')','').replace('-','')].add(a.findtext('./*/PMID'))
  pmids=defaultdict(set)
  paperscreen=[]
  for pmid,title,abstract in papers():
    keys=pubkeys(title+' '+abstract)
    for k in keys:
      if k=='UMIN0000484389' and pmid=='36767227':k='UMIN000048438'
      pmids[k].add(pmid)
    if pmid=='36767227':
      status='extra digit, probable UMIN000048438'
    elif pmid=='41113250':
      status='truncated, Methods jRCTs041220003'
    elif not keys:
      status='no formatted identifier in abstract or index'
    elif any(k in subset for k in keys):status='UMIN screen overlap'
    elif any('UMIN' in k for k in keys):status='outside UMIN screen or incomplete ID'
    else:status='other Japanese registry'
    paperscreen.append([pmid,'|'.join(keys),status,'|'.join(sorted(links[pmid])),'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'])
  print(Counter(r[2] for r in paperscreen),len(pmids))
  write('papers','PMID Japanese_IDs disposition CT_shared_citation URL',paperscreen)
  result=[]
  for n,(scope,r) in subset.items():
    nct=set(re.findall('NCT[0-9]{8}',str(r),re.I))
    external=set(re.findall('jRCT[a-z]?[0-9]{8,10}',str(r),re.I))
    regpub={pm for key in urlkeys.get(n,[]) for pm in numeric[key.replace('-','')]}
    linked=pmids[n]|regpub
    indirect={k for pm in linked for k in links[pm]}
    disposition='direct NCT mention' if nct else 'shared citation, verify cohort' if indirect else 'paper found without NCT match' if linked else 'results field or URL only' if r[103] or r[105] or r[106] else 'no direct identifier found'
    timing='registration after planned start' if r[127] and r[134] and r[134]>r[127] else 'by planned start' if r[127] and r[134] else 'unknown'
    result.append([n,scope,r[124].partition('/')[2],r[28].partition('/')[2],r[102].partition('/')[2],timing,bool(r[105] or r[106]),bool(r[103]),'|'.join(sorted(pmids[n])),'|'.join(sorted(regpub)),'|'.join(sorted(nct)),'|'.join(sorted(nct&trial.keys())),'|'.join(sorted(indirect)),'|'.join(sorted(external)),disposition,r[137]])
  print(Counter(x[-2] for x in result),Counter(x[5] for x in result))
  write('umin','ID match progress design publication registration_timing result_text locator_field_populated literature_PMIDs registry_PMIDs NCT_mention NCT_in_inventory shared_citation_NCT jRCT_mention disposition URL',result)
  if mhlw():write('portal','ID UMIN_screen asthma_condition URL',[[n,n in subset,'喘息' in x['disease'],'https://rctportal.mhlw.go.jp'+x['url']] for n,x in mhlw().items()])
if __name__=='__main__':main()
