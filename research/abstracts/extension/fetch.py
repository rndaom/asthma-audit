"""Fetch PubMed records for subject-heading gaps and broad-only article checks."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import fcntl
import gzip
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
MESH=ROOT/'research/discovery/mesh'
CACHE=ROOT/'.local/pubmed-extension'
URL='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'
SIZE=180


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f,strict=True)


def indexed(name):
    for f in sorted((ROOT/'data'/name).glob('index-*.csv')):
        for row in read(f):
            if row['source']=='MED':
                if not row['id'].isdigit():
                    raise ValueError('Unexpected PMID')
                yield row['id']


def queues():
    direct=set(indexed('direct'))
    broad=list(indexed('broad'))
    seen=direct.union(broad)
    if len(set(broad))!=len(broad):
        raise ValueError('Repeated PMID in broad index')
    gaps={r['pmid'] for r in read(MESH/'gaps-complete.csv') if r['in_broad']=='0'}
    notices={r['notice_pmid'] for r in read(MESH/'retractions.csv') if r['notice_pmid']}-seen
    if gaps & seen or gaps & notices:
        raise ValueError('Subject search split inconsistent')
    return {'subject':{k:'subject_heading' if k in gaps else 'linked_notice'
                       for k in sorted(gaps|notices,key=int)},
            'broad':{k:'broad_only' for k in broad if k not in direct}}


def text(node):
    return '' if node is None else ' '.join(''.join(node.itertext()).split())


def parse(raw):
    doc=ET.fromstring(raw)
    if doc.tag!='PubmedArticleSet' or doc.find('.//ERROR') is not None:
        raise ValueError('Unexpected PubMed XML')
    records={}
    for node in doc:
        article=node.find('MedlineCitation')
        if article is None:
            article=node.find('BookDocument')
        if article is None:
            raise ValueError(f'Unknown record type {node.tag}')
        pmid=article.findtext('PMID','')
        if not pmid.isdigit() or pmid in records:
            raise ValueError('Missing or duplicated PMID')
        ids={x.get('IdType'):text(x) for x in node.findall('./PubmedData/ArticleIdList/ArticleId')+
             node.findall('./PubmedBookData/ArticleIdList/ArticleId') if x.get('IdType') in ('pmc','doi')}
        if node.tag=='PubmedArticle':
            title=text(article.find('Article/ArticleTitle'))
            body=article.findall('Article/Abstract/AbstractText')
            journal=text(article.find('Article/Journal/ISOAbbreviation'))
        else:
            title=text(article.find('ArticleTitle')) or text(article.find('Book/BookTitle'))
            body=article.findall('Abstract/AbstractText')
            journal=''
        abstract=' '.join(text(a) for a in body).strip()
        info={'pmid':pmid,'title':title,'abstract':abstract,'doi':ids.get('doi',''),
              'pmcid':ids.get('pmc',''),'journal':journal,
              'year':(article.findtext('.//PubDate/Year') or article.findtext('.//PubDate/MedlineDate','')[:4]),
              'language':'|'.join(text(a) for a in article.findall('.//Language')),
              'pt':[text(a) for a in article.findall('.//PublicationTypeList/PublicationType')],
              'subject': [text(a) for a in article.findall('MeshHeadingList/MeshHeading/DescriptorName') if re.search(r'asthma',text(a),re.I)],
              'links':[[r.get('RefType',''),r.findtext('PMID','')] for r in article.findall('./CommentsCorrectionsList/CommentsCorrections')],
              'accessions':[text(a) for a in article.findall('.//DataBank/AccessionNumberList/AccessionNumber') if re.fullmatch(r'NCT\d{8}',text(a),re.I)]}
        records[pmid]=info
    return records


def request(ids):
    fields=dict(db='pubmed',id=','.join(ids),retmode='xml',tool='asthma_archive_review')
    if os.environ.get('NCBI_EMAIL'):
        fields['email']=os.environ['NCBI_EMAIL']
    query=urlencode(fields).encode('ascii')
    for attempt in range(4):
        if (ROOT/'.local/stop').exists():
            raise InterruptedError('Stop requested')
        time.sleep(1.05 if not attempt else (5,20,60)[attempt-1])
        try:
            req=Request(URL, data=query, headers={'User-Agent':'AsthmaLiteratureAudit/1.0','Accept-Encoding':'gzip'})
            with urlopen(req,timeout=75) as response:
                raw=response.read()
                if response.headers.get('Content-Encoding')=='gzip':
                    raw=gzip.decompress(raw)
            result=parse(raw)
            if not result.keys()<=set(ids) or not result:
                raise ValueError('Unexpected or empty record set')
            return dict(requested=ids,utc=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                        sha256=sha256(raw).hexdigest(),records=result)
        except HTTPError as e:
            if e.code==429:
                raise RuntimeError('Rate limit reached, stop collection') from e
            if e.code<500 or attempt==3:
                raise
        except (OSError,ET.ParseError):
            if attempt==3:
                raise


def groups(scope,items,online=False,limit=None):
    folder=CACHE/scope
    folder.mkdir(exist_ok=True,parents=True)
    ids=list(items)
    for start in range(0,len(ids),SIZE):
        if limit is not None and start//SIZE>=limit:
            break
        selection=ids[start:start+SIZE]
        path=folder/f'{start//SIZE:05d}.json.gz'
        if path.exists():
            with gzip.open(path,'rt') as f:
                packet=json.load(f)
        elif online:
            t=datetime.now(ZoneInfo('America/New_York'))
            if scope=='broad' and t.weekday()<5 and 5<=t.hour<21 and (limit is None or limit>50):
                raise RuntimeError('Resume the bulk query during NCBI off-peak hours')
            packet=request(selection)
            tmp=path.with_suffix('.part')
            with gzip.open(tmp,'wt',compresslevel=3) as f:
                json.dump(packet,f,ensure_ascii=False,separators=(',',':'))
            tmp.replace(path)
        else:
            raise FileNotFoundError(path)
        if packet['requested']!=selection or not packet['records'].keys()<=set(selection):
            raise ValueError(f'Batch differs from inventory {path}')
        yield packet


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('scope',choices=('subject','broad'))
    ap.add_argument('--limit',type=int,help='Number of batches, including previously retrieved batches')
    args=ap.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    q=queues()[args.scope]
    with (CACHE/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        found=missing=0
        for i,batch in enumerate(groups(args.scope,q,True,args.limit),1):
            found+=len(batch['records'])
            missing+=len(batch['requested'])-len(batch['records'])
            if i%50==0:
                print(i,found,missing,flush=True)
        print(args.scope,len(q),found,missing)
