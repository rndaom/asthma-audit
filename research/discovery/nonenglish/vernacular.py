"""Check original-language title presence for the MED subset through PubMed."""
import csv
import time
import xml.etree.ElementTree as ET
from urllib.request import urlopen
from urllib.parse import urlencode
from collect import HERE, terms


def vernacular():
    with (HERE/'scratch/new.csv').open() as f:
        ids = [r[1] for r in csv.reader(f) if r[0]=='MED']
    address='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'
    params=urlencode(dict(db='pubmed',id=','.join(ids),retmode='xml'))
    out=[]
    try:
        with urlopen(address+params,timeout=110) as r:
            for _, item in ET.iterparse(r,events=('end',)):
                if item.tag != 'PubmedArticle':
                    continue
                ident=item.findtext('MedlineCitation/PMID')
                a=item.find('MedlineCitation/Article')
                v=''.join(a.find('VernacularTitle').itertext()) if a.find('VernacularTitle') is not None else ''
                found=[x for x in terms if x.casefold() in v.casefold()]
                out.append((ident,'present' if v else 'absent','|'.join(found)))
                if v:print(ident,v[:125],flush=True)
                item.clear()
    finally:
        time.sleep(3.2)
    with (HERE/'scratch/vernacular.csv').open('w') as f:
        csv.writer(f,lineterminator='\n').writerows(out)
    print(len(ids),len(out))


if __name__=='__main__':
    vernacular()
