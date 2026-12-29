"""Compare identifiers without retained text to DOI matches with text."""
from collections import Counter, defaultdict
from pathlib import Path
from check import broad_text, index, rows


def compare():
    covered = broad_text()
    direct = set()
    pool = defaultdict(list)
    missing = {}
    for group in ('direct', 'broad'):
        for key, row in index(group):
            doi = row['doi'].strip().lower()
            if group == 'direct':
                direct.add(key)
                if row['abstract'] != '1':
                    continue
            elif key in direct:
                continue
            elif key not in covered:
                missing[key] = doi
                continue
            if doi:
                pool[doi].append((key, group))
    assert len(missing) == 80221
    return {(key, other, group, doi) for key, doi in missing.items()
            for other, group in pool.get(doi, [])}


def main():
    ledger = list(rows(Path(__file__).with_name('doi.csv')))
    actual = compare()
    expected = {(r['missing'], r['retained'], r['search'], r['doi']) for r in ledger}
    assert actual == expected and len(ledger) == len(actual) == 29
    assert len({a for a, b, g, d in actual}) == 28
    print('Missing identifiers by partner search',
          Counter(g for a, g in {(a, g) for a, b, g, d in actual}))
    print('Pairs by assessment', Counter(r['assessment'] for r in ledger))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    main()
