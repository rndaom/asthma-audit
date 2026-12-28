import json
import unittest
from xml.etree import ElementTree as ET

from aggregate_counts import scan


def article(rows, columns='', foot=''):
    head = f'<thead><tr><th>Feature</th>{columns}</tr></thead>' if columns else ''
    return ET.fromstring(f"""<article><table-wrap/><table-wrap>
        <table>{head}<tbody>{rows}</tbody></table>
        <table-wrap-foot>{foot}</table-wrap-foot>
        </table-wrap></article>""")


def row(*values):
    return '<tr><td>Category</td>' + ''.join(f'<td>{v}</td>' for v in values) + '</tr>'


HEAD = '<th>Group A (n = 10)</th><th>Group B (N = 20)</th>'
BLOCK = row('3 (30%)','8 (40%)') + row('7 (78%)','12 (60%)')


class CountTests(unittest.TestCase):
    def test_fraction_and_coordinates(self):
        xml = article(row('1/3 (33.3%)','60/41 (42.6%)','50/70 (75.7%)'), HEAD)
        checked, flags = scan(xml)
        self.assertEqual(checked, 3)
        self.assertEqual(flags[0], dict(table=2,row=2,col=3,rule='fraction_percent',
                                        numbers=[60,41,42.6]))
        self.assertEqual(flags[1]['numbers'], [50,70,75.7])
        json.dumps(flags, allow_nan=False)

    def test_rounding(self):
        values = ['1/8 (13%)','1/8 (12%)','2/3 (66.6%)','1,000/3,000 (33.33%)',
                  '1/3 (33.4%)','2/3 (66.5%)','10/10 (101%)']
        checked, flags = scan(article(row(*values)))
        self.assertEqual(checked,7)
        self.assertEqual([f['col'] for f in flags], [6,7,8])

    def test_marker_scope(self):
        self.assertEqual(scan(article(row('1/3 (99)','1/3 (99)'),
                                      '<th>n (%)</th><th>Other</th>'))[0],1)

    def test_nondata(self):
        values = ['1/0 (0%)','1/2 (n/a)','1/2 (99)','1/2 (&lt;1%)',
                  '1/2 (99%)<sup>a</sup>', '9'*8000 + '/2 (57%)', '1/2 (NaN%)',
                  '1,00/100 (80%)','1/2 (1e999%)']
        self.assertEqual(scan(article(row(*values))), (0,[]))

    def test_partition(self):
        checked, flags = scan(article(BLOCK,HEAD))
        self.assertEqual(checked,4)
        self.assertEqual(flags,[dict(table=2,row=3,col=2,rule='partition_percent',
                                     numbers=[7,10,78])])

    def test_mixed_denominators(self):
        for note in ['weighted estimates','row percentages','multiple responses',
                     'missing data','among eligible participants','available cases']:
            self.assertEqual(scan(article(BLOCK, HEAD, note)), (0,[]))
        for body in [BLOCK.replace('12 (','11 ('), BLOCK.replace('12 (60%)',''),
                     BLOCK.replace('3 (30%)','3 (30%)<sup>1</sup>'),
                     row('3 (30%)','7 (70%)')+row('7 (35%)','13 (65%)')]:
            self.assertEqual(scan(article(body,HEAD)),(0,[]))

    def test_complex_table(self):
        for attr in ['rowspan="2"','colspan="2"','colspan="bad"']:
            xml = article(BLOCK + row('2/6 (99%)',''), HEAD.replace('<th>',f'<th {attr}>'))
            checked, flags = scan(xml)
            self.assertEqual(checked,1)
            self.assertEqual(flags[0]['row'],4)

    def test_case_rows_and_weighted_explicit(self):
        for note in ['Case series', 'Patient A', 'survey weighted', 'adjusted percentages']:
            self.assertEqual(scan(article(row('1/2 (99%)'), HEAD, note)),(0,[]))

if __name__ == '__main__':
    unittest.main()
