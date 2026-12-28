"""Read the local direct-screen exports and write a second-pass OR queue."""
import csv
import math
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import NormalDist

HERE = Path(__file__).resolve().parent
DIRECT = HERE.parents[1] / 'data' / 'direct'
Z = NormalDist().inv_cdf(.975)


def bounds(s):
    d = Decimal(s)
    h = Decimal(5).scaleb(d.as_tuple().exponent - 1)
    return d - h, d + h


def run():
    counts = Counter()
    results = []
    files = sorted(DIRECT.glob('ratios-*.csv'))
    for f in files:
        with f.with_name(f.name.replace('ratios-', 'index-')).open() as index:
            meta = {(r['source'], r['id']): r for r in csv.DictReader(index) if int(r['ratios'])}
        with f.open() as rows:
            for r in csv.DictReader(rows):
                counts['rows'] += 1
                label = r['measure'].lower()
                if label not in ('or', 'aor', 'cor', 'uor') and not label.endswith('odds ratio'):
                    continue
                counts['odds_ratio'] += 1
                if r['check'] != 'in_range_or_rounding':
                    counts['existing_flags'] += 1
                    continue
                a,b = bounds(r['estimate'])
                l = bounds(r['lower'])[0]
                h = bounds(r['upper'])[1]
                if min(a,l,h) <= 0:
                    counts['nonpositive_bound'] += 1
                    continue
                if l >= h:
                    counts['no_positive_width'] += 1
                    w, score = 0, ''
                else:
                    w = math.log(float(h/l))
                    score = 2 * Z * max(0, math.log(float(a)), -math.log(float(b))) / w
                    if w > .025 or score < 20:
                        continue
                    counts['narrow'] += 1
                m = meta[r['source'],r['id']]
                results.append([m['match'], r['source'], r['id'], r['position'], m['doi'], r['measure'], r['estimate'], r['lower'], r['upper'], round(w,9), round(score,3) if w else '', f.name])
    results.sort(key=lambda r:(r[0]!='title',r[9],r[1],r[2],int(r[3])))
    with (HERE/'queue.csv').open('w', newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('match source id position doi label point low high max_log_width min_wald_score file'.split())
        w.writerows(results)
    print(len(files), counts, len(results), len(set((r[1], r[2]) for r in results)))


if __name__ == '__main__':
    run()
