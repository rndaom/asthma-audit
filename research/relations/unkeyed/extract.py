"""Read the frozen bibliographic inputs once, without any network requests."""
from pathlib import Path
import csv, gzip, hashlib, json, re
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRATCH = HERE / 'scratch'
SCRATCH.mkdir(exist_ok=True)
with (HERE.parent/'unresolved.csv').open() as f:
  references = [row for row in csv.DictReader(f) if row['relation'] == 'Erratum in']
pmids = {row['record'].split(':')[1] for row in references}
doi_re = re.compile(r'10\.\d{4,9}/[^\s,;]+',re.I)
dois = {doi.lower() for row in references for doi in doi_re.findall(row['reference'])}
years = {year for r in references for year in re.findall(r'\b(?:19|20)\d\d\b',r['reference'])}
pattern = re.compile(r'errat|corrigendum|correction (?:to|for)|^correction\b', re.I)
snapshot = json.loads((HERE.parent/'snapshot.json').read_text())
manifest = {}
out = gzip.open(SCRATCH/'evidence.jsonl.gz','wt')
def save(source, pmid, doi, title, typ, journal, year, volume, issue, page, links, key=''):
  doi = doi.lower()
  if pmid not in pmids and doi not in dois and not links and not pattern.search(typ+' '+title):
    return
  print(json.dumps([source,pmid,doi,title,typ,journal,year,volume,issue,page,links,key]),file=out)

for feed,n in [('direct',snapshot['page_count']),('broad',275)]:
  digest = hashlib.sha256()
  count = 0
  for i in range(n):
    page = ROOT/'.local'/feed/f'{i:05d}.json.gz'
    raw = gzip.decompress(page.read_bytes())
    digest.update(raw)
    records = json.loads(raw)
    count += len(records)
    for r in records:
      pm = r.get('pmid','')
      title = r.get('title','')
      typ = r.get('pubType') or '|'.join(r.get('pubTypeList',{}).get('pubType',[]))
      doi = r.get('doi','')
      rels = [(ref['type'],ref.get('id',''),ref.get('reference','')) for ref in
              r.get('commentCorrectionList',{}).get('commentCorrection',[])
              if ref['type'] in ('Erratum for','Erratum in') and
              (pm in pmids or ref.get('id') in pmids or ref['type']=='Erratum for')]
      if pm not in pmids and not rels and doi.lower() not in dois and str(r.get('pubYear')) not in years:
        continue
      ji = r.get('journalInfo',{})
      j = ji.get('journal',{})
      save(feed,pm,doi,title,typ,j.get('medlineAbbreviation') or r.get('journalTitle',''),
           str(ji.get('yearOfPublication') or r.get('pubYear','')),ji.get('volume') or r.get('journalVolume',''),
           ji.get('issue') or r.get('issue',''),r.get('pageInfo',''),rels,r['source']+':'+r['id'])
  manifest[feed] = dict(pages=n,records=count,uncompressed_sha256=digest.hexdigest())
  if feed == 'direct':
    assert digest.hexdigest() == snapshot['uncompressed_pages_sha256']
  print(feed,count,flush=True)

files = []
for sub in ['notices','registries','clinical']:
  for path in sorted((ROOT/'research'/sub).rglob('*.xml')):
    with path.open('rb') as f:
      if b'<PubmedArticle' in f.read(900):
        files.append(path)
digest = hashlib.sha256()
count = 0
for path in files:
  raw = path.read_bytes()
  digest.update(raw)
  for article in ET.fromstring(raw).iter('PubmedArticle'):
    count += 1
    pmid = article.findtext('MedlineCitation/PMID','')
    bib = article.find('MedlineCitation/Article')
    if bib is None:
      continue
    links = [('Erratum for' if ref.get('RefType')=='ErratumFor' else 'Erratum in',
              ref.findtext('PMID',''),ref.findtext('RefSource',''))
             for ref in article.findall('MedlineCitation/CommentsCorrectionsList/CommentsCorrections')
             if ref.get('RefType') in ('ErratumIn','ErratumFor')]
    journal = article.findtext('MedlineCitation/MedlineJournalInfo/MedlineTA','')
    issue = bib.find('Journal/JournalIssue')
    title = bib.find('ArticleTitle')
    year = issue.findtext('PubDate/Year') or issue.findtext('PubDate/MedlineDate','')[:4]
    typ = '|'.join(p.text or '' for p in bib.findall('PublicationTypeList/PublicationType'))
    save('pubmed',pmid,article.findtext("PubmedData/ArticleIdList/ArticleId[@IdType='doi']",''),
         ''.join(title.itertext()) if title is not None else '',typ,journal,year,issue.findtext('Volume',''),
         issue.findtext('Issue',''),bib.findtext('Pagination/MedlinePgn',''),links,'MED:'+pmid)
manifest['pubmed'] = dict(files=len(files),records=count,sha256=digest.hexdigest())
out.close()
(SCRATCH/'snapshot.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('pubmed',count)
