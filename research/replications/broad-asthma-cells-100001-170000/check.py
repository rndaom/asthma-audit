"""Replay the selected asthma comparisons in broad records 100001 through 170000."""
import argparse
from collections import Counter
import csv
import hashlib
from math import comb, erfc, exp, lgamma, pi, prod, sqrt
from pathlib import Path
from statistics import NormalDist
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
SELECTED = {
    '130000-016': ('covariate', '30-day mortality by asthma history', '0.88|0.81|0.94|0.41',
                   'A hypothetical survival risk ratio can approximate the figures. This does not establish the printed mortality odds ratio.'),
    '135000-124': ('status', 'Age 65 years or older', '135|30370|4.4',
                   'The column heading gives 3070. That denominator reproduces 4.4% and the comparison P, but these rounded figures alone do not determine it.'),
    '135000-145': ('status', 'Previously reported group I cases', '1|17|7.0',
                   'The earlier source also prints 7%. The pooled counts give 1/24 versus 1/15 and reproduce the reported Fisher P.'),
    '140000-130': ('status', 'Fibromyalgia group', '12|37|24.5',
                   'The two counts mean yes and no, giving 12/49. The percentage agrees with the source.'),
    '150000-253': ('status', 'Vaccinated and unvaccinated groups', '1.021',
                   'The printed P exceeds one. Marginal counts of 3 and 5 out of 39 per group cannot identify the matched pairs.'),
    '160000-067': ('status', 'All tuberculosis cases', '44|8957|0.51',
                   'Four body mass index strata sum to 44 of 8957. The text compares the strata using their own percentages.'),
    '160000-104': ('status', 'High ratio subgroup', '8|51|11.9',
                   'The three subgroup counts sum to the 12/112 in Table 1. Their comparison remains nonsignificant at 0.05.'),
    '160000-149': ('status', 'Survivors', '0|49|2.0',
                   'One of 49 would round to 2.0%. The smaller subgroup in Table 3 cannot resolve the count for all survivors.'),
    '165000-138': ('covariate', 'Asthma term in the survival analysis', '-0.029|0.019|-1.669',
                   'The reported statistic exceeds the absolute ratio allowed by rounding. The statistic gives P = 0.096 with 608 degrees of freedom as an illustration.'),
}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, strict=True))


def pearson(x, n, y, m):
    stat = (n + m) * (x*m - y*n)**2 / (n*m*(x+y)*(n+m-x-y))
    return stat, erfc(sqrt(stat / 2))


def exact(groups):
    """Two-sided conditional probability, summing weights no larger than observed."""
    total = sum(x for x, n in groups)
    observed = prod(comb(n, x) for x, n in groups)

    def weight(j, left, value):
        n = groups[j][1]
        if j == len(groups) - 1:
            if left > n:
                return 0
            result = value * comb(n, left)
            return result if result <= observed else 0
        return sum(weight(j+1, left-i, value*comb(n, i)) for i in range(min(n, left)+1))

    return weight(0, total, 1) / comb(sum(n for x, n in groups), total)


def two_sided_t(t, df):
    """Integrate the Student density by Simpson's rule for the sensitivity example."""
    h = t/400
    c = exp(lgamma((df+1)/2) - lgamma(df/2)) / sqrt(df*pi)
    mass = sum((1 if j in (0, 400) else 2 if j % 2 == 0 else 4)
               * (1 + (j*h)**2/df)**(-(df+1)/2) for j in range(401))
    return 1 - 2*c*h*mass/3


def compute():
    odds = [x*(81+x) / ((5-x)*(11-x)) for x in range(5)] + [float('inf')]
    assert all(round(value, 2) != .88 for value in odds)
    assert all(round(1/value, 2) != .88 for value in odds if value)
    print('Crude mortality odds ratios for zero to five deaths among five cases', odds)
    survival = 81 / 92
    delta = NormalDist().inv_cdf(.975) * sqrt(1/81 - 1/92)
    print('Hypothetical survival ratio and limits', survival, survival*exp(-delta), survival*exp(delta))
    print('Hypothetical mortality comparison', pearson(0, 5, 11, 92))
    possible = [m for m in range(135, 3071)
                if round(13500/m, 1) == 4.4 and round(pearson(167, 2676, 135, m)[1], 3) == .002]
    assert possible == list(range(3036, 3071))
    print('Age comparison at header denominator', pearson(167, 2676, 135, 3070))
    print('Pooled groups, exact P', exact([(1, 24), (1, 15)]))
    paired = []
    for overlap in range(4):
        discordant = 8 - 2*overlap
        paired.append(2*sum(comb(discordant, j) for j in range(4-overlap))/2**discordant)
    print('Possible two-sided exact McNemar P values for 39 complete pairs', paired)
    print('BMI comparisons, Pearson then two exact tests', pearson(24, 6417, 18, 2121)[1],
          exact([(24, 6417), (2, 373)]), exact([(24, 6417), (0, 46)]))
    groups = [(8, 51), (4, 47), (0, 14)]
    p = 12/112
    chi = sum((x - n*p)**2 / (n*p*(1-p)) for x, n in groups)
    print('Three subgroups, Pearson and exact P', exp(-chi/2), exact(groups))
    print('Table 1 chi-square P from printed statistic', erfc(sqrt(2.964/2)))
    print('Table 1 asthma counts, assumed margins', pearson(8, 327, 21, 294))
    print('Table 3 maximum rounded absolute coefficient/SE', .0295/.0185)
    print('Table 1 alternative margins from arrival categories', pearson(8, 316, 21, 305))
    print('Table 3 sensitivity example at 608 df', two_sided_t(1.669, 608))
    return {
        '130000-016': f'If no deaths among five with asthma, survival ratio (81/92)/(5/5) = {survival:.4f}',
        '135000-124': f'135/30370 = {13500/30370:.4f}%. With 3070, {13500/3070:.4f}%.',
        '135000-145': f'1/17 = {100/17:.4f}%',
        '140000-130': f'12/(12+37) = {1200/49:.4f}%',
        '150000-253': f'If matched one to one, exact McNemar P ranges from {min(paired):.4f} to {max(paired):.4f}',
        '160000-067': f'44/8957 = {4400/8957:.4f}%',
        '160000-104': f'8/51 = {800/51:.4f}%',
        '160000-149': '0/49 = 0%',
        '165000-138': f'B/SE = {-0.029/0.019:.4f}',
    }


def inspect_xml(directory, row):
    data = next(directory.rglob(row['pmcid'] + '.' + row['version'] + '.xml')).read_bytes()
    assert hashlib.sha256(data).hexdigest() == row['sha256']
    table = ET.fromstring(data).findall('.//table-wrap')[int(row['table_num'])-1]
    tr = table.findall('.//tr')[int(row['row_num'])-1]
    assert 'asthma' in ''.join(tr[0].itertext()).lower()
    value = ''.join(tr[int(row['col_num'])-1].itertext()).replace('−', '-').replace(',', '')
    assert row['flagged_numbers'].split('|')[-1 if row['rule'] == 'beta_stat' else 0] in value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--xml', type=Path, help='Optional directory of versioned article XML files')
    parser.add_argument('--out', type=Path, help='Write a new evidence CSV instead of comparing')
    args = parser.parse_args()
    full = HERE.parents[1] / 'fulltext'
    batches = [r for r in read(full / 'broad/reviewed.csv') if 100001 <= int(r['first']) <= 170000]
    assert [(int(r['first']), int(r['last'])) for r in batches] == [
        (n+1, n+5000) for n in range(100000, 170000, 5000)]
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
    assert (count, len(articles)) == (3137, 974)
    assert [r['review_id'][4:] for r in evidence] == list(SELECTED)
    assert len({r['pmcid'] for r in evidence}) == 9
    first = read(HERE.parent / 'broad-asthma-cells/evidence.csv')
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
