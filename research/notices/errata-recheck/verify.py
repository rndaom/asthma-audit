"""Check the correction ledger against the frozen master, optionally with source files."""
import argparse
import csv
import hashlib
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = HERE.parent / 'master_notices_audit.csv'
MASTER_SHA = '9ef925570281c86467f8c2693eebede211827f013a9eb505f4e2293c33443993'
FLAGGED = {'IDX-211', 'IDX-266', 'IDX-291', 'IDX-417', 'IDX-453'}
SCOPE = ('reported_result', 'scale_or_cutoff', 'other_edit', 'unclear_change', 'no_text')
JOURNALS = {
    'IDX-524': ('524_jci.txt', 'https://www.jci.org/articles/view/123039'),
    'IDX-546': ('546_jci_insight.txt', 'https://insight.jci.org/articles/view/120932'),
}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def content(node):
    return ' '.join(''.join(node.itertext()).split()) if node is not None else ''


def cache_sources(root):
    records = {}
    for path in sorted(root.glob('errata-*/pubmed_errata*.xml')):
        for article in ET.parse(path).findall('PubmedArticle'):
            pmid = article.findtext('./MedlineCitation/PMID')
            abstract = content(article.find('.//Abstract'))
            records[pmid] = ('PubMed_abstract', abstract) if abstract else (
                'PubMed_title', content(article.find('.//ArticleTitle')))
    check(len(records) == 440, 'Expected 440 indexed records in cache')
    for path in sorted(root.glob('errata-*/pmc_*.xml')):
        for article in ET.parse(path).findall('article'):
            pmid = article.findtext('.//article-id[@pub-id-type="pmid"]')
            body = content(article.find('body'))
            if pmid in records and body:
                records[pmid] = ('PMC_body', body)
    return records


def verify(cache):
    check(hashlib.sha256(MASTER.read_bytes()).hexdigest() == MASTER_SHA, 'Master changed')
    with MASTER.open(encoding='utf-8', newline='') as f:
        master = [x for x in csv.DictReader(f) if x['index_status'] == 'Published erratum']
    with (HERE / 'ledger.csv').open(encoding='utf-8', newline='') as f:
        ledger = list(csv.DictReader(f))
    ids = [f'IDX-{i}' for i in range(206, 646)]
    check([r['source_row_id'] for r in master] == ids, 'Unexpected master queue')
    check([r['source_row_id'] for r in ledger] == ids, 'Missing, repeated or unordered notice')
    records = cache_sources(cache) if cache else {}
    for r, m in zip(ledger, master):
        key = r['source_row_id']
        for field, original in [('notice_pmid', 'pmid'), ('notice_pmcid', 'pmcid'),
                                ('target_id', 'linked_notice_or_target_id'),
                                ('frozen_tier', 'severity_tier')]:
            check(r[field] == m[original], f'{key} {field}')
        first = m['severity_tier'] == 'substantive_data_or_stats'
        check(r['first_47'] == str(int(first)), key)
        check(r['flagged_5'] == str(int(key in FLAGGED)), key)
        check(r['current_scope'] in SCOPE, key)
        check((r['source'] == 'PubMed_title') == (r['current_scope'] == 'no_text'), key)
        check(r['checked_date'] == '2026-12-29' and r['detail'] and r['finding_or_limit'], key)
        check(re.fullmatch('[a-f0-9]{64}', r['source_sha256']), key)
        check(None not in r and None not in r.values(), key)
        link = f"https://pubmed.ncbi.nlm.nih.gov/{m['pmid']}/"
        if key in JOURNALS:
            check(r['source'] == 'journal_notice', key)
            link = JOURNALS[key][1]
        elif r['source'] == 'PMC_body':
            check(m['pmcid'].startswith('PMC'), key)
            link = f"https://pmc.ncbi.nlm.nih.gov/articles/{m['pmcid']}/"
        check(r['notice_url'] == link, key)
        if cache:
            source, text = records[m['pmid']]
            if key in JOURNALS:
                source = 'journal_notice'
                text = (cache / 'errata-2' / JOURNALS[key][0]).read_text(encoding='utf-8')
                check(m['doi'].lower() in text.lower(), key)
            check(source == r['source'] and text, key)
            check(hashlib.sha256(text.encode()).hexdigest() == r['source_sha256'], key)
    check(len({r['notice_pmid'] for r in ledger}) == 440, 'Notice duplicates')
    targets = Counter(r['target_id'] for r in ledger)
    check(targets.pop('') == 2 and Counter(targets.values()) == {1: 424, 2: 7}, 'Target mix')
    check(Counter(r['source'] for r in ledger) == {
        'PMC_body': 234, 'PubMed_abstract': 39, 'journal_notice': 2, 'PubMed_title': 165
    }, 'Source mix')
    pointers = [r for r in ledger if r['detail'] == 'pointer_only']
    check(len(pointers) == 18 and all(
        r['source'] == 'PubMed_abstract' and r['current_scope'] == 'unclear_change'
        for r in pointers), 'Abstract pointers')
    first = [r for r in ledger if r['first_47'] == '1']
    check(len(first) == 47 and {r['source_row_id'] for r in first} & FLAGGED == {'IDX-291'},
          'Review groups')
    report = (HERE / 'README.md').read_text(encoding='utf-8')
    for scope in SCOPE:
        subset = [r for r in ledger if r['current_scope'] == scope]
        n = sum(r['first_47'] == '1' for r in subset)
        lines = [s for s in report.splitlines() if s.startswith(f'| `{scope}` |')]
        check(len(lines) == 1 and lines[0].endswith(f'| {n} | {len(subset)-n} | {len(subset)} |'),
              f'Breakdown mismatch for {scope}')
    links = {r['source_row_id']: r['notice_url'] for r in ledger}
    for key, url in re.findall(r'\[(IDX-\d+)\]\(([^)]+)\)', report):
        check(links[key] == url, f'Report link for {key}')
    print('group', *SCOPE)
    for group, subset in [('first', first), ('others', [r for r in ledger if r['first_47'] == '0']),
                          ('flagged', [r for r in ledger if r['flagged_5'] == '1']), ('all', ledger)]:
        totals = Counter(r['current_scope'] for r in subset)
        print(group, *(totals[k] for k in SCOPE))
    return ledger


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, help='Directory containing errata-1 and errata-2')
    verify(parser.parse_args().cache)
