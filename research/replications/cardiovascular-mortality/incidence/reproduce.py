"""Recalculate the reported heart disease figures from their displayed rows."""

import argparse
import csv
import io
import math
import sys
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from recalculate import pool

REGIONS = {
    'America': {26, 27, 30, 31, 33, 35, 36, 37, 38},
    'Oceania': {29},
    'Europe': {18, 19, 20, 23, 25, 28, 34, 39},
    'Asia': {21, 22, 24, 32},
}
S2 = 's2_pixels.csv'
REPORTED_N = 11_380_027


def read(name):
    with (HERE / name).open(newline='', encoding='utf-8') as f:
        records = list(csv.DictReader(f, strict=True))
    if not records or any(None in row or not all(row.values()) for row in records):
        raise ValueError(f'Missing or misaligned data in {name}')
    return records


def inputs():
    papers = read('participants.csv')
    table = {int(r['ref']): r for r in papers}
    if len(table) != len(papers) or set(table) != set(range(18, 47)):
        raise ValueError('Expected one Table 1 row per reference from 18 to 46')
    evidence = read('evidence.csv')
    links = [(int(r['ref']), r['pubmed']) for r in evidence]
    if sorted(links) != sorted((i, paper['pubmed']) for i, paper in table.items()):
        raise ValueError('Check the mapping between Table 1 and the source notes')
    groups = defaultdict(list)
    seen = defaultdict(set)
    for row in read('plots.csv'):
        ref = int(row['ref'])
        figure = row['figure']
        pos = int(row['row'])
        m, lo, hi = (float(row[k]) for k in ('ratio', 'lower', 'upper'))
        if ref not in table or not 0 < lo < m < hi or pos in seen[figure]:
            raise ValueError(f'Check figure {figure} row {pos}')
        seen[figure].add(pos)
        d = dict(ref=ref, y=math.log(m), se=math.log(hi / lo) / 3.92,
                 weight=float(row['weight_pct']), row=pos, endpoint=row['endpoint'])
        groups[figure + '_' + row['group']].append(d)
        if figure == '1':
            study = table[ref]
            region, = [key for key, values in REGIONS.items() if ref in values]
            groups['S7_' + study['table_design']].append(d)
            groups['S8_' + region].append(d)
            groups['S9_' + ('ICD' if study['asthma_icd_in_table'] == 'Y' else 'Other')].append(d)
    for figure, k in [('1', 30), ('2', 15), ('3', 14), ('S6', 14)]:
        if seen[figure] != set(range(1, k + 1)):
            raise ValueError(f'Check number of entries in Figure {figure}')
    if {r['ref'] for r in groups['1_CVD']} != set(range(18, 40)):
        raise ValueError('Check Figure 1 references')
    return table, groups


def subset_sizes(table):
    """Count all combinations across the two halves, without assuming any exclusion."""
    values = [int(row['table_participants']) for row in table.values()]
    gap = sum(values) - REPORTED_N

    def half(ns):
        counts = defaultdict(list)
        for k in range(len(ns) + 1):
            for subset in combinations(ns, k):
                counts[sum(subset)].append(k)
        return counts

    left, right = half(values[:14]), half(values[14:])
    sizes = defaultdict(int)
    for total, ks in left.items():
        for other in right.get(gap - total, []):
            for k in ks:
                sizes[k + other] += 1
    pairs = [(i, j) for i, j in combinations(sorted(table), 2)
             if sum(int(table[r]['table_participants']) for r in (i, j)) == gap]
    print('Table 1 sum', sum(values), 'reported', REPORTED_N, 'gap', gap)
    print('Matching subsets', sum(sizes.values()), 'by size', sorted(sizes.items()),
          'two-row matches', pairs)


def pooled(rows):
    return pool(rows, range(len(rows)))


def calc_row(label, rows, check_weights=False):
    stats, w = pooled(rows)
    count = len({r['ref'] for r in rows})
    gap = max(abs(r['weight'] - v) for r, v in zip(rows, w)) if check_weights else None
    return [label, len(rows), count, *stats, gap]


def sex_differences(groups):
    """Pair the two strata of each reported comparison before pooling."""
    pairs = []
    for m, f in zip(groups['S6_Male'], groups['S6_Female'], strict=True):
        if (m['ref'], m['endpoint']) != (f['ref'], f['endpoint']):
            raise ValueError('Check sex-specific pairing')
        pairs.append(dict(ref=m['ref'], endpoint=m['endpoint'], y=f['y'] - m['y'],
                          se=math.hypot(m['se'], f['se'])))
    yield calc_row('S6_female_over_male', pairs)
    for endpoint in ['CHD', 'HF', 'both']:
        selected = [r for r in pairs if r['ref'] != 27 or
                    (endpoint != 'both' and r['endpoint'] != endpoint)]
        yield calc_row('S6_ratio_omit_27_' + endpoint, selected)


def scenarios(groups):
    for group, rows in groups.items():
        # S7-S9 display each row's overall weight in Figure 1.
        yield calc_row(group, rows, group[:2] not in ('S7', 'S8', 'S9'))
    yield from sex_differences(groups)
    all_rows = groups['1_CVD']
    for row in all_rows:
        yield calc_row('F1_omit_row_%02d' % row['row'], [r for r in all_rows if r != row])
    for ref in sorted({r['ref'] for r in all_rows}):
        yield calc_row(f'F1_omit_ref_{ref}', [r for r in all_rows if r['ref'] != ref])
    for name, skip in [('1_CVD', {18, 24}), ('2_CHD', {18, 24}), ('2_CHD', {24}),
                       ('2_CHD', {18}), ('3_AP', {24}), ('3_HF', {18}), ('3_AF', {18})]:
        label = name + '_omit_' + '_'.join(map(str, sorted(skip)))
        yield calc_row(label, [r for r in groups[name] if r['ref'] not in skip])
    yield calc_row('F2_label_CHD_only', [r for r in groups['2_CHD'] if r['endpoint'] == 'CHD'])
    yield calc_row('F1_label_CVD_only', [r for r in all_rows if r['endpoint'] == 'CVD'])


def one_each(rows, merges):
    """Enumerate choices of one plotted outcome per specified unit."""
    options = defaultdict(list)
    for row in rows:
        options[merges.get(row['ref'], row['ref'])].append(row)
    for choice in product(*options.values()):
        stats, _ = pooled(choice)
        yield (stats[0], stats[1], stats[2], stats[-2], len(choice),
               '|'.join(str(r['row']) for r in choice))


def selection_summary(rows):
    for label, groups in [('reference', {}), ('three_cohort_pairs', {33: 30, 37: 36, 20: 19})]:
        options = list(one_each(rows, groups))
        lo, hi = min(options), max(options)
        yield [label, lo[4], len(options), lo[0], hi[0], min(o[1] for o in options),
               max(o[2] for o in options), sum(o[3] <= 1 for o in options), lo[5], hi[5]]


def s2_points(results):
    rows = [r for r in results if r[0].startswith('F1_omit_row_')]
    marks = read(S2)
    # The plot spans the most extreme interval limits. Coordinates start at zero.
    xmin = min(r[4] for r in rows)
    xmax = max(r[5] for r in rows)
    left = min(float(m['left_cap']) for m in marks)
    right = max(float(m['right_cap']) for m in marks)
    for i, (vals, m) in enumerate(zip(rows, marks, strict=True), 1):
        if int(m['omission_row']) != i:
            raise ValueError('Check Figure S2 order')
        deltas = []
        for field, value in zip(['point_center', 'left_cap', 'right_cap'], vals[3:6]):
            expected = left + (value - xmin) * (right - left) / (xmax - xmin)
            deltas.append(float(m[field]) - expected)
        yield [i, *deltas]


def subgroup_checks(groups):
    inputs = defaultdict(list)
    for row in read('strata.csv'):
        m, lo, hi = [float(row[k]) for k in ('HR', 'lower', 'upper')]
        if not 0 < lo < m < hi:
            raise ValueError('Check subgroup interval')
        inputs[int(row['ref']), row['endpoint']].append(
            dict(y=math.log(m), se=math.log(hi / lo) / 3.92, base=row['reference_group']))
    plotted = {(int(r['ref']), r['endpoint']): r for r in read('plots.csv')
               if r['figure'] == '1'}
    if len(plotted) != len(groups['1_CVD']):
        raise ValueError('Ambiguous reference and endpoint pair')
    for key, rows in inputs.items():
        source = plotted[key]
        stats, _ = pooled(rows)
        printed = [float(source[k]) for k in ('ratio', 'lower', 'upper')]
        reuse = len({r['base'] for r in rows}) < len(rows)
        match = all(round(x, 2) == y for x, y in zip(stats, printed))
        yield [*key, len(rows), reuse, *stats[:3], *printed, match]


def egger(rows):
    """Conventional unweighted regression of standard normal deviate on precision."""
    x = [1 / row['se'] for row in rows]
    y = [row['y'] / row['se'] for row in rows]
    sxx = sum((v - mean(x)) ** 2 for v in x)
    b = sum((v - mean(x)) * (w - mean(y)) for v, w in zip(x, y)) / sxx
    a = mean(y) - b * mean(x)
    df = len(x) - 2
    residual = sum((w - a - b * v) ** 2 for v, w in zip(x, y)) / df
    se = math.sqrt(residual * (1 / len(x) + mean(x)**2 / sxx))

    def area(z):
        # Student t via the substitution t = sqrt(df) tan(z).
        u = math.sin(z) if df % 2 == 0 else z
        for k in range(2 + (df - 1) % 2, df, 2):
            u = (math.sin(z) * math.cos(z)**(k - 1) + (k - 1)*u) / k
        return u

    t = abs(a / se)
    p = 1 - area(math.atan(t / math.sqrt(df))) / area(math.pi / 2)
    print(f'Figure 1 Egger intercept {a:.6f} SE {se:.6f} two-sided p {p:.6f}')


def save(name, columns, rows, check):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(columns.split())
    for row in rows:
        w.writerow([f'{v:.7f}' if isinstance(v, float) else v for v in row])
    out = HERE / name
    data = buf.getvalue().encode('utf-8')
    if check:
        if out.read_bytes() != data:
            raise ValueError(f'{name} differs from the recalculation')
    else:
        out.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    table, groups = inputs()
    subset_sizes(table)
    egger(groups['1_CVD'])
    results = list(scenarios(groups))
    save('estimates.csv', 'scenario entries references pooled lower upper Q I2 tau_squared HK_scale '
         'HK_lower HK_upper modified_HK_lower modified_HK_upper max_weight_gap_pp', results, args.check)
    save('selections.csv', 'unit retained combinations min_point max_point min_lower max_upper '
         'modified_HK_includes_one rows_for_min rows_for_max', selection_summary(groups['1_CVD']), args.check)
    save('strata_check.csv', 'ref endpoint inputs shared_reference pooled lower upper '
         'plotted plotted_lower plotted_upper rounds_to_all_three', subgroup_checks(groups), args.check)
    save('s2_residuals.csv', 'omitted_entry center_pixel_error lower_pixel_error upper_pixel_error',
         s2_points(results), args.check)


if __name__ == '__main__':
    main()
