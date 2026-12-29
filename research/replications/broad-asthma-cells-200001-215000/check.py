"""Check standalone asthma percentages in broad records 200001 through 215000."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, ROUND_HALF_UP
import hashlib
from math import comb
from pathlib import Path
import re
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SELECTED = {
    '200000-010': ('Bivalirudin group', '1|23|4.4',
                   'Half-up rounding to 4.35% and then to 4.4% fits.'),
    '200000-031': ('Maternal age below 20 years', '10|29|15.9',
                   'The printed counts against 29/154 reproduce the reported P of 0.08 by a two-sided Fisher test.'),
    '200000-089': ('Probiotic arm, all reported asthma', '23|171|11.9',
                   'The displayed fraction does not yield the percentage. The denominator interpretation remains uncertain.'),
    '200000-090': ('Placebo arm, all reported asthma', '20|179|10.0',
                   'The displayed fraction does not yield the percentage. The denominator interpretation remains uncertain.'),
    '210000-105': ('First group in aggregate Table 5', '1|17|7.0',
                   'Whole-percent rounding gives 6%, as in row 22. Against 0/12, two-sided Fisher P = 1 agrees with the table.'),
}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, strict=True))


def fisher(a, n, b, m):
    weights = [comb(n, i) * comb(m, a+b-i) for i in range(min(n, a+b)+1)
               if a+b-i <= m]
    observed = comb(n, a) * comb(m, b)
    return sum(x for x in weights if x <= observed) / sum(weights)


def compute():
    pct = Decimal(100)/23
    assert pct.quantize(Decimal('.01'), ROUND_HALF_UP).quantize(Decimal('.1'), ROUND_HALF_UP) == Decimal('4.4')
    assert all(round(100*x/29, 1) != 15.9 for x in range(30))
    assert round(100/17) == 6
    assert round(fisher(10, 29, 29, 154), 2) == .08
    assert fisher(1, 17, 0, 12) == 1
    print('Two-sided Fisher P', fisher(10, 29, 29, 154), fisher(1, 17, 0, 12))


def inspect_xml(directory, row):
    path = next(directory.rglob(row['pmcid'] + '.' + row['version'] + '.xml'))
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == row['sha256']
    index = int(row['table_num']) - 1
    if row['pmcid'] == 'PMC7708101':
        assert index == 4
        start = list(re.finditer(br'<table-wrap(?=[\s>])', data))[index].start()
        end = data.index(b'</table-wrap>', start) + len(b'</table-wrap>')
        table = ET.fromstring(data[start:end])
        assert table.findtext('label') == 'Table 5'
    else:
        table = ET.fromstring(data).findall('.//table-wrap')[index]
    rows = table.findall('.//tr')
    tr = rows[int(row['row_num'])-1]
    assert 'asthma' in ''.join(tr[0].itertext()).lower()

    def numbers(cell):
        return [Decimal(x) for x in re.findall(r'[0-9]+(?:[.][0-9]+)?', ''.join(cell.itertext()))]

    assert numbers(tr[int(row['col_num'])-1]) == list(map(Decimal, row['flagged_numbers'].split('|')))
    if row['pmcid'] == 'PMC6305379':
        assert numbers(tr[2])[:2] == [29, 154] and numbers(tr[3]) == [Decimal('.08')]
    if row['pmcid'] == 'PMC7708101':
        assert numbers(rows[21][1]) == [1, 17, 6]
        assert numbers(tr[2]) == [0, 12, 0] and numbers(tr[3]) == [1]


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable the consistency checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xml', type=Path, help='Optional directory of versioned article XML files')
    parser.add_argument('--out', type=Path, help='Write a new evidence CSV instead of comparing')
    args = parser.parse_args()
    full = HERE.parents[1] / 'fulltext'
    batches = [r for r in read(full / 'broad/reviewed.csv') if 200001 <= int(r['first']) <= 215000]
    assert [(int(r['first']), int(r['last'])) for r in batches] == [
        (n+1, n+5000) for n in range(200000, 215000, 5000)]
    compute()
    evidence = []
    articles = set()
    named = set()
    count = 0
    for batch in batches:
        folder = batch['folder']
        rows = read(full / folder / 'adjudications.csv')
        assert len(rows) == int(batch['flags'])
        assert len({r['pmcid'] for r in rows}) == int(batch['flagged_articles'])
        for r in rows:
            count += 1
            articles.add(r['pmcid'])
            key = r['review_id'].removeprefix('BREV')
            if 'asthm' in r['table_heading_and_cell_context'].lower():
                named.add(key)
            if key not in SELECTED:
                continue
            contrast, numbers, interpretation = SELECTED[key]
            assert numbers == r['flagged_numbers'] and r['rule'] == 'fraction_percent'
            if args.xml:
                inspect_xml(args.xml, r)
            n, d, _ = numbers.split('|')
            evidence.append(dict(review_id=r['review_id'], folder=folder, pmcid=r['pmcid'],
                                 version=r['version'], doi=r['doi'], table=r['table_num'],
                                 row=r['row_num'], column=r['col_num'], asthma_variable='status',
                                 comparison=contrast, reported=numbers,
                                 recalculation=f'{n}/{d} = {100*int(n)/int(d):.4f}%',
                                 interpretation=interpretation, original_verdict=r['verdict'],
                                 sha256=r['sha256'], source_xml_url=r['source_xml_url']))
    assert (count, len(articles)) == (671, 190)
    assert named == set(SELECTED) | {'205000-165'}
    assert [r['review_id'][4:] for r in evidence] == list(SELECTED)
    assert len({r['pmcid'] for r in evidence}) == 4
    prior = []
    for suffix in ('', '-100001-170000', '-170001-200000'):
        prior.extend(read(HERE.parent / ('broad-asthma-cells' + suffix) / 'evidence.csv'))
    for key in ('pmcid', 'doi'):
        assert not {r[key].lower() for r in prior} & {r[key].lower() for r in evidence}
    print(count, 'flags from', len(articles), 'articles')
    for group in (evidence, prior + evidence):
        print(len(group), 'cells in', len({r['pmcid'] for r in group}), 'articles')
        print(Counter(r['original_verdict'] for r in group))
    if args.out:
        with args.out.open('x', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(evidence[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(evidence)
    else:
        assert read(HERE / 'evidence.csv') == evidence


if __name__ == '__main__':
    main()
