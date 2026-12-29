"""Compare published five-year differences with independent binomial calculations."""
import argparse
from hashlib import sha256
from math import erfc, exp, log, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

# Outcome, analysis, reported counts, printed difference and limits, S7 odds ratio.
ROWS = [
    ('Asthma', 'ITT', 43, 183, 40, 187, (2.1, -6.4, 10.6), (1.13, .69, 1.84)),
    ('Asthma', 'PP', 26, 84, 15, 88, (13.9, 1.3, 7.9), (2.18, 1.06, 4.50)),
    ('Eczema', 'ITT', 61, 183, 65, 187, (1.4, -8.2, 11.1), (.94, .61, 1.44)),
    ('Eczema', 'PP', 29, 84, 33, 88, (3.0, -11.4, 17.3), (.88, .47, 1.64)),
]
DOC = '41598_2018_25954_MOESM1_ESM.docx'


def verify(directory):
    xml = (directory / 'PMC5955897.1.xml').read_bytes()
    assert sha256(xml).hexdigest() == '16b317c25a8d337c3f627fa297a50cd35e86cba3bfd2bc5ea776c35a175e7137'
    rows = ET.fromstring(xml).find(".//table-wrap[@id='Tab1']").findall('.//tr')
    doc = directory / DOC
    assert sha256(doc.read_bytes()).hexdigest() == 'a1abc39242452cbeee0485423ab9a9ad67044a312d0676c6f6ded8f0fdf5b92e'
    with ZipFile(doc) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    w = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    table = root.findall('.//' + w + 'tbl')[5]

    def column(row, col):
        cell = table.findall(w+'tr')[row].findall(w+'tc')[col]
        return list(filter(None, [''.join(v.text or '' for v in p.iter(w+'t')) for p in cell.findall(w+'p')]))

    for i, (name, analysis, a, n, b, m, diff, odds) in enumerate(ROWS):
        cells = [''.join(c.itertext()) for c in rows[[1, 2, 4, 5][i]]]
        assert name in cells[0] and analysis in cells[0]
        assert cells[1].startswith(f'{a}/{n}') and cells[2].startswith(f'{b}/{m}')
        assert all(f'{x:.1f}' in cells[3].replace('−', '-') for x in diff)
        j = 2 + 4*i
        assert column(2, j) + column(3, j) == [str(m), str(n)]
        assert column(2, j+1) + column(3, j+1) == [str(b), str(a)]
        assert ''.join(column(2, j+3)) == f'{odds[0]:.2f}({odds[1]:.2f} to {odds[2]:.2f})'
    print('Verified Table 1 and Supplementary Table S7')


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, help='Directory containing version 1 XML and the original DOCX')
    args = parser.parse_args()
    if args.sources:
        verify(args.sources)
    for name, analysis, a, n, b, m, printed, odds in ROWS:
        p, q = a/n, b/m
        delta = 100 * (p-q if name == 'Asthma' else q-p)
        width = 196 * sqrt(p*(1-p)/n + q*(1-q)/m)
        rd = tuple(round(v, 1) for v in (delta, delta-width, delta+width))
        estimate = log(a*(m-b)/(b*(n-a)))
        se = sqrt(1/a + 1/(n-a) + 1/b + 1/(m-b))
        ci = tuple(round(exp(estimate+v*se), 2) for v in (0, -1.96, 1.96))
        assert ci == odds
        if name == 'Asthma' and analysis == 'PP':
            assert rd == (13.9, 1.3, 26.5) and printed[2] < printed[0]
        else:
            assert rd == printed
        print(name, analysis, 'difference (points)', rd, 'OR', ci,
              'log-Wald P', round(erfc(abs(estimate/se)/sqrt(2)), 4))


if __name__ == '__main__':
    main()
