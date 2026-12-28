"""Check the sensitivity of the abstract screen to spaces within decimals."""
import csv
import gzip
import json
from pathlib import Path
import re
import sys
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from inventory import text
from screen import screen

split = re.compile(r'(?<![\d.])(\d{1,3})\. (\d{1,4})(?!\d|\.\d)')


def compare(abstract):
    revised = split.sub(r'\1.\2', abstract)
    if revised == abstract:
        return []
    before = Counter(screen(abstract))
    after = Counter(screen(revised))
    return [(label, *item) for label, diff in
            [('original', before - after), ('joined', after - before)]
            for item in diff.elements()]


def run():
    index = ROOT / 'data/direct'
    ids = set()
    for part in sorted(index.glob('index-*.csv'))[:8]:
        with part.open() as file:
            ids.update((r['source'],r['id']) for r in csv.DictReader(file))
    needed = len(ids)
    summary = []
    for info in sorted((ROOT / '.local/direct').glob('*.json.meta')):
        if not ids:
            break
        with gzip.open(info.with_suffix('.gz')) as page:
            for record in json.load(page):
                key = record['source'], record['id']
                if key not in ids:
                    continue
                ids.remove(key)
                raw = record.get('abstractText') or ''
                if '.' in raw:
                    summary.extend((*key,*row) for row in compare(text(raw)))
    if ids or not needed:
        raise ValueError('Reproduce the local index and direct core cache first')
    with (HERE/'comparison.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('source id version label estimate lower upper screen'.split())
        writer.writerows(summary)
    print(needed, len({row[:2] for row in summary}), len(summary))


if __name__ == '__main__':
    run()
