"""Figure 4 row and source sensitivity calculations from displayed ratios."""
import argparse
import csv
import io
import math
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_rows():
    with (HERE / 'figure4.csv').open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, strict=True)
        inputs = list(reader)
    data = {}
    for r in inputs:
        if None in r or any(not v for v in r.values()):
            raise ValueError('Incomplete or misaligned row')
        i = int(r['row'])
        if i in data:
            raise ValueError(f'Repeated row {i}')
        m, lo, hi = (float(r[key]) for key in ('ratio', 'lower', 'upper'))
        if not 0 < lo < m < hi:
            raise ValueError(f'Invalid limits at row {i}')
        data[i] = dict(ref=int(r['ref_no']), role=r['role'], evidence=r['evidence'],
                       weight=float(r['weight_pct']), y=math.log(m),
                       se=math.log(hi / lo) / 3.92)
    if sorted(data) != list(range(1, 15)) or len({r['ref'] for r in data.values()}) != 10:
        raise ValueError('Check row numbering or mapping to cited references')
    if abs(sum(r['weight'] for r in data.values()) - 100) > len(data) * .005:
        raise ValueError('Weights do not agree with the total at printed precision')
    return data


def critical(df):
    # t = sqrt(df) tan(theta). Integrate cos(theta)^(df-1) by recurrence.
    def integral(angle):
        sine, cosine = math.sin(angle), math.cos(angle)
        power = df - 1
        value = sine if power % 2 else angle
        for j in range(2 + power % 2, power + 1, 2):
            value = (sine * cosine ** (j - 1) + (j - 1) * value) / j
        return value

    lo, hi = 0., math.pi / 2
    target = .95 * integral(hi)
    for _ in range(60):
        mid = (lo + hi) / 2
        if integral(mid) < target:
            lo = mid
        else:
            hi = mid
    return math.sqrt(df) * math.tan((lo + hi) / 2)


def average(xs, weights):
    return sum(x * w for x, w in zip(xs, weights)) / sum(weights)


def pool(data, selected):
    df = len(selected) - 1
    if df < 1:
        raise ValueError('Need at least two estimates')
    y = [data[i]['y'] for i in selected]
    v = [data[i]['se'] ** 2 for i in selected]
    fixed = [1 / var for var in v]
    common = average(y, fixed)
    q = sum(w * (x - common) ** 2 for w, x in zip(fixed, y))
    i2 = 100 * max(0., 1 - df / q) if q else 0.
    tau2 = max(0., (q - df) / (sum(fixed) - average(fixed, fixed)))
    weights = [1 / (var + tau2) for var in v]
    m = average(y, weights)
    se = 1 / math.sqrt(sum(weights))
    scale = sum(w * (x - m) ** 2 for w, x in zip(weights, y)) / df
    t = critical(df)

    def limits(delta):
        return (math.exp(m - delta), math.exp(m + delta))

    stats = (math.exp(m), *limits(1.96 * se), q, i2, tau2, scale,
             *limits(t * se * math.sqrt(scale)),
             *limits(t * se * math.sqrt(max(1., scale))))
    return stats, [w * 100 / sum(weights) for w in weights]


def scenarios(data):
    ids = set(data)
    within = {i for i, r in data.items() if r['role'] == 'within_asthma'}
    primary = {i for i in within if data[i]['evidence'] != 'indexed_results'}
    yield 'printed_rows', ids
    yield 'remove_backman_tupper', ids - {9, 12}
    yield 'remove_three_primary_matches', ids - primary
    yield 'remove_five_within_asthma', ids - within
    for a, b in product((2, 10), (3, 8)):
        retained = ids - within - ({2, 3, 8, 10} - {a, b})
        yield f'one_per_source_keep_{a}_{b}', retained
        yield f'without_external_keep_{a}_{b}', retained - {7}
    yield 'without_bellia_ng', {1, 2, 3, 4}
    for i in sorted(ids):
        yield f'omit_row_{i}', ids - {i}
    for ref in sorted({r['ref'] for r in data.values()}):
        yield f'omit_reference_{ref}', {i for i in ids if data[i]['ref'] != ref}


def illustrative_conversions():
    # Raw reference deaths and denominators. These are not survival estimates.
    examples = [
        (1, 'He Figures 1 and 2', 800, 32221, 1.27, .99, 1.64),
        (3, 'Strand Table 2 CVD', 2763, 431429, 1.13, .97, 1.31),
        (4, 'Lemmetyinen thesis Study III and Table 9', 136, 1889, 1.23, .93, 1.63),
        (8, 'Strand Table 2 CHD', 730, 431429, 1.09, .82, 1.45),
        (12, 'Tupper Tables 1 and 2 prior infarction absent', 76 - 4, 785 - 13, 2.87, 1.04, 7.89),
    ]
    rows = [['row', 'source', 'reference_deaths', 'reference_total', 'source_hr',
             'source_lower', 'source_upper', 'illustration_ratio', 'illustration_lower',
             'illustration_upper', 'upper_if_hr_limit_plus_0.005']]
    for i, source, d, n, hr, lo, hi in examples:
        r = d / n
        converted = [-math.expm1(x * math.log1p(-r)) / r for x in (hr, lo, hi, hi + .005)]
        rows.append([i, source, d, n, hr, lo, hi, *(f'{x:.6f}' for x in converted)])
    return rows


def omission_check(data):
    # Horizontal centers of the 14 markers in the original 885 x 590 Figure S4.
    measured = (390.5, 432.5, 408.5, 394.5, 384.5, 400.5, 335.5, 411.5,
                371.5, 416.5, 423.5, 360.5, 263.5, 418.5)
    output = [['omitted_row', 'marker_x_px', 'reconstructed_ratio', 'predicted_x_px',
               'predicted_minus_measured_px']]
    for i, x in enumerate(measured, 1):
        stats, _ = pool(data, sorted(set(data) - {i}))
        predicted = 82 + (stats[0] - 1.01) * (821 - 82) / (1.61 - 1.01)
        output.append([i, x, f'{stats[0]:.8f}', f'{predicted:.5f}', f'{predicted - x:.5f}'])
    return output


def calculate(data):
    results = [['scenario', 'rows_kept', 'k', 'references', 'original_weight_pct',
                'pooled', 'lower', 'upper', 'Q', 'I_squared_pct', 'tau_squared',
                'HK_scale', 'HK_lower', 'HK_upper', 'modified_HK_lower', 'modified_HK_upper']]
    for name, chosen in scenarios(data):
        ids = sorted(chosen)
        stats, _ = pool(data, ids)
        results.append([name, '|'.join(map(str, ids)), len(ids),
                        len({data[i]['ref'] for i in ids}),
                        f"{sum(data[i]['weight'] for i in ids):.2f}",
                        *(f'{x:.6f}' for x in stats)])
    rows = [['row', 'log_ratio', 'se_from_limits', 'printed_weight_pct',
             'reconstructed_weight_pct', 'difference_pp']]
    ids = sorted(data)
    _, weights = pool(data, ids)
    for i, w in zip(ids, weights):
        r = data[i]
        rows.append([i, f"{r['y']:.8f}", f"{r['se']:.8f}", f"{r['weight']:.2f}",
                     f'{w:.6f}', f"{w - r['weight']:.6f}"])
    return {'sensitivity.csv': results, 'weights.csv': rows,
            'illustrations.csv': illustrative_conversions(), 'figure_s4.csv': omission_check(data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare with saved CSVs without writing')
    args = parser.parse_args()
    for name, rows in calculate(load_rows()).items():
        output = io.StringIO(newline='')
        csv.writer(output, lineterminator='\n').writerows(rows)
        content = output.getvalue().encode('utf-8')
        if args.check:
            if (HERE / name).read_bytes() != content:
                raise SystemExit(f'Mismatch in {name}')
        else:
            (HERE / name).write_bytes(content)
        print(name, len(rows) - 1, 'rows')


if __name__ == '__main__':
    main()
