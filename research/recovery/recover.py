"""Resolve the current PMC version before reading public article XML.

https://pmc.ncbi.nlm.nih.gov/tools/id-converter-api/
https://pmc.ncbi.nlm.nih.gov/tools/cloud/
https://europepmc.org/RestfulWebService
"""
import csv
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / 'scripts'))
from tables import summarize


def read(url):
    time.sleep(1.05)
    with urllib.request.urlopen(url, timeout=25) as response:
        raw = response.read(8_000_001)
    if len(raw) > 8_000_000:
        raise ValueError('size limit')
    return raw


def recover(pmc):
    if not re.fullmatch(r'PMC[0-9]+', pmc):
        raise ValueError('Invalid accession')
    api = 'https://pmc.ncbi.nlm.nih.gov/tools/idconv/api/v1/articles/'
    record, = json.loads(read(f'{api}?ids={pmc}&versions=yes&format=json'))['records']
    current, = (v['pmcid'] for v in record['versions'] if v.get('current'))
    if not re.fullmatch(pmc + r'\.\d+', current):
        raise ValueError('Unexpected version')
    base = 'https://pmc-oa-opendata.s3.amazonaws.com'
    meta = json.loads(read(f'{base}/{current}/{current}.json'))
    if (meta['pmcid'] != pmc or meta['doi'] != record['doi']
            or not meta['is_pmc_openaccess'] or meta['is_retracted']):
        raise ValueError('Check access, identity and publication status')
    versions = dict.fromkeys([pmc + '.1', pmc + '.2', current])
    urls = [f'{base}/{v}/{v}.xml' for v in versions]
    urls.append(f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML')
    for url in urls:
        row = [pmc, current, meta['doi'], meta['license_code'], meta['is_retracted'], url]
        try:
            raw = read(url)
        except urllib.error.HTTPError as error:
            yield row + [f'HTTP_{error.code}', '', '', '', '']
            if error.code in (429, 503):
                break
            continue
        count, pairs = summarize(raw)
        if meta['doi'] not in [v.text for v in ET.fromstring(raw).findall('./front/article-meta/article-id')]:
            raise ValueError('Article DOI mismatch')
        yield row + ['parsed', hashlib.sha256(raw).hexdigest(), count, len(pairs), sum(p[-1] for p in pairs)]


if __name__ == '__main__':
    accession = sys.argv[1] if len(sys.argv) > 1 else 'PMC11216075'
    date = datetime.now(timezone.utc).date()
    rows = list(recover(accession))
    with (here / f'{accession}-{date}.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('pmcid,current_version,doi,current_license,current_retracted,url,result,sha256,tables,pairs,flags'.split(','))
        writer.writerows(rows)
