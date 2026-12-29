"""Recheck clinical asthma variables in broad records 170001 through 200000."""
import argparse
from collections import Counter
import csv
import hashlib
from math import erfc, exp, pi, sqrt
from pathlib import Path
import re
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SELECTED = {
    '170000-025': ('covariate', 'Full regression, spine surgery', '0.28|0.08|0.75',
                   'Reversing the sign and allowing for rounding fits the OR, limits and P. The crude comparison does not identify the adjusted effect.'),
    '185000-137': ('status', 'Asthma history in the anaphylaxis cohort', '137|1411|10.2',
                   'Results repeats 10.2%. Neither count can be corrected uniquely from the reported percentage alone.'),
    '190000-128': ('status', 'Mallampati III', '3|78|3.9',
                   'Two-step rounding fits this cell. The four group counts reproduce the overall count and the reported group comparison.'),
    '195000-106': ('status', 'Women using CPAP at follow-up', '10|81|12.4',
                   'Two-step rounding fits. The sex comparison in the CPAP group exceeds the stated multiple-testing threshold.'),
    '195000-151': ('status', 'Experimental group', '0|2|3.3',
                   'The slash separates counts by sex. The percentage uses all 60 participants.'),
    '195000-152': ('status', 'Validation group', '0|2|6.7',
                   'The slash separates counts by sex. The percentage uses all 30 participants.'),
}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, strict=True))


def pearson(groups):
    p = sum(x for x, n in groups) / sum(n for x, n in groups)
    stat = sum((x - n*p)**2 / (n*p*(1-p)) for x, n in groups)
    assert len(groups) in (2, 4)
    prob = erfc(sqrt(stat / 2))
    if len(groups) == 4:
        prob += sqrt(2*stat/pi)*exp(-stat/2)
    return stat, prob


def compute():
    b, se = -.284, .080
    odds = exp(b)
    lo, hi = exp(b-1.96*se), exp(b+1.96*se)
    prob = erfc(abs(b/se)/sqrt(2))
    assert [round(z, 2) for z in (odds, lo, hi)] == [.75, .64, .88] and round(prob, 4) == .0004
    print('Negative coefficient example', odds, lo, hi, prob)
    print('Crude odds ratio', 358*(154482-14019)/(14019*(3182-358)))
    assert [n for n in range(137, 1807) if round(13700/n, 1) == 10.2] == list(range(1337, 1350))
    assert [x for x in range(1412) if round(100*x/1411, 1) == 10.2] == [144]
    for groups, printed in [
        ([(6, 69), (3, 57), (3, 78), (28, 289)], .32),
        ([(35, 650), (10, 81)], .01),
        ([(8, 179), (5, 47)], .11),
        ([(45, 731), (13, 226)], .82),
    ]:
        stat, prob = pearson(groups)
        assert round(prob, 2) == printed
        print(groups, 'Pearson chi-square and P', stat, prob)
    return {
        '170000-025': f'exp(0.28) = {exp(.28):.5f}. For B = -0.284, exp(B) = {odds:.5f}.',
        '185000-137': f'137/1411 = {13700/1411:.4f}%',
        '190000-128': f'3/78 = {300/78:.4f}% → 3.85% → 3.9%',
        '195000-106': f'10/81 = {1000/81:.4f}% → 12.35% → 12.4%',
        '195000-151': f'(0+2)/60 = {200/60:.4f}%',
        '195000-152': f'(0+2)/30 = {200/30:.4f}%',
    }


def inspect_xml(directory, row):
    data = next(directory.rglob(row['pmcid'] + '.' + row['version'] + '.xml')).read_bytes()
    assert hashlib.sha256(data).hexdigest() == row['sha256']
    table = ET.fromstring(data).findall('.//table-wrap')[int(row['table_num'])-1]
    tr = table.findall('.//tr')[int(row['row_num'])-1]
    assert 'asthma' in ''.join(tr[0].itertext()).lower()
    def numbers(cell):
        value = ''.join(cell.itertext()).replace('−', '-').replace(',', '')
        return re.findall(r'-?[0-9]+(?:[.][0-9]+)?', value)

    col = int(row['col_num']) - 1
    if row['rule'] == 'beta_exp':
        observed = [numbers(tr[j])[0] for j in (1, 2, col)]
        assert numbers(tr[3]) == ['0.0004'] and numbers(tr[col])[1:] == ['0.64', '0.88']
    else:
        observed = numbers(tr[col])
    assert observed == row['flagged_numbers'].split('|')



def main():
    if not __debug__:
        raise SystemExit("Run without -O to enable the consistency checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xml', type=Path, help='Optional directory of versioned article XML files')
    parser.add_argument('--out', type=Path, help='Write a new evidence CSV instead of comparing')
    args = parser.parse_args()
    full = HERE.parents[1] / 'fulltext'
    batches = [r for r in read(full / 'broad/reviewed.csv') if 170001 <= int(r['first']) <= 200000]
    assert [(int(r['first']), int(r['last'])) for r in batches] == [
        (n+1, n+5000) for n in range(170000, 200000, 5000)]
    calculations = compute()
    evidence = []
    articles = set()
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
            if key not in SELECTED:
                continue
            role, contrast, numbers, interpretation = SELECTED[key]
            assert numbers == r['flagged_numbers'], key
            if args.xml:
                inspect_xml(args.xml, r)
            evidence.append(dict(review_id=r['review_id'], folder=folder, pmcid=r['pmcid'],
                                 version=r['version'], doi=r['doi'], table=r['table_num'],
                                 row=r['row_num'], column=r['col_num'], asthma_variable=role,
                                 comparison=contrast, reported=numbers, recalculation=calculations[key],
                                 interpretation=interpretation, original_verdict=r['verdict'],
                                 sha256=r['sha256'], source_xml_url=r['source_xml_url']))
    assert (count, len(articles)) == (986, 341)
    assert [r['review_id'][4:] for r in evidence] == list(SELECTED)
    assert len({r['pmcid'] for r in evidence}) == 5
    first = read(HERE.parent / 'broad-asthma-cells/evidence.csv')
    first += read(HERE.parent / 'broad-asthma-cells-100001-170000/evidence.csv')
    for key in ('pmcid', 'doi'):
        assert not {r[key].lower() for r in first} & {r[key].lower() for r in evidence}
    print(count, 'flags from', len(articles), 'articles')
    print(Counter(r['original_verdict'] for r in evidence))
    if args.out:
        with args.out.open('x', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(evidence[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(evidence)
    else:
        assert read(HERE / 'evidence.csv') == evidence


if __name__ == '__main__':
    main()
