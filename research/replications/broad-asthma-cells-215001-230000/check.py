"""Check standalone asthma flags in broad records 215001 through 230000."""
import argparse
from collections import Counter
import csv
import hashlib
from math import comb, erfc, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
ADJACENT = {
    12: (77, 184, 10, 28, '0.681'),
    13: (82, 184, 13, 28, '0.999'),
    14: (59, 188, 9, 29, '0.999'),
    16: (28, 187, 5, 29, '0.782'),
    17: (17, 186, 1, 28, '0.479'),
    18: (9, 186, 0, 28, '0.609'),
}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, strict=True))


def tests(a, n, b, m):
    k = a + b
    chi2 = (a*m-b*n)**2 * (n+m) / (n*m*k*(n+m-k))
    weights = [comb(n, x)*comb(m, k-x) for x in range(k+1)]
    fisher = sum(w for w in weights if w <= weights[a]) / sum(weights)
    return erfc(sqrt(chi2/2)), fisher


def possibilities(pct, cap):
    return [(x, n) for n in range(1, cap+1) for x in range(n+1)
            if (2*pct-1)*n <= 200*x < (2*pct+1)*n]


def calculate():
    assert (31+4+46, 187+28+243) == (81, 458)
    assert (round(3100/187, 2), round(400/28, 2)) == (16.58, 14.29)
    pearson, fisher = tests(31, 187, 4, 28)
    assert round(pearson, 6) == .759331 and fisher == 1
    print('Printed counts, Pearson and Fisher', pearson, fisher)
    first, second = possibilities(16, 192), possibilities(15, 30)
    values = [tests(a, n, b, m) for a, n in first for b, m in second]
    assert (len(first), len(second), len(values)) == (185, 4, 740)
    assert round(min(values)[0], 6) == .825561 and all(f == 1 for p, f in values)
    print('Rounded percentages, configurations and minimum Pearson P', len(values), min(values)[0])
    for i, (a, n, b, m, printed) in ADJACENT.items():
        p = tests(a, n, b, m)[1]
        assert (f'{p:.3f}' == printed) == (i in (12, 16, 17))
        assert abs(p - float(printed)) < .00101
        print('Row', i, 'printed and Fisher', printed, p)


def inspect_xml(directory, record):
    name = f"PMC9083481.{record['version']}.xml"
    data = next(directory.rglob(name)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == record['sha256']
    table = ET.fromstring(data).findall('.//table-wrap')[1]
    assert ' '.join(table.findtext('label').split()) == 'Table 1'
    rows = [[' '.join(''.join(cell.itertext()).split()) for cell in tr]
            for tr in table.findall('.//tr')]
    assert '192' in rows[1][0] and '30' in rows[1][1]
    assert rows[14][:5] == ['Asthma', '61/459 (13)', '31/187 (16)', '4/28 (15)', '46/243 (18.9)']
    assert rows[14][-1] == '0.385'
    for i, (a, n, b, m, p) in ADJACENT.items():
        assert rows[i-1][2].split()[0] == f'{a}/{n}'
        assert rows[i-1][3].split()[0] == f'{b}/{m}'
        assert rows[i-1][-1] == p
    return rows[14]


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable consistency checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xml', type=Path, help='Directory containing both versions of PMC9083481')
    parser.add_argument('--out', type=Path, help='Write a new evidence CSV instead of comparing')
    args = parser.parse_args()
    full = HERE.parents[1] / 'fulltext'
    batches = [b for b in read(full/'broad/reviewed.csv') if 215001 <= int(b['first']) <= 230000]
    assert [(int(b['first']), int(b['last'])) for b in batches] == [
        (s+1, s+5000) for s in (215000, 220000, 225000)]
    reviews = []
    for batch in batches:
        rows = read(full/batch['folder']/'adjudications.csv')
        assert len(rows) == int(batch['flags'])
        assert len({r['pmcid'] for r in rows}) == int(batch['flagged_articles'])
        reviews.extend(rows)
    assert len(reviews) == 509 and len({r['pmcid'] for r in reviews}) == 195
    r, = [v for v in reviews if 'asthm' in v['table_heading_and_cell_context'].lower()]
    wheeze, = [v for v in reviews if 'wheez' in v['table_heading_and_cell_context'].lower()]
    assert wheeze['review_id'] == 'BREV220000-147'
    other, = [v for v in read(full/'listed-broad/adjudications.csv') if v['review_id'] == 'LB-0547']
    assert (r['review_id'], r['version'], other['version']) == ('BREV215000-098', '1', '2')
    for v in (r, other):
        assert (v['pmcid'], v['table_num'], v['row_num'], v['col_num']) == ('PMC9083481', '2', '15', '4')
        assert v['flagged_numbers'] == '4|28|15.0' and v['rule'] == 'fraction_percent'
        assert v['verdict'] == 'confirmed_numerical_or_table_error'
    assert r['doi'] == other['doi']
    if args.xml:
        assert inspect_xml(args.xml, r) == inspect_xml(args.xml, other)
    calculate()
    evidence = dict(review_id=r['review_id'], folder=batches[0]['folder'], pmcid=r['pmcid'],
                    version=r['version'], doi=r['doi'], table=r['table_num'], row=r['row_num'],
                    column=r['col_num'], asthma_variable='status',
                    comparison='Clinical or radiological COVID-19 diagnosis with negative RT-PCR',
                    reported=r['flagged_numbers'], recalculation=f'4/28 = {400/28:.4f}%',
                    interpretation='Same baseline cell as LB-0547 in version 2. The intended counts are uncertain.',
                    original_verdict=r['verdict'], sha256=r['sha256'], source_xml_url=r['source_xml_url'])
    combined = [evidence]
    for suffix in ('', '-100001-170000', '-170001-200000', '-200001-215000'):
        prior = read(HERE.parent / ('broad-asthma-cells' + suffix) / 'evidence.csv')
        assert all(v['pmcid'] != r['pmcid'] and v['doi'].lower() != r['doi'].lower() for v in prior)
        combined.extend(prior)
    assert len({v['review_id'] for v in combined}) == 45
    assert len({v['pmcid'] for v in combined}) == 40
    assert Counter(v['original_verdict'].split('_')[0] for v in combined) == dict(confirmed=31, benign=6, parser=8)
    print('45 standalone flags in 40 articles')
    if args.out:
        with args.out.open('x', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(evidence), lineterminator='\n')
            writer.writeheader()
            writer.writerow(evidence)
    else:
        assert read(HERE/'evidence.csv') == [evidence]


if __name__ == '__main__':
    main()
