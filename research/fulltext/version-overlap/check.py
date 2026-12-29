"""Compare published flag keys across two frozen portions of the broader search."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SHIFT = {
    'LB-0009': 'BREV20000-242',
    'LB-0206': 'BREV120000-120',
    'LB-0207': 'BREV120000-121',
    'LB-0208': 'BREV120000-118',
    'LB-0209': 'BREV120000-119',
}
VERDICTS = {
    'confirmed_numerical_or_table_error': 'discrepancy',
    'benign_explanation_weighted_or_denominator_or_rounding': 'plausible',
    'parser_false_positive_column_or_unit_mismatch': 'parser',
    'indeterminate_requires_raw_data_or_source': 'unresolved',
}


def read(path):
    with (ROOT/path).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f, strict=True)


def eligible(rows):
    return [r for r in rows if r['flagged_numbers'] != '[withheld]']


def link():
    listed = []
    for i, r in enumerate(read('listed-broad/adjudications.csv'), 1):
        assert r['review_id'] == f'LB-{i:04}'
        listed.append(r)
        if i == 745:
            break
    broad = []
    end = 0
    for batch in read('broad/reviewed.csv'):
        assert int(batch['first']) == end+1
        end = int(batch['last'])
        rows = list(read(batch['folder']+'/adjudications.csv'))
        assert len(rows) == int(batch['flags'])
        broad.extend(rows)
        if end == 220000:
            break
    assert end == 220000 and len(broad) == 8821 and len(listed) == 745
    first = defaultdict(list)
    for r in eligible(broad):
        assert r['version'] == '1'
        first[r['pmcid']].append(r)
    listed = eligible(listed)
    assert len(listed) == 744 and len({r['pmcid'] for r in listed}) == 316
    links = []
    for r in listed:
        pmc = r['pmcid']
        if pmc not in first:
            continue
        assert int(r['version']) > 1
        key = r['review_id']
        match = [s for s in first[pmc] if all(
            r[k] == s[k] for k in ('table_num', 'col_num', 'rule', 'flagged_numbers'))]
        if key in SHIFT:
            assert len(match) == 1 and match[0]['review_id'] == SHIFT[key]
            assert match[0]['row_num'] != r['row_num']
        else:
            match = [s for s in match if s['row_num'] == r['row_num']]
        assert len(match) == 1, key
        s = match[0]
        links.append((key, s['review_id'], pmc, r['version'], r['row_num'], s['row_num'],
                      VERDICTS[r['verdict']], VERDICTS[s['verdict']]))
    return links


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    pairs = link()
    assert len(pairs) == 228 and len({x[2] for x in pairs}) == 85
    assert len({x[1] for x in pairs}) == 223
    assert all(x[0] != 'LB-0728' for x in pairs)
    repeated = Counter(x[1] for x in pairs)
    assert max(repeated.values()) == 2
    assert Counter((x[2], x[3]) for x in pairs if repeated[x[1]] == 2) == {
        ('PMC9618401', '2'): 4, ('PMC9618401', '3'): 4,
        ('PMC7794051', '2'): 1, ('PMC7794051', '3'): 1,
    }
    assert {x[0] for x in pairs if x[4] != x[5]} == set(SHIFT)
    assert [x[1] for x in pairs if x[0] == 'LB-0547'] == ['BREV215000-098']
    different = [x for x in pairs if x[-2] != x[-1]]
    assert len(different) == 29 and len({x[2] for x in different}) == 8
    if sys.argv[1:] == ['--csv']:
        out = csv.writer(sys.stdout, lineterminator='\n')
        out.writerow(('listed_id', 'broad_id', 'pmcid', 'listed_version', 'listed_row',
                      'broad_row', 'listed_verdict', 'broad_verdict'))
        out.writerows(pairs)
    elif not sys.argv[1:]:
        counts = Counter(x[-2:] for x in pairs)
        print('228 links to 223 first-version flags in 85 papers')
        print('Listed / first version', *VERDICTS.values())
        for k in VERDICTS.values():
            print(k, *(counts[k, v] for v in VERDICTS.values()))
        print('Different classifications by PMCID:', dict(Counter(x[2] for x in different)))
    else:
        raise SystemExit('Usage: check.py [--csv]')
