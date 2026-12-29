"""Check standalone asthma flags in broad records 230001 through 245000."""
import argparse
from collections import Counter
import csv
import hashlib
from math import comb, exp, prod
from pathlib import Path
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
GROUPS = ('Conventional asphalt workers', 'CRM asphalt workers', 'Controls')
SIZES = (116, 51, 100)
MISSING = (2, 7, 0)


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, strict=True))


def inspect_xml(directory, digest):
    data = next(directory.rglob('PMC6035487.1.xml')).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    table = ET.fromstring(data).find('.//table-wrap')
    assert table.findtext('label') == 'Table 1'
    rows = [[' '.join(''.join(cell.itertext()).split()) for cell in tr]
            for tr in table.findall('.//tr')]
    assert rows[0][1:4] == [f'{g} (n={n})' for g, n in zip(GROUPS, SIZES)]
    assert rows[5] == ['Diagnosed asthma (no/yes, %)†', '106/8 (7)', '41/3 (7)', '87/13 (13)', '0.27']
    foot = ' '.join(''.join(table.find('table-wrap-foot').itertext()).split())
    assert 'Two conventional asphalt workers and seven CRM asphalt workers did not report' in foot
    assert 'χ2 test or Fisher' in foot


def calculate(counts, sizes):
    cases, total = sum(counts), sum(sizes)
    rate = cases / total
    chi2 = sum((x-n*rate)**2 / (n*rate*(1-rate)) for x, n in zip(counts, sizes))
    pearson = exp(-chi2/2)  # Two degrees of freedom
    observed = prod(comb(n, x) for n, x in zip(sizes, counts))
    mass = tail = 0
    for a in range(cases+1):
        for b in range(cases+1-a):
            cells = (a, b, cases-a-b)
            weight = prod(comb(n, x) for n, x in zip(sizes, cells))
            mass += weight
            if weight <= observed:
                tail += weight
    assert mass == comb(total, cases)
    assert round(chi2, 6) == 2.647754 and round(pearson, 6) == .266102
    assert round(tail/mass, 6) == .316628
    print('Pearson statistic, asymptotic P and exact P', chi2, pearson, tail/mass)


def main():
    if not __debug__:
        raise SystemExit('Run without -O to enable consistency checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xml', type=Path, help='Directory containing PMC6035487.1.xml')
    parser.add_argument('--out', type=Path, help='Write a new evidence CSV instead of comparing')
    args = parser.parse_args()
    full = HERE.parents[1] / 'fulltext'
    batches = [b for b in read(full/'broad/reviewed.csv') if 230001 <= int(b['first']) <= 245000]
    assert [(int(b['first']), int(b['last'])) for b in batches] == [
        (s+1, s+5000) for s in (230000, 235000, 240000)]
    reviews = []
    for batch in batches:
        rows = read(full/batch['folder']/'adjudications.csv')
        assert len(rows) == int(batch['flags'])
        assert len({r['pmcid'] for r in rows}) == int(batch['flagged_articles'])
        reviews.extend(rows)
    assert len(reviews) == 339 and len({r['pmcid'] for r in reviews}) == 150
    usable = [r for r in reviews if r['flagged_numbers'] != '[withheld]']
    assert len(usable) == 338
    matches = [r for r in usable if 'asthm' in r['table_heading_and_cell_context'].lower()]
    assert [r['review_id'] for r in matches] == [
        'BREV230000-028', 'BREV230000-064', 'BREV240000-066', 'BREV240000-067', 'BREV240000-068']
    assert 'Asthma/COPD' in matches[0]['table_heading_and_cell_context']
    assert 'Relative with asthma' in matches[1]['table_heading_and_cell_context']
    asthma = matches[2:]
    assert len({r['sha256'] for r in asthma}) == 1
    if args.xml:
        inspect_xml(args.xml, asthma[0]['sha256'])
    evidence, counts, sizes = [], [], []
    for i, r in enumerate(asthma):
        assert (r['pmcid'], r['version'], r['table_num'], r['row_num'], r['col_num']) == (
            'PMC6035487', '1', '1', '6', str(i+2))
        assert 'Diagnosed asthma (no/yes' in r['table_heading_and_cell_context']
        assert r['flagged_numbers'] == ('106|8|7.0', '41|3|7.0', '87|13|13.0')[i]
        assert r['rule'] == 'fraction_percent' and r['affects_conclusion'] == 'no'
        assert r['verdict'] == 'parser_false_positive_column_or_unit_mismatch'
        no, yes, pct = r['flagged_numbers'].split('|')
        n = int(no) + int(yes)
        counts.append(int(yes))
        sizes.append(n)
        value = 100*int(yes)/n
        assert n == SIZES[i]-MISSING[i] and round(value) == float(pct)
        evidence.append(dict(review_id=r['review_id'], folder=batches[-1]['folder'], pmcid=r['pmcid'],
                             version=r['version'], doi=r['doi'], table=r['table_num'], row=r['row_num'],
                             column=r['col_num'], asthma_variable='status', comparison=GROUPS[i],
                             reported=r['flagged_numbers'], recalculation=f'{yes}/{n} = {value:.4f}%',
                             interpretation='The slash separates no and yes counts. Both contribute to the denominator.',
                             original_verdict=r['verdict'], sha256=r['sha256'], source_xml_url=r['source_xml_url']))
    calculate(counts, sizes)
    combined = evidence.copy()
    for suffix in ('', '-100001-170000', '-170001-200000', '-200001-215000', '-215001-230000'):
        prior = read(HERE.parent / ('broad-asthma-cells' + suffix) / 'evidence.csv')
        assert all(v['pmcid'] != asthma[0]['pmcid'] and v['doi'].lower() != asthma[0]['doi'].lower() for v in prior)
        combined.extend(prior)
    assert len(combined) == len({v['review_id'] for v in combined}) == 48
    assert len({v['pmcid'] for v in combined}) == 41
    assert Counter(v['original_verdict'].split('_')[0] for v in combined) == dict(confirmed=31, benign=6, parser=11)
    print('48 standalone flags in 41 articles')
    if args.out:
        with args.out.open('x', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(evidence[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(evidence)
    else:
        assert read(HERE/'evidence.csv') == evidence


if __name__ == '__main__':
    main()
