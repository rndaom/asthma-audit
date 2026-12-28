"""Inspect article-level attachment captions for aggregate scope before opening files."""
import io, urllib.request as u,xml.etree.ElementTree as ET, csv,time
from pathlib import Path
here=Path(__file__).resolve().parent
selected='11491945 11223391 9066086 12359426 12157093 11894483 11811667 8648122 8264121 7351199 5834173 5600400 6182195 6023216'.split()
for pmc in selected:
    key='PMC'+pmc
    out=here/'scratch'/f'{key}.txt'
    if out.exists():continue
    time.sleep(1.5)
    try:
        with u.urlopen(f'https://pmc-oa-opendata.s3.amazonaws.com/{key}.1/{key}.1.xml', timeout=10) as response:
            blob=response.read(4000000)
        if b'<!ENTITY' in blob:continue
        root=ET.fromstring(blob)
        with out.open('w') as f:
            for tag in root.findall('.//supplementary-material'):
                files=[e.get('{http://www.w3.org/1999/xlink}href','') for e in tag.iter() if e.get('{http://www.w3.org/1999/xlink}href')]
                print(key,files,' '.join(' '.join(tag.itertext()).split())[:350],file=f)
    except Exception as e:print(key,type(e).__name__)
