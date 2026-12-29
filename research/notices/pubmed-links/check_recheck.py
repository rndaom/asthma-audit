"""Validate the separate notice-to-article links from the 35-batch recheck."""
from collections import Counter
import csv
from pathlib import Path


HERE = Path(__file__).resolve().parent
NOTICES = HERE.parent
INVENTORY = NOTICES.parent / 'abstracts/pubmed-recheck'


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def main():
    pages = read(INVENTORY / 'pages.csv')
    assert [int(r['page']) for r in pages] == list(range(35))
    assert sum(int(r['count']) for r in pages) == 6192
    assert sum(int(r['received']) for r in pages) == 6191
    targets = read(INVENTORY / 'abstract_targets.csv')
    assert {r['source_pmid'] for r in targets} == {'42561158'}
    assert len(targets) == len({r['target_doi'] for r in targets}) == 99
    links = read(HERE / 'recheck.csv')
    inventory = [r for r in read(INVENTORY / 'links.csv') if not r['relation'].startswith('Erratum')]
    assert [{k: row[k] for k in ('page', 'pmid', 'relation', 'other_pmid')}
            for row in links] == inventory
    assert Counter(r['relation'] for r in links) == {'RetractionOf': 5, 'ExpressionOfConcernFor': 3}
    assert Counter(r['asthma_scope'] for r in links) == {'adjacent': 7, 'broad': 1}
    assert len({r['pmid'] for r in links}) == len({r['other_pmid'] for r in links}) == 8
    prior = {}
    for path in ('reconciliation/broad_only_part1_audit.csv', 'reconciliation/broad_only_part2_audit.csv',
                 'broad-0300/broad_0300_dispositions.csv', 'broad-0400/broad_0400_dispositions.csv'):
        for r in read(NOTICES / path):
            prior[next(iter(r.values()))] = r
    base = read(HERE / 'links.csv')
    for r in links:
        notice, target = r['pmid'], r['other_pmid']
        old = prior[r['prior']]
        assert notice and target and r['basis'] and old['record_id'] in {notice, target}
        assert old['doi'].lower() == r['notice_doi' if old['record_id'] == notice else 'target_doi']
        if r['relation'] == 'RetractionOf':
            assert r['history'] == 'known_pair'
            assert old['target_or_related_id'].split(':')[-1] == (
                target if old['record_id'] == notice else notice)
        else:
            assert r['history'] == 'known_notice_new_link' and old['record_id'] == notice
            assert not old['target_or_related_id'] and not old['target_or_related_doi']
        reverse = [x for x in base if x['pmid'] == target and x['other_pmid'] == notice]
        assert [x['page'] for x in reverse] == ([r['reverse_page']] if r['reverse_page'] else [])
        for x in reverse:
            assert x['relation'] == 'ExpressionOfConcernIn' and r['relation'] == 'ExpressionOfConcernFor'
            assert (x['source_doi'], x['ref_doi']) == (r['target_doi'], r['notice_doi'])
            assert (x['prior'], x['asthma_scope']) == (r['prior'], r['asthma_scope'])
    assert sum(bool(r['reverse_page']) for r in links) == 2
    print('Verified 8 directed links, including 2 reverse directions from the earlier ledger.')


if __name__ == '__main__':
    main()
