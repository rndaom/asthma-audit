"""Check the four historical notice updates and optional archived sources."""
import argparse
import csv
import html
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parent
UPDATES = {
    'HB-017': ('PMC152678', 'PMC151995', '12668547', 'substantive_erratum',
               ['page 869', 'MSDS', 'respiratory sensitizer']),
    'HB-018': ('PMC2080746', 'PMC1747445', '15994260', 'minor_erratum',
               ['reference list', '18 should be number 21', '19–21']),
    'HB-019': ('PMC2791656', 'PMC2791655', '20019952', 'substantive_erratum',
               ['erroneously interpreted', 'did not receive funding', 'for this review']),
    'HB-020': ('PMC479331', 'PMC1235539', '11673820', 'substantive_erratum',
               ['enrollment started', 'after approval', 'September of 1995']),
}


def verify_sources():
    xml = ET.parse(BASE.parent / 'broad-0500/scratch/p4/pmc_efetch.xml')
    for notice, target, pmid, _, terms in UPDATES.values():
        page = (BASE / 'scratch/p2/html' / (notice + '.html')).read_text(encoding='utf-8')
        body = page.split('class="body main-article-body">', 1)[1].split('</section>', 1)[0]
        text = ' '.join(html.unescape(re.sub('<[^>]*>', ' ', body)).split())
        assert all(term in text for term in terms), notice
        meta, = [m for m in xml.iter('article-meta')
                 if m.findtext('article-id[@pub-id-type="pmcid"]') == notice]
        link, = meta.findall('.//related-article[@related-article-type="corrected-article"]')
        for kind, value in [('pmcid', target), ('pmid', pmid)]:
            assert link.findtext(f'.//pub-id[@pub-id-type="{kind}"]') == value


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser()
    parser.add_argument('--sources', action='store_true')
    args = parser.parse_args()
    with (BASE / 'historical_broad_recovery.csv').open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({(x['source'], x['record_id']) for x in rows}) == 36
    assert all(x['pmcid'] != 'PMC1884626' for x in rows)
    before = Counter(x['verified_notice_subtype'] for x in rows)
    assert before == dict(unknown_erratum_or_notice=26, substantive_erratum=7, minor_erratum=3)
    for key, (notice, _, _, kind, _) in UPDATES.items():
        row, = [r for r in rows if r['hb_id'] == key]
        assert row['pmcid'] == notice and row['recovery_status'] == 'unrecovered_no_public_scan_or_pdf'
        assert row['verified_notice_subtype'] == 'unknown_erratum_or_notice'
        row['verified_notice_subtype'] = kind
    after = Counter(x['verified_notice_subtype'] for x in rows)
    assert after == dict(unknown_erratum_or_notice=22, substantive_erratum=10, minor_erratum=4)
    if args.sources:
        verify_sources()
    print(dict(after))


if __name__ == '__main__':
    main()
