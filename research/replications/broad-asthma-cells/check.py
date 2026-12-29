"""Index the asthma variables in the first 100,000 broad screening records."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from math import comb, erfc, exp, log, sqrt
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
FULL = ROOT.parents[1] / 'fulltext'
# Review key, variable role, group or contrast, interpretation after checking context.
SELECTED = {
    '0000-188': ('status', 'GCRS1, no asthma', 'The 109 yes and 74 no counts leave 20 of 203 unaccounted for. A count of 94 would complete the group and give 46.3%.'),
    '5000-192': ('status', 'Underlying asthma', 'The fraction rounds to 4.3% at one decimal.'),
    '10000-013': ('status', 'Physician diagnosis, atopic group', 'Table 2 also gives five cases across the three atopic subgroups.'),
    '10000-063': ('outcome', 'Moderate versus low exposure', 'The coefficient and SE imply a smaller Wald P. The separate pollution analysis also bounds the SE using 208 cases.'),
    '10000-104': ('status', 'Step 1 participants', 'Nearest-integer rounding gives 56%. Rounding upward would give 57%.'),
    '15000-069': ('covariate', 'Fatigue by asthma status', 'The OR exceeds the upper limit. The separate dyspnea estimate is a different comparison.'),
    '15000-092': ('status', 'Type 2 low group', 'Table 1 gives 25 cases overall, consistent with 10 plus 15 in Table 3.'),
    '25000-128': ('status', 'SPC plus dual light', 'The slash separates yes and no counts.'),
    '25000-129': ('status', 'SPC alone', 'The slash separates yes and no counts.'),
    '30000-124': ('family history', 'Two groups of 15', 'Binary counts make the t screen inconclusive. Standard Pearson and Fisher tests also fail to reproduce the reported P.'),
    '35000-010': ('covariate', 'Testing positive, adjusted OR', 'The results repeat the table. Exponentiation gives 0.279 at three decimals.'),
    '35000-011': ('covariate', 'Testing positive, adjusted P', 'The interval implies a larger log SE. Both P values remain below 0.05.'),
    '35000-076': ('status', 'Conventional treatment', 'The two counts sum to the group size of 28.'),
    '40000-011': ('status', 'All patients', 'Rounding first to 3.5% and then to a whole percent can give 4%.'),
    '40000-088': ('covariate', 'Asthma history and alpha-1 antitrypsin testing', 'The adjusted OR exceeds its upper limit. Table 2 gives a separate crude comparison.'),
    '55000-026': ('status', 'Refractory reflux, methane negative', 'Table 1 and the Table 7 Pearson test support the count of two.'),
    '60000-085': ('covariate', 'Multivariable odds ratio', 'A coefficient of -1.130 would fit the reported OR, Wald statistic and P.'),
    '60000-086': ('covariate', 'Multivariable Wald test', 'The same possible coefficient change would reproduce P near 0.105. The original coefficient remains unknown.'),
    '60000-130': ('covariate', 'Influenza non-vaccination, crude OR', 'The limits descend and both exceed the estimate. The adjusted result uses a separate interval.'),
    '65000-016': ('family history', 'Active surveillance cohort', 'Rounding to 24.5% and then to a whole percent can give 25%.'),
    '65000-193': ('status', 'Rehabilitation cohort', 'The counts sum to 29. Using all 29 reproduces the percentage.'),
    '70000-145': ('status', 'Women with COPD', 'The header denominator gives 24.8%. The comparison with 198 of 1251 men remains below 0.001 by Pearson test.'),
    '80000-011': ('status', 'Overall population', 'Subgroups sum to four cases in 93 people, consistent with the printed fraction.'),
    '85000-104': ('mortality', 'Attributable asthma deaths, both sexes', 'Rounded estimates can conceal fractional counts. The percentage is possible before rounding.'),
}
SPLITS = {'25000-128', '25000-129', '35000-076', '65000-193'}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f, strict=True)


def selected(cache):
    counts = Counter()
    seen = set()
    papers = set()
    current = tables = None
    for batch in read(FULL / 'broad/reviewed.csv'):
        if int(batch['last']) > 100000:
            break
        folder = FULL / batch['folder']
        for row in read(folder / 'adjudications.csv'):
            name = row['review_id']
            if name in seen:
                raise ValueError('Duplicate review key')
            seen.add(name)
            papers.add(row['pmcid'])
            key = name.removeprefix('BREV')
            if cache:
                if current != row['sha256']:
                    paths = (folder / 'scratch').rglob(row['pmcid'] + '*.xml')
                    source = next((p for p in paths if sha256(p.read_bytes()).hexdigest() == row['sha256']), None)
                    if source is None:
                        raise ValueError(f'Missing matching XML for {name}')
                    current = row['sha256']
                    tables = ET.parse(source).findall('.//table-wrap')
                table = tables[int(row['table_num'])-1]
                if key in SELECTED:
                    tr = table.findall('.//tr')[int(row['row_num'])-1]
                    if 'asthm' not in ''.join(table.itertext()).lower() or len(tr) < int(row['col_num']):
                        raise ValueError(f'Check table location at {name}')
            if key not in SELECTED:
                continue
            counts[key] += 1
            yield key, row, folder.name
    if len(seen) != 3852 or len(papers) != 1114 or counts != Counter(SELECTED.keys()):
        raise ValueError('Review population or selected keys changed')


def calculate(key, row):
    a, b, c = map(float, row['flagged_numbers'].split('|')[:3])
    rule = row['rule']
    if key == '30000-124':
        return f'Statistic {a:g}, P {b:g}', f'Two-sided t lower bound {erfc((a+0.0005)/sqrt(2)):.4f}'
    if rule == 'fraction_percent':
        d = a+b if key in SPLITS else b
        return f'{a:g}/{b:g} ({c:g}%)', f'{a:g}/{d:g} = {100*a/d:.4f}%'
    if rule == 'beta_exp':
        return f'B {a:g}, OR {c:g}', f'exp(B) = {exp(a):.8g}'
    if rule == 'beta_wald_p':
        return f'B {a:g}, SE {b:g}, P {c:g}', f'Normal P = {erfc(abs(a/b)/sqrt(2)):.6g}'
    if rule in ('ci_reversed', 'ci_outside'):
        if not (b > c or a > c):
            raise ValueError(f'Recheck interval at {key}')
        issue = 'Descending limits' if b > c else 'Estimate exceeds upper limit'
        return f'OR {a:g} ({b:g} to {c:g})', issue
    raise ValueError(key)


def pearson(a, n, b, m):
    chi = (n+m) * (a*m - b*n)**2 / (n*m*(a+b)*(n+m-a-b))
    return erfc(sqrt(chi/2))


def fisher(a, n, b, m):
    total = a+b
    mass = {k: comb(n, k)*comb(m, total-k)
            for k in range(max(0, total-m), min(n, total)+1)}
    return sum(w for w in mass.values() if w <= mass[a]) / comb(n+m, total)


def sensitivity():
    # PMC11492410 Table 1, one and two family histories among 15 per group.
    print('Family history, Pearson and two-sided Fisher', pearson(1, 15, 2, 15), fisher(1, 15, 2, 15))
    print('Reflux, counts 4 and 2 versus 4 and 4', pearson(4, 42, 2, 40), pearson(4, 42, 4, 40))
    print('Asthma in women versus men with COPD', pearson(197, 795, 198, 1251))
    print('Testing positive, SE implied by limits', log(0.627/0.122)/3.92)
    print('Mortality percentage range', 100*3.5/486.5, 100*4.5/485.5)
    print('Alternative coefficient, OR, Wald and P', exp(-1.130), (1.130/0.697)**2,
          erfc(1.130/0.697/sqrt(2)))
    # PMC12552793 Table 2, denominators inferred from the two fatigue percentages.
    print('Fatigue, two-sided Fisher', fisher(18, 19, 48, 56))
    odds = (18/1)/(48/8)
    width = 1.96*sqrt(1/18 + 1 + 1/48 + 1/8)
    print('Fatigue, crude OR and log-Wald limits', odds, odds*exp(-width), odds*exp(width))


def main(cache):
    rows = []
    for key, r, folder in selected(cache):
        role, comparison, note = SELECTED[key]
        printed, check = calculate(key, r)
        rows.append([r['review_id'], folder, r['pmcid'], r['version'], r['doi'], r['table_num'],
                     r['row_num'], r['col_num'], role, comparison, printed, check, note,
                     r['verdict'], r['sha256'], r['source_xml_url']])
    with (ROOT / 'evidence.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['review_id', 'folder', 'pmcid', 'version', 'doi', 'table', 'row', 'column',
                      'asthma_variable', 'comparison', 'reported', 'recalculation', 'interpretation',
                      'original_verdict', 'sha256', 'source_xml_url'])
        out.writerows(rows)
    print(len(rows), 'flags in', len({r[2] for r in rows}), 'papers')
    print(Counter(r[8] for r in rows), Counter(r[13] for r in rows))
    sensitivity()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', action='store_true', help='Verify local XML hashes and selected table locations')
    main(parser.parse_args().cache)
