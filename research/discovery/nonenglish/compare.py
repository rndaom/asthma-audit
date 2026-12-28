"""Compare two conference abstract bodies in memory using the Europe PMC open XML endpoint."""
from urllib.request import urlopen
import time
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
import re
from unicodedata import normalize

def retrieve(ident):
    url='https://www.ebi.ac.uk/europepmc/webservices/rest/'+ident+'/fullTextXML'
    try:
        with urlopen(url,timeout=95) as r:
            article=ET.parse(r)
    finally:
        time.sleep(3.2)
    body=article.find('.//abstract')
    if body is None:
        raise ValueError('No abstract in XML')
    values=' '.join(' '.join(body.itertext()).split())
    print(ident, article.findtext('.//article-id[@pub-id-type="doi"]'),
          article.findtext('.//fpage'), len(values), len(re.findall(r"\d+", values)), len(article.findall(".//contrib")) )
    names = [''.join(' '.join(c.itertext()).split()).casefold()
             for c in article.findall('.//contrib/name')]
    normalized = [normalize('NFD', n).encode('ascii','ignore').decode() for n in names]
    return values, normalized


if __name__=='__main__':
    (a,names_a),(b,names_b)=map(retrieve,['PMC12806674','PMC12806676'])
    print('Identical after whitespace normalization:', a==b and len(a)>0)
    print('Matching numeric tokens:',re.findall(r'\d+',a)==re.findall(r'\d+',b))
    print('Name keys, shared keys:', len(set(names_a)),len(set(names_b)),len(set(names_a)&set(names_b)))
    print('Character similarity:', SequenceMatcher(None,a,b,autojunk=False).ratio())
