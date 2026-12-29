"""Compare directed links with the published inventory and check prior identifiers."""
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTICES = HERE.parent
INVENTORY = NOTICES.parent / 'abstracts/pubmed-coverage'
PAGES = 2072
SOURCES = [
    'master_notices_audit.csv',
    'reconciliation/broad_only_part1_audit.csv',
    'extension/extension_dispositions.csv',
    'extension-next/extension_next_dispositions.csv',
    'broad-0250/broad_0250_dispositions.csv',
    'broad-0300/broad_0300_dispositions.csv',
    'broad-0400/broad_0400_dispositions.csv',
    'broad-0500/broad_0500_dispositions.csv',
]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f, strict=True)


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def main():
    pages = [int(r['page']) for r in read(INVENTORY / 'pages.csv')]
    check(pages[:PAGES] == list(range(PAGES)), 'incomplete inventory')
    wanted = [r for r in read(INVENTORY / 'links.csv')
              if int(r['page']) < PAGES and not r['relation'].startswith('Erratum')]
    links = list(read(HERE / 'links.csv'))
    check([{k: r[k] for k in ('page', 'pmid', 'relation', 'other_pmid')} for r in links]
          == wanted, 'directed inventory differs')
    earlier = {}
    for path in SOURCES:
        for r in read(NOTICES / path):
            earlier[next(iter(r.values()))] = r.get('record_id', r.get('pmid'))
    withdrawn = {'RW' + r['rw_id']: r for r in
                 read(NOTICES.parent / 'discovery/withdrawn/complete/matches.csv')}
    pairs = {(r['original_pmid'], r['notice_pmid']) for r in withdrawn.values()}
    actions = {}
    for r in links:
        key = r['pmid']
        target, notice = key, r['other_pmid']
        if r['relation'].startswith('RetractedandRepublished'):
            earlier_pair = withdrawn[r['prior']]
            target = earlier_pair['original_pmid'].removeprefix('MED:')
            notice = earlier_pair['notice_pmid'].removeprefix('MED:')
            check({target, notice} == {key, r['other_pmid']}, key)
        elif not r['relation'].endswith('In'):
            target, notice = notice, target
        check((target, notice) == (r['target'], r['notice']), key)
        kind = r['relation'].removesuffix('In').removesuffix('Of').removesuffix('For').removesuffix('From')
        action = (kind, target, notice)
        verdict = (r['history'], r['asthma_scope'])
        check(actions.setdefault(action, verdict) == verdict, key)
        check(r['asthma_scope'] in {'direct', 'incidental', 'adjacent', 'broad'} and r['basis'], key)
        check(r['history'] in {'candidate_addition', 'known_pair', 'known_notice_new_link',
                                'known_action_unkeyed'}, key)
        check(bool(r['prior']) == (r['history'] != 'candidate_addition'), key)
        check(bool(r['other_pmid']) == (r['history'] != 'known_action_unkeyed'), key)
        if not r['other_pmid']:
            if notice == '24804334':
                check(r['ref_doi'] == '10.1179/1077352514z.000000000141' and not target, key)
            else:
                check(r['ref_doi'] and r['source_doi'] == r['ref_doi'], key)
        if r['history'] == 'candidate_addition':
            check(not {target, notice}.intersection(earlier.values()), key)
            check(('MED:' + target, 'MED:' + notice) not in pairs, key)
        for code in filter(None, r['prior'].split('|')):
            if code.startswith('RW'):
                old = withdrawn[code]
                check(old['original_pmid'] == 'MED:' + target, code)
                check(old['notice_pmid'] == 'MED:' + (notice or target), code)
                check(old['event'] == ('Expression of concern' if r['relation'].startswith(
                    'ExpressionOfConcern') else 'Retraction'), code)
            else:
                check(earlier[code] in {target, notice} - {''}, code)
    additions = [r for r in links if r['history'] == 'candidate_addition']
    check(all(r['relation'] == 'ExpressionOfConcernIn' for r in additions),
          'check the type and direction of additions')
    print('New links, targets, notices', len(additions), len({r['target'] for r in additions}),
          len({r['notice'] for r in additions}))
    print('Links beyond the first direction', len(links) - len(actions))
    print('Identified notice PMIDs', len({n for _, _, n in actions if n}))
    print('Distinct actions with both keys', sum(bool(t and n) for _, t, n in actions))
    print(PAGES, 'pages,', len(links), 'directed links,',
          len({r['target'] for r in links if r['target']}), 'identified targets')
    for field in ('relation', 'history', 'asthma_scope'):
        print(field, dict(Counter(r[field] for r in links)))


if __name__ == '__main__':
    main()
