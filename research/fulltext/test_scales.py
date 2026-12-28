import json
import unittest
from xml.etree import ElementTree as ET

from scales import scan


def article(rows, caption=''):
    return ET.fromstring(f'<article><table-wrap/><table-wrap><caption>{caption}</caption>'
                         f'<table>{rows}</table></table-wrap></article>')


def row(*values):
    return '<tr>' + ''.join(f'<td>{v}</td>' for v in values) + '</tr>'


class ScaleTests(unittest.TestCase):
    def test_explicit_and_column(self):
        data = article(row('Factor', 'P-value') + row('a', '−0.01') + row('b', '1.01')
                       + row('c', '1.0') + row('d', '0.000') + row('e', '&lt;.05')
                       + row('P = -0.2', '3.1%'))
        n, flags = scan(data)
        self.assertEqual(n, 5)
        self.assertEqual([(f['table'], f['row'], f['col'], f['numbers'][0]) for f in flags],
                         [(2, 2, 2, -.01), (2, 3, 2, 1.01), (2, 7, 1, -.2)])
        self.assertEqual({f['rule'] for f in flags}, {'p_range'})
        self.assertNotIn('Factor', json.dumps(flags, allow_nan=False))

    def test_correlation_rows_and_spans(self):
        data = article(row('Indicator', 'a', 'b') + row('<italic>r</italic>', '1.45', '−1.0')
                       + '<tr><td rowspan="2">x</td><td>r</td><td>−1.8</td></tr>'
                       + row('P-value', '0.92'), 'Analysis of relationships')
        n, flags = scan(data)
        self.assertEqual(n, 4)
        self.assertEqual([(f['row'], f['col']) for f in flags], [(2, 2), (3, 3)])
        self.assertTrue(all(f['rule'] == 'correlation_range' for f in flags))

    def test_ambiguous_or_malformed(self):
        data = article(row('r', 'P-value') + row('2.30', '1.2<sup>−5</sup>')
                       + row('3.5', '1.5<br/>0.1') + row('r = 12', 'NaN')
                       + row('a', '3.2e-4') + row('a', '1.5 (0.3)') + row('a', '9'*1000))
        self.assertEqual(scan(data), (0, []))
        self.assertEqual(scan(article(row('Patient ID', 'P-value') + row('a', '-0.7'))), (0, []))
        self.assertEqual(scan(article('<tr><td colspan="3">P-value</td></tr>' + row('1.4'))), (0, []))

    def test_paired_pattern(self):
        header = ('<tr><th/><th colspan="3">Mean±SD</th><th>P</th></tr>'
                  + row('Baseline visit', 'Visit 2', 'Δ change (v2−v1)'))
        a = row('A', '10±2.12', '11±2.02', '1±0.10', '0.02')
        b = row('B', '3±1.13', '1±1.25', '−2±0.12', '0.02')
        c = row('C', '8±4.00', '9±2.123', '1±1.88', '0.01')
        n, flags = scan(article(header + a + b + c + row('D', '4±1.15', '6±1.13', '2±0.50')))
        self.assertEqual(n, 4)
        self.assertEqual([f['row'] for f in flags], [3, 4, 5])
        self.assertTrue(all(f['col'] == 4 and f['rule'] == 'paired_sd_pattern' for f in flags))
        for body in [a + b + b, a + b + c.replace('1±1.88', '5±1.88')]:
            self.assertFalse(scan(article(header + body))[1])
        self.assertFalse(scan(article(header.replace('SD', 'SE') + a + b + c))[1])


if __name__ == '__main__':
    unittest.main()
