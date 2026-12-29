"""Check the indexed correction and its target without printing personal details."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

if not __debug__:
    raise SystemExit('Enable assertions')
with Path(__file__).with_name('extension_dispositions.csv').open(encoding='utf-8-sig', newline='') as f:
    group = [r for r in csv.DictReader(f) if r['disposition_group'] == 'genuine_previously_missed_action']
assert len(group) == 164
item, = [r for r in group if r['ext_id'] == 'EXB3-061']
assert item['pmcid'] == 'PMC8593551' and item['notice_subtype'] == 'unknown_erratum_or_notice'
for i in range(2):
    counts = Counter(r['notice_subtype'] for r in group)
    assert counts['minor_erratum'] == 14+i and counts['unknown_erratum_or_notice'] == 11-i
    item['notice_subtype'] = 'minor_erratum'
print('Verified counts for 164 actions')
if len(sys.argv) > 1:
    folder = Path(sys.argv[1])
    raw = (folder / 'PMC8593551.1.xml').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '7eeda287a6d0fce4b665145c815f25dedfa5f257423e93af425aeb749c0a2d07'
    article = ET.fromstring(raw)
    m = article.find('front/article-meta')
    link, = m.findall('related-article[@related-article-type="corrected-article"]')
    assert link.findtext('pub-id[@pub-id-type="pmid"]') == '34755626'
    assert link.findtext('pub-id[@pub-id-type="pmcid"]') == item['target_or_related_id']
    assert link.findtext('pub-id[@pub-id-type="doi"]').lower() == item['target_or_related_doi']
    data = json.loads((folder / 'W4200392517.json').read_text())
    assert data['doi'].lower() == 'https://doi.org/'+m.findtext('article-id[@pub-id-type="doi"]').lower()
    for key, tag in [('volume','volume'), ('issue','issue'), ('first_page','fpage')]:
        assert data['biblio'][key] == m.findtext(tag)
    words = sorted((i,t) for t,positions in data['abstract_inverted_index'].items() for i in positions)
    assert article.find('body') is None
    wording = ' '.join(''.join(article.find('back/ack').itertext()).split())
    assert hashlib.sha256(wording.encode()).hexdigest() == 'f96d2cbdfb99bbcbd4ae1374a815c40a7b44cc725ad788890f9ecf96736b1806'
    assert wording == ' '.join(t for i,t in words)
    text = wording.lower()
    assert all(term in text for term in ('global asthma network', 'spelling', 'name was incorrect', 'nov 4, 2021'))
    print('Verified indexed notice and corrected article')
